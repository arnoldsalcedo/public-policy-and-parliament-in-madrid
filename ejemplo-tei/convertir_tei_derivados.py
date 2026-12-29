#!/usr/bin/env python3
"""Deriva CoNLL-U, vertical (CWB/noSketch) y metadatos TSV desde TEI ParlaMint.

Uso previsto (etapas ParlaMint por defecto):
  1. TEI de sesión (con o sin anotación lingüística .ana)
  2. Este script -> .conllu + .vert + -meta.tsv (+ registro CWB opcional)

Si el TEI trae anotación .ana (elementos s/w/pc con lemma/ana/msd, enlaces
UD-SYN y name para entidades), se vuelca tal cual: lemma, UPOS/XPOS, FEATS,
HEAD/DEPREL y NE en IOB en MISC.
Si no la trae (estado actual del Diario 737), se aplica una tokenización y
segmentación en frases básicas sobre el texto de los seg y las columnas
lingüísticas quedan a "_" en CoNLL-U y a "-" en vertical. Es un límite
declarado: los derivados son utilizables en concordancistas por forma y
metadatos de turno, pero no sustituyen la anotación .ana.

Las acotaciones (incident/vocal/gap) no se tokenizan como palabras habladas:
constan como comentarios en CoNLL-U, como etiquetas estructurales en
vertical y en la columna incidents del TSV.
"""
import argparse
import csv
import html
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

TEI = "http://www.tei-c.org/ns/1.0"
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"
NS = {"t": TEI}

TOKEN_RE = re.compile(
    r"\d+(?:[.,]\d+)+%?|\d+%?|[^\W\d_]+(?:[-'][^\W\d_]+)*|[^\s\w]",
    re.UNICODE,
)
# Abreviaturas tras las que un punto no cierra frase (español parlamentario).
ABBREV = {
    "sr", "sra", "sres", "sras", "d", "d.ª", "d.º", "dr", "dra", "núm",
    "num", "art", "pág", "pag", "pp", "etc", "ej", "aprox", "ud", "uds",
    "cap", "fig", "vol", "ed", "gral", "dir", "prof", "sta", "sto",
}
SENT_END = {".", "?", "!", "…"}


def local(tag):
    return tag.rsplit("}", 1)[-1]


def clean(text):
    return re.sub(r"\s+", " ", text or "").strip()


def esc(value):
    return html.escape(str(value), quote=True)


class Token:
    __slots__ = ("form", "lemma", "upos", "xpos", "feats", "head", "deprel",
                 "misc", "xml_id", "space_after")

    def __init__(self, form):
        self.form = form
        self.lemma = self.upos = self.xpos = self.feats = "_"
        self.head = self.deprel = "_"
        self.misc = []
        self.xml_id = None
        self.space_after = True


def tokenize(text):
    """Tokeniza conservando si había espacio tras cada token."""
    tokens = []
    matches = list(TOKEN_RE.finditer(text))
    for i, m in enumerate(matches):
        tok = Token(m.group(0))
        if i + 1 < len(matches):
            tok.space_after = matches[i + 1].start() > m.end()
        tokens.append(tok)
    return tokens


def split_sentences(tokens):
    """Segmentación básica en frases sobre tokens ya separados."""
    sentences, current = [], []
    for i, tok in enumerate(tokens):
        current.append(tok)
        if tok.form in SENT_END:
            prev = tokens[i - 1].form.lower() if i else ""
            nxt = tokens[i + 1].form if i + 1 < len(tokens) else None
            if tok.form == "." and (prev in ABBREV or len(prev) == 1):
                continue
            if nxt is not None and not (nxt[:1].isupper() or nxt[:1].isdigit()
                                        or nxt in "¿¡«\"'("):
                continue
            sentences.append(current)
            current = []
    if current:
        sentences.append(current)
    return [s for s in sentences if s]


def seg_events(seg):
    """Recorre un seg en orden: ('text', str) | ('event', tipo, desc)."""
    if seg.text:
        yield "text", seg.text
    for child in seg:
        name = local(child.tag)
        if name in ("incident", "vocal", "gap"):
            desc = clean("".join(child.itertext()))
            tipo = child.get("type") or child.get("reason") or name
            yield "event", f"{name}:{tipo}", desc
        else:
            # name/foreign/etc.: su texto sí es habla.
            yield "text", "".join(child.itertext())
        if child.tail:
            yield "text", child.tail


