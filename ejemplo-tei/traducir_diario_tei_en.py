#!/usr/bin/env python3
"""Traducción automática al inglés de un componente TEI ParlaMint (es -> en).

Sigue la etapa por defecto de ParlaMint (ParlaMint-en): traducción
automática a nivel de frase con modelos OPUS-MT, incluidos los discursos
y las notas del transcriptor (encabezados, incidentes). La estructura,
los `xml:id` de turno (`u`) y de sección se conservan, de modo que la
versión inglesa queda alineada con la española turno a turno.

Modelo: Helsinki-NLP/opus-mt-es-en (OPUS-MT, University of Helsinki),
en su conversión abierta a CTranslate2 int8
(sankity/opus-mt-es-en-ct2-int8), verificada por SHA-256 contra la
ficha del modelo antes de usarla. Sin PyTorch: solo `ctranslate2` y
`sentencepiece` (más `lxml`, ya usado por el resto de scripts).

Licencia del modelo: la ficha de Helsinki-NLP declara Apache-2.0 y el
proyecto OPUS-MT describe sus modelos públicos como CC BY 4.0; se
registra la discrepancia y se atribuye: OPUS-MT by the University of
Helsinki (CC BY 4.0 where applicable).

Uso:
  pip install ctranslate2 sentencepiece lxml
  python3 traducir_diario_tei_en.py diario-737-...xml \
      diario-737-...-en.xml --download

`--download` descarga el modelo (unos 82 MB) a la caché
(~/.cache/opus-mt-es-en-ct2-int8, o $OPUS_MT_MODEL_DIR / --model-dir)
y verifica el SHA-256 de cada archivo; sin modelo local ni
`--download`, el script se detiene sin inventar traducción alguna.

Límites, como en ParlaMint-en: la traducción automática contiene
errores típicos de la NMT, incluidos errores factuales con alta
fluidez; no se aplica el postproceso de nombres propios de ParlaMint
(alineación con entidades nombradas de la capa .ana), así que los
nombres pueden salir alterados. La versión española es la de
referencia.
"""
import argparse
import hashlib
import os
import re
import sys
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

from lxml import etree

TEI = "http://www.tei-c.org/ns/1.0"
XML = "http://www.w3.org/XML/1998/namespace"
NS = {"t": TEI}

MODEL_REPO = "sankity/opus-mt-es-en-ct2-int8"
MODEL_FILES = {  # nombre: sha256 según la ficha del modelo
    "model.bin": "44c5adc2c680f27c14c991e5ab7f74f38b41597153f7123bc8f6455f09a3b38b",
    "source.spm": "e236ee6d866b635c0142114f8647f39831f9d92534aa2aad75c942f6a78ad0e3",
    "target.spm": "4dd547c24816a335e7b0b2e63376a8f1b3cbfc671eda5ab808dd44fdadaa8791",
    "shared_vocabulary.json": "040e48c9d00734f48506e052695837720bd1f6aa01c70636cde83038362baf19",
    "vocab.json": "257f346d7a6b2ecceafcca8ba05648ce2fd68dfaf105fb0e913dca7198f3f6d5",
    "config.json": "8aea4e5df7a25e824bdeb73b97f969c56ef13e1cd6ff74cd64f886311099daa8",
}