def ana_sentences(u):
    """Frases desde anotación .ana (s/w/pc), o None si no hay."""
    s_elems = u.findall(".//t:s", NS)
    if not s_elems:
        return None, []
    # Enlaces de dependencia UD-SYN: target="#head #dep" (targFunc).
    deps = {}
    for link in u.findall(".//t:linkGrp[@type='UD-SYN']/t:link", NS):
        targets = [t.lstrip("#") for t in (link.get("target") or "").split()]
        ana = (link.get("ana") or "").split(":")[-1] or "_"
        if len(targets) == 2:
            deps[targets[1]] = (targets[0], ana)
    sentences = []
    for s in s_elems:
        tokens = []
        # Entidades nombradas: name envuelve tokens (IOB).
        ne_of = {}
        for name_el in s.findall(".//t:name", NS):
            tipo = name_el.get("type") or "NE"
            inner = [e for e in name_el.iter()
                     if local(e.tag) in ("w", "pc")]
            for j, e in enumerate(inner):
                ne_of[id(e)] = ("B-" if j == 0 else "I-") + tipo
        for e in s.iter():
            if local(e.tag) not in ("w", "pc"):
                continue
            tok = Token(clean("".join(e.itertext())))
            tok.xml_id = e.get(XML_ID)
            tok.lemma = e.get("lemma") or "_"
            ana = e.get("ana") or ""
            # ana tipo "mte:Ncmsn" (MSD) o "ud:NOUN" según el corpus.
            if ":" in ana:
                pref, val = ana.split(":", 1)
                if pref.lower() in ("ud", "upos"):
                    tok.upos = val
                else:
                    tok.xpos = val
            elif ana:
                tok.xpos = ana
            # ParlaMint .ana: pos=UPOS; msd="UPosTag=NOUN|Gender=Fem|..."
            if e.get("pos"):
                tok.upos = e.get("pos")
            msd = e.get("msd") or ""
            if msd:
                feats = []
                for part in msd.split("|"):
                    if part.startswith("UPosTag="):
                        if tok.upos == "_":
                            tok.upos = part.split("=", 1)[1]
                    elif "=" in part:
                        feats.append(part)
                if feats:
                    tok.feats = "|".join(sorted(feats))
            if local(e.tag) == "pc" and tok.upos == "_":
                tok.upos = "PUNCT"
            tok.feats = e.get("feats") or tok.feats
            if e.get("join") == "right":
                tok.space_after = False
            if id(e) in ne_of:
                tok.misc.append(f"NE={ne_of[id(e)]}")
            tokens.append(tok)
        # HEAD como índice dentro de la frase.
        pos = {t.xml_id: i + 1 for i, t in enumerate(tokens) if t.xml_id}
        for tok in tokens:
            if tok.xml_id in deps:
                head_id, deprel = deps[tok.xml_id]
                if head_id == tok.xml_id:
                    # Raíz UD-SYN (head=dep=self) -> HEAD 0 en CoNLL-U.
                    tok.head, tok.deprel = "0", "root"
                else:
                    tok.head = str(pos.get(head_id, 0))
                    tok.deprel = deprel
            elif deps:
                tok.head, tok.deprel = "0", "root"
        if tokens:
            sentences.append(tokens)
    return sentences, []


def turn_sentences(u):
    """(frases, eventos, anotado) de un turno u."""
    sentences, _ = ana_sentences(u)
    events = []
    for seg in u.findall("t:seg", NS):
        for ev in seg_events(seg):
            if ev[0] == "event":
                events.append((ev[1], ev[2]))
    if sentences is not None:
        return sentences, events, True
    sentences = []
    for seg in u.findall("t:seg", NS):
        text = " ".join(clean(t) for kind, *rest in seg_events(seg)
                        if kind == "text" for t in [rest[0]] if clean(t))
        if text:
            sentences.extend(split_sentences(tokenize(text)))
    return sentences, events, False