ABBREV = (
    "Sr|Sra|Sres|Sras|Srta|D|Dª|Dr|Dra|Dres|núm|num|art|arts|pág|págs|pp|"
    "etc|aprox|Ud|Uds|Vd|Vds|ej|cf|vid|cap|fig|vol|ed|trad|coord|dir|"
    "gral|admón|tel|av|plza|sto|sta"
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_model(model_dir: Path, download: bool) -> Path:
    missing = []
    for name, digest in MODEL_FILES.items():
        p = model_dir / name
        if not p.exists():
            missing.append(name)
        elif sha256(p) != digest:
            sys.exit(f"SHA-256 no coincide en {p}; no se usa el modelo.")
    if missing:
        if not download:
            sys.exit(
                f"Modelo no encontrado en {model_dir} (faltan {missing}). "
                "Repite con --download o indica --model-dir. "
                "Sin modelo no se genera traducción alguna."
            )
        model_dir.mkdir(parents=True, exist_ok=True)
        for name in missing:
            url = f"https://huggingface.co/{MODEL_REPO}/resolve/main/{name}"
            print(f"descargando {name} ...", file=sys.stderr)
            urllib.request.urlretrieve(url, model_dir / name)
            if sha256(model_dir / name) != MODEL_FILES[name]:
                sys.exit(f"SHA-256 no coincide tras descargar {name}.")
    return model_dir


def split_sentences(text: str) -> list[str]:
    """Segmenta en frases protegiendo abreviaturas, decimales e iniciales."""
    protected = re.sub(r"(\d)\.(\d)", r"\1\0\2", text)
    protected = re.sub(
        rf"\b({ABBREV})\.(\s)", r"\1\0\2", protected, flags=re.IGNORECASE
    )
    protected = re.sub(r"\b([A-ZÁÉÍÓÚÑ])\.(\s)", r"\1\0\2", protected)
    parts = re.split(r"(?<=[.!?…])\s+(?=[¿¡\"«“A-ZÁÉÍÓÚÑ0-9])", protected)
    return [p.replace("\0", ".").strip() for p in parts if p.strip()]


class Translator:
    def __init__(self, model_dir: Path, beam: int = 4, batch: int = 16):
        import ctranslate2
        import sentencepiece as spm

        self.src = spm.SentencePieceProcessor(
            model_file=str(model_dir / "source.spm")
        )
        self.tgt = spm.SentencePieceProcessor(
            model_file=str(model_dir / "target.spm")
        )
        self.engine = ctranslate2.Translator(
            str(model_dir), device="cpu", compute_type="int8",
            inter_threads=1, intra_threads=2,
        )
        self.beam = beam
        self.batch = batch
        self.cache: dict[str, str] = {}
        self.sentences = 0

    def translate_sentences(self, sentences: list[str]) -> list[str]:
        todo = [s for s in dict.fromkeys(sentences) if s not in self.cache]
        # Ordenar por longitud acelera el lote; se restaura al final.
        todo.sort(key=len)
        for i in range(0, len(todo), self.batch):
            chunk = todo[i : i + self.batch]
            tokens = [
                self.src.encode(s, out_type=str) + ["</s>"] for s in chunk
            ]
            out = self.engine.translate_batch(tokens, beam_size=self.beam)
            for s, o in zip(chunk, out):
                self.cache[s] = self.tgt.decode(o.hypotheses[0]).strip()
        self.sentences += len(sentences)
        return [self.cache[s] for s in sentences]

    def translate_text(self, text: str) -> str:
        """Traduce un nodo de texto frase a frase, conservando los bordes."""
        if not text or not text.strip():
            return text
        lead = text[: len(text) - len(text.lstrip())]
        trail = text[len(text.rstrip()) :]
        sentences = split_sentences(text.strip())
        if not sentences:
            return text
        return lead + " ".join(self.translate_sentences(sentences)) + trail


def text_nodes(body):
    """Nodos traducibles: encabezados, seg (texto y colas) y desc."""
    for head in body.findall(".//t:head", NS):
        yield head, "text"
    for seg in body.findall(".//t:seg", NS):
        yield seg, "text"
        for child in seg:
            yield child, "tail"
    for desc in body.findall(".//t:desc", NS):
        yield desc, "text"
    for note in body.findall(".//t:note", NS):
        yield note, "text"


def seg_words(body) -> int:
    """Palabras habladas en seg, sin desc de incidentes (como el original)."""
    total = 0
    for seg in body.findall(".//t:seg", NS):
        texts = [seg.text or ""] + [c.tail or "" for c in seg]
        total += sum(len(t.split()) for t in texts)
    return total


def recount_tags(root) -> None:
    counts = Counter(etree.QName(e).localname for e in root.iter())
    namespace = root.find(".//t:tagsDecl/t:namespace", NS)
    if namespace is None:
        return
    for child in list(namespace):
        namespace.remove(child)
    for gi in sorted(counts):
        usage = etree.SubElement(namespace, f"{{{TEI}}}tagUsage")
        usage.set("gi", gi)
        usage.set("occurs", str(counts[gi]))
        usage.text = gi


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("entrada")
    ap.add_argument("salida")
    ap.add_argument("--model-dir", default=os.environ.get(
        "OPUS_MT_MODEL_DIR",
        str(Path.home() / ".cache" / "opus-mt-es-en-ct2-int8")))
    ap.add_argument("--download", action="store_true",
                    help="descarga el modelo abierto y verifica su SHA-256")
    ap.add_argument("--beam", type=int, default=4)
    ap.add_argument("--date", default=date.today().isoformat())
    args = ap.parse_args()

    model_dir = ensure_model(Path(args.model_dir), args.download)
    translator = Translator(model_dir, beam=args.beam)

    tree = etree.parse(args.entrada)
    root = tree.getroot()
    body = root.find(".//t:body", NS)

    # Recoger primero todas las frases para traducir en lote con caché.
    nodes = list(text_nodes(body))
    all_sentences = []
    for elem, attr in nodes:
        text = getattr(elem, attr)
        if text and text.strip():
            all_sentences.extend(split_sentences(text.strip()))
    n_sentences, n_unique = len(all_sentences), len(set(all_sentences))
    translator.translate_sentences(all_sentences)
    for elem, attr in nodes:
        text = getattr(elem, attr)
        if text and text.strip():
            setattr(elem, attr, translator.translate_text(text))
    for desc in body.findall(".//t:desc", NS):
        desc.set(f"{{{XML}}}lang", "en")

    # Cabecera en inglés, como en ParlaMint-en; la fuente queda en español.
    root.set(f"{{{XML}}}lang", "en")
    if root.get(f"{{{XML}}}id"):
        root.set(f"{{{XML}}}id", root.get(f"{{{XML}}}id") + "-en")
    text_elem = root.find("t:text", NS)
    if text_elem is not None:
        text_elem.set(f"{{{XML}}}lang", "en")
    for title in root.findall(".//t:titleStmt/t:title", NS):
        title.set(f"{{{XML}}}lang", "en")
        if not title.text:
            continue
        # Metadatos redactados en inglés (como en ParlaMint-en), no MT:
        # el MT convierte «Diario de Sesiones» en «Journal of Sessions».
        m = re.search(r"Diario de Sesiones núm\. (\d+).*?(\d{4}-\d{2}-\d{2})",
                      title.text)
        if m:
            title.text = (
                f"Diario de Sesiones (official record) No. {m.group(1)}, "
                f"Health Committee, {m.group(2)} (13th Legislature) — "
                "machine translation into English (OPUS-MT) of the TEI "
                "Parla-CLARIN encoding"
            )
        elif "Comisión de Sanidad" in title.text:
            title.text = "Assembly of Madrid, Health Committee"
        else:
            title.text = translator.translate_text(title.text)
    for meeting in root.findall(".//t:titleStmt/t:meeting", NS):
        meeting.set(f"{{{XML}}}lang", "en")
        if meeting.text:
            meeting.text = translator.translate_text(meeting.text)
    for measure in root.findall(".//t:extent/t:measure", NS):
        measure.set(f"{{{XML}}}lang", "en")
        if measure.get("unit") == "words":
            words = seg_words(body)
            measure.set("quantity", str(words))
            measure.text = f"{words} words"
        elif measure.get("unit") == "speeches":
            measure.text = f"{measure.get('quantity')} speeches"
    availability = root.find(".//t:availability/t:p", NS)
    if availability is not None:
        availability.set(f"{{{XML}}}lang", "en")
        availability.text = (
            "Official text of the Diario de Sesiones of the Assembly of "
            "Madrid, machine-translated into English with OPUS-MT "
            "(Helsinki-NLP/opus-mt-es-en, University of Helsinki); TEI "
            "encoding following Parla-CLARIN/ParlaMint, CC BY 4.0 licence "
            "with attribution. The Spanish version is authoritative."
        )
    project = root.find(".//t:projectDesc/t:p", NS)
    if project is not None:
        project.set(f"{{{XML}}}lang", "en")
        project.text = (
            "English machine translation of the Spanish ParlaMint session "
            "component, following the ParlaMint-en stage: sentence-level "
            "translation with OPUS-MT models (Helsinki-NLP/opus-mt-es-en, "
            "CTranslate2 int8 conversion verified by SHA-256), including "
            "speeches, headings and transcriber notes. Structure and "
            "turn xml:ids are preserved for alignment with the Spanish "
            "version. No proper-noun post-processing was applied. "
            "Machine translation contains typical NMT errors, including "
            "factual errors; the Spanish version is authoritative."
        )
    for name in root.findall(".//t:settingDesc//t:name", NS):
        name.set(f"{{{XML}}}lang", "en")
        if name.get("type") == "committee" and name.text:
            name.text = ("Health Committee"
                         if "Sanidad" in name.text
                         else translator.translate_text(name.text))
    revision = root.find(".//t:revisionDesc", NS)
    if revision is not None:
        change = etree.SubElement(revision, f"{{{TEI}}}change")
        change.set("when", args.date)
        change.text = (
            "Machine translation into English with OPUS-MT "
            "(Helsinki-NLP/opus-mt-es-en; CTranslate2 int8 conversion "
            f"{MODEL_REPO}, SHA-256 verified), sentence by sentence, "
            "including headings and transcriber notes, with "
            "traducir_diario_tei_en.py; structure and turn xml:ids "
            "preserved. Attribution: OPUS-MT by the University of "
            "Helsinki (CC BY 4.0 where applicable; the Helsinki-NLP "
            "model card declares Apache-2.0)."
        )
    recount_tags(root)
    tree.write(args.salida, xml_declaration=True, encoding="UTF-8",
               pretty_print=True)
    print(f"{args.salida}: {len(body.findall('.//t:u', NS))} turnos, "
          f"{n_sentences} frases traducidas ({n_unique} únicas), "
          f"{seg_words(body)} palabras en seg")


if __name__ == "__main__":
    main()