def load_people(root_path):
    """personas y organizaciones desde la raíz teiCorpus, si se pasa."""
    people, orgs = {}, {}
    if not root_path:
        return people, orgs
    root = ET.parse(root_path).getroot()
    for org in root.findall(".//t:listOrg/t:org", NS):
        name = org.find("t:orgName", NS)
        orgs[org.get(XML_ID)] = clean("".join(name.itertext())) if name is not None else ""
    for person in root.findall(".//t:listPerson/t:person", NS):
        pid = person.get(XML_ID)
        pn = person.find("t:persName", NS)
        fore = pn.findtext("t:forename", "", NS) if pn is not None else ""
        surn = " ".join(e.text or "" for e in pn.findall("t:surname", NS)) if pn is not None else ""
        sex_el = person.find("t:sex", NS)
        group = ""
        for aff in person.findall("t:affiliation", NS):
            ref = (aff.get("ref") or "").lstrip("#")
            if ref in orgs and aff.get("role") == "member" and "grupo" in ref:
                group = orgs[ref]
                break
        people[pid] = {
            "name": clean(f"{fore} {surn}"),
            "sex": sex_el.get("value", "") if sex_el is not None else "",
            "group": group,
        }
    return people, orgs


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("tei", help="TEI de sesión (con o sin .ana)")
    ap.add_argument("--raiz", help="teiCorpus con listPerson/listOrg")
    ap.add_argument("--salida", help="prefijo de salida (defecto: el del TEI)")
    ap.add_argument("--registro", action="store_true",
                    help="generar también el registro CWB/noSketch")
    args = ap.parse_args()

    tei_path = Path(args.tei)
    prefix = Path(args.salida) if args.salida else tei_path.with_suffix("")
    if prefix.name.endswith(".ana"):
        prefix = prefix.with_name(prefix.name[:-4])
    root = ET.parse(tei_path).getroot()
    people, _ = load_people(args.raiz)

    doc_id = root.get(XML_ID) or tei_path.stem
    title_el = root.find(".//t:titleStmt/t:title[@type='main']", NS)
    title = clean(title_el.text) if title_el is not None else doc_id
    meeting = root.find(".//t:titleStmt/t:meeting[@ana='#parla.sitting']", NS)
    meeting_txt = clean(meeting.text) if meeting is not None else ""

    conllu, vert, meta = [], [], []
    vert.append(f'<text id="{esc(doc_id)}" title="{esc(title)}" '
                f'meeting="{esc(meeting_txt)}" source="{esc(tei_path.name)}">')
    n_turns = n_sents = n_tokens = n_words = 0
    annotated = None

    for div in root.findall(".//t:div[@type='debateSection']", NS):
        sec_id = div.get(XML_ID) or ""
        head_el = div.find("t:head", NS)
        head = clean("".join(head_el.itertext())) if head_el is not None else ""
        for u in div.findall("t:u", NS):
            n_turns += 1
            turn_id = u.get(XML_ID) or f"u{n_turns}"
            speaker = (u.get("who") or "").lstrip("#")
            ana_tokens = [a.lstrip("#") for a in (u.get("ana") or "").split()]
            role = next((a for a in ana_tokens if not a.startswith("turno.")), "")
            turn_type = next((a.split(".", 1)[1] for a in ana_tokens
                              if a.startswith("turno.")), "")
            corresp = (u.get("corresp") or "").lstrip("#")
            person = people.get(speaker, {})
            sentences, events, is_ana = turn_sentences(u)
            annotated = is_ana if annotated is None else annotated and is_ana
            t_tokens = sum(len(s) for s in sentences)
            t_words = sum(1 for s in sentences for t in s
                          if any(c.isalpha() for c in t.form))
            n_sents += len(sentences)
            n_tokens += t_tokens
            n_words += t_words

            meta.append({
                "doc_id": doc_id, "section_id": sec_id, "section_head": head,
                "turn_id": turn_id, "speaker_id": speaker,
                "speaker_name": person.get("name", ""),
                "speaker_sex": person.get("sex", ""),
                "speaker_group": person.get("group", ""),
                "role": role, "turn_type": turn_type, "corresp": corresp,
                "sentences": len(sentences), "tokens": t_tokens,
                "words": t_words,
                "incidents": "; ".join(f"{k} ({d})" for k, d in events),
            })

            vert.append(
                f'<speech id="{esc(turn_id)}" speaker="{esc(speaker)}" '
                f'speaker_name="{esc(person.get("name", ""))}" '
                f'group="{esc(person.get("group", ""))}" role="{esc(role)}" '
                f'turn_type="{esc(turn_type)}" corresp="{esc(corresp)}" '
                f'section="{esc(sec_id)}">')
            for kind, desc in events:
                vert.append(f'<incident type="{esc(kind)}" desc="{esc(desc)}"/>')
            for si, sent in enumerate(sentences, 1):
                sent_id = f"{turn_id}.s{si}"
                text = ""
                for t in sent:
                    text += t.form + (" " if t.space_after else "")
                conllu.append(f"# sent_id = {sent_id}")
                conllu.append(f"# text = {text.strip()}")
                conllu.append(f"# doc_id = {doc_id}")
                conllu.append(f"# section_id = {sec_id}")
                conllu.append(f"# turn_id = {turn_id}")
                conllu.append(f"# speaker_id = {speaker}")
                if person.get("name"):
                    conllu.append(f"# speaker_name = {person['name']}")
                if person.get("group"):
                    conllu.append(f"# speaker_group = {person['group']}")
                conllu.append(f"# role = {role}")
                conllu.append(f"# turn_type = {turn_type}")
                if corresp:
                    conllu.append(f"# corresp = {corresp}")
                if si == 1:
                    for kind, desc in events:
                        conllu.append(f"# incident = {kind} ({desc})")
                vert.append(f'<s id="{esc(sent_id)}">')
                for i, t in enumerate(sent, 1):
                    misc = list(t.misc)
                    if t.xml_id:
                        misc.append(f"TokenId={t.xml_id}")
                    if not t.space_after and i < len(sent):
                        misc.append("SpaceAfter=No")
                    conllu.append("\t".join([
                        str(i), t.form, t.lemma, t.upos, t.xpos, t.feats,
                        t.head, t.deprel, "_",
                        "|".join(misc) if misc else "_",
                    ]))
                    vert.append("\t".join([
                        t.form,
                        t.lemma if t.lemma != "_" else "-",
                        t.upos if t.upos != "_" else "-",
                        t.xpos if t.xpos != "_" else "-",
                        t.feats if t.feats != "_" else "-",
                        next((m[3:] for m in t.misc if m.startswith("NE=")), "-"),
                    ]))
                conllu.append("")
                vert.append("</s>")
            vert.append("</speech>")
    vert.append("</text>")

    conllu_path = prefix.with_suffix(".conllu")
    vert_path = prefix.with_suffix(".vert")
    meta_path = Path(str(prefix) + "-meta.tsv")
    conllu_path.write_text("\n".join(conllu) + "\n", encoding="utf-8")
    vert_path.write_text("\n".join(vert) + "\n", encoding="utf-8")
    with meta_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(meta[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(meta)

    if args.registro:
        reg_path = Path(str(prefix) + ".registry")
        reg_path.write_text(REGISTRY.format(
            name=re.sub(r"[^A-Z0-9_]", "_", doc_id.upper()),
            vert=vert_path.name), encoding="utf-8")
        print(f"registro: {reg_path}")

    print(f"turnos: {n_turns}  frases: {n_sents}  tokens: {n_tokens}  "
          f"palabras: {n_words}")
    print(f"anotación .ana: {'sí' if annotated else 'no (tokenización básica, columnas lingüísticas vacías)'}")
    print(f"conllu: {conllu_path}\nvertical: {vert_path}\nmetadatos: {meta_path}")
    return 0


REGISTRY = """# Registro CWB/noSketch Engine para {name}
# Ajustar HOME/INFO a la ruta de indexación antes de compilar con cwb-encode.
NAME "{name}"
ID {name}
HOME /ruta/al/corpus/{name}
INFO /ruta/al/corpus/{name}/.info

ATTRIBUTE word
ATTRIBUTE lemma
ATTRIBUTE pos
ATTRIBUTE msd
ATTRIBUTE feats
ATTRIBUTE ner

STRUCTURE text
STRUCTURE text_id
STRUCTURE text_title
STRUCTURE text_meeting
STRUCTURE text_source
STRUCTURE speech
STRUCTURE speech_id
STRUCTURE speech_speaker
STRUCTURE speech_speaker_name
STRUCTURE speech_group
STRUCTURE speech_role
STRUCTURE speech_turn_type
STRUCTURE speech_corresp
STRUCTURE speech_section
STRUCTURE s
STRUCTURE s_id
STRUCTURE incident
STRUCTURE incident_type
STRUCTURE incident_desc
"""

if __name__ == "__main__":
    sys.exit(main())
