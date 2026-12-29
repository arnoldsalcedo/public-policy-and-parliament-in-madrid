#!/usr/bin/env python3
"""Convierte el texto (pdftotext -layout) de un Diario de Sesiones de la
Asamblea de Madrid a un componente TEI de sesión válido contra el esquema
estricto ParlaMint-TEI.rng (personalización Parla-CLARIN de CLARIN ERIC):
cabecera ParlaMint completa, div type=debateSection por punto del orden
del día, turno (u who=... ana="#chair|#regular|#guest
#turno.intervencion|#turno.replica|#turno.duplica"), notas del
transcriptor (note) y saltos de página impresa (pb n=...).

Tipo de turno (segundo token de @ana, taxonomía parla-turnos de la raíz):
en una pregunta oral (PCOC/PCOP) el primer turno de cada bando es
intervención (formulación de quien pregunta, respuesta de quien
comparece); los turnos posteriores de quien pregunta son réplica y los
posteriores de quien comparece, dúplica, incluidas rondas extra por
tiempo restante y continuaciones tras aviso de la presidencia. Se
clasifica por bando, no por nombre: el encabezado del compareciente
incluye el cargo y puede variar o traer erratas entre turnos.
Presidencia y puntos que no son pregunta oral: intervención.

Las listas de personas y organizaciones no van en el componente: en
ParlaMint viven en la cabecera de la raíz teiCorpus. El conversor las
imprime por stdout para construir ese registro.

Uso: convertir_diario_tei.py diario.txt salida.xml --numero 737 \
     --fecha 2026-04-06 --organo "Comisión de Sanidad" \
     --fuente-url "https://mediateca.asambleamadrid.es/watch?id=..."
Validación: python3 validar_tei.py salida.xml
"""
import argparse, json, re, unicodedata
from collections import Counter
from datetime import date
import xml.etree.ElementTree as ET

TEI = "http://www.tei-c.org/ns/1.0"
XML = "http://www.w3.org/XML/1998/namespace"
ET.register_namespace("", TEI)
ET.register_namespace("xml", XML)

SPEAKER = re.compile(r"^\s*(La Sra\.|El Sr\.)\s+([A-ZÁÉÍÓÚÜÑ][^:]{2,140}):\s*(.*)$")
# Encabezado de orador partido entre líneas por cargo largo, p. ej.
# «El Sr. DIRECTOR GENERAL DE GESTIÓN ECONÓMICO-FINANCIERA (Nieves» /
# «González): …»: sin unirlo, la respuesta queda incrustada en el turno
# anterior (Diario 737, antiguos u71/u76/u79/u82).
SPEAKER_START = re.compile(r"^\s*(La Sra\.|El Sr\.)\s+[A-ZÁÉÍÓÚÜÑ]")
# Punto del orden del día sin expediente, con guiones: ruegos y preguntas.
SECTION = re.compile(r"^\s*─+\s*(.+?)\.?\s*─+\s*$")
# Pie editorial del Diario: no es texto de la sesión.
EDITORIAL = re.compile(r"^\s*DIRECCIÓN DE GESTIÓN PARLAMENTARIA")
SESSION_NOTE = re.compile(r"^\(Se (?:abre|levanta) la sesión.*\)\.$")
AGENDA = re.compile(r"^\s*((?:(?:PCOC|PCOP|PNL|C|PL|PROP\.?L|I|M)-[\d/]+(?:\s+RGEP\.[\d.]+)?|Enmienda a la totalidad.*|Toma en consideración.*)\..*)$")
PAGE = re.compile(r"^\s*(\d{5})\s*$")
HEADER = re.compile(r"DIARIO DE SESIONES DE LA ASAMBLEA DE MADRID")

# Grupo conocido solo cuando consta en el propio Diario/contexto verificado.
GROUPS = {
    "CARMONA OSORIO": "Más Madrid",
    "CUARTERO LORENZO": "Vox en Madrid",
    "BONMATÍ GARCÍA": "Socialista",
    "MARBÁN DE FRUTOS": "Popular",
}

PROJECT = "Public Policy and Parliament in Madrid"
REPO_URL = "https://github.com/arnoldsalcedo/public-policy-and-parliament-in-madrid"
LICENCE = "http://creativecommons.org/licenses/by/4.0/"

def slug(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()

def q(tag):
    return f"{{{TEI}}}{tag}"

def el(parent, tag, text=None, **attrs):
    """Crea un elemento TEI; lang/id se traducen a xml:lang/xml:id."""
    fixed = {}
    for k, v in attrs.items():
        if v is None:
            continue
        fixed[{ "lang": f"{{{XML}}}lang", "id": f"{{{XML}}}id"}.get(k, k)] = str(v)
    e = ET.SubElement(parent, q(tag), fixed)
    if text:
        e.text = text
    return e

def normalize_name(name):
    """Quita acotaciones del encabezado que no son identidad: en pleno,
    «PÉREZ (Desde los escaños.)» y «CONSEJERO … (García Martín.- Desde
    los escaños.)» duplicaban persona frente al encabezado sin acotación."""
    name = re.sub(r"\.?\s*-?\s*Desde los escaños\.?\s*(?=\))", "", name, flags=re.I)
    name = re.sub(r"\s*\(\s*\)\s*$", "", name)
    return re.sub(r"\s+", " ", name).strip()

def role(name):
    """Rol ParlaMint del turno (@ana): presidencia, compareciente o resto."""
    if name.startswith(("PRESIDENTE", "PRESIDENTA", "VICEPRESIDENT", "SECRETARI")) and "COMUNIDAD" not in name:
        return "#chair"
    if any(k in name for k in ("DIRECTOR", "CONSEJER", "PRESIDENTA DE LA COMUNIDAD",
                               "PRESIDENTE DE LA COMUNIDAD", "VICECONSEJER")):
        return "#guest"  # Gobierno/compareciente
    return "#regular"

ORAL_QUESTION = re.compile(r"^(?:PCOC|PCOP)-")

def turn_type(name, title, seen):
    """Tipo de turno según la secuencia de pregunta oral.

    seen: bandos (#regular/#guest) que ya han intervenido en esta
    sección. Primer turno de cada bando: intervención (formulación o
    respuesta). Posteriores: réplica si pregunta, dúplica si comparece.
    Por bando y no por nombre: el encabezado del compareciente incluye
    el cargo y puede variar o traer erratas entre turnos (Diario 737:
    «Director Geneal…» frente a «Director General…», misma persona).
    Presidencia y secciones sin pregunta oral: intervención.
    """
    r = role(name)
    if r == "#chair" or not ORAL_QUESTION.match(title):
        return "intervencion"
    if r not in seen:
        seen.add(r)
        return "intervencion"
    return "replica" if r == "#regular" else "duplica"

def fill_tags_decl(root, namespace_el):
    """Rellena tagsDecl con el recuento real de elementos del documento."""
    counts = Counter(e.tag.split("}")[1] for e in root.iter())
    # tagUsage aún no existe: habrá uno por cada tipo de elemento distinto,
    # incluidos tagsDecl/namespace/tagUsage ya presentes o por crear.
    counts["tagUsage"] = len(set(counts) | {"tagUsage"})
    for gi in sorted(counts):
        el(namespace_el, "tagUsage", gi, gi=gi, occurs=counts[gi])

def build_tei(a, debates, persons):
    n_turns = sum(1 for _, items in debates for kind, _ in items if kind == "u")
    n_words = sum(len(re.sub(r"\s+", " ", para).split())
                  for _, items in debates for kind, data in items if kind == "u"
                  for para in data[1] if para)
    today = date.today().isoformat()

    root = ET.Element(q("TEI"), {
        f"{{{XML}}}id": f"ParlaMint-ES-MAD_{a.fecha}-{slug(a.organo)}-{a.numero}",
        f"{{{XML}}}lang": "es", "ana": "#parla.sitting"})
    header = el(root, "teiHeader")
    fd = el(header, "fileDesc")
    ts = el(fd, "titleStmt")
    el(ts, "title", f"Diario de Sesiones núm. {a.numero}, {a.organo}, {a.fecha} "
                    f"({a.legislatura} Legislatura) — codificación TEI Parla-CLARIN",
       type="main", lang="es")
    el(ts, "title", f"Asamblea de Madrid, {a.organo}", type="sub", lang="es")
    el(ts, "meeting", f"Sesión plenaria, {a.fecha}" if a.organo == "Pleno" else f"Sesión de la {a.organo}, {a.fecha}",
       ana="#parla.sitting", corresp="#asamblea-madrid", lang="es")
    el(ts, "meeting", f"{a.legislatura} Legislatura",
       ana="#parla.term", corresp="#asamblea-madrid", n=a.legislatura, lang="es")
    es = el(fd, "editionStmt")
    el(es, "edition", "1.0")
    extent = el(fd, "extent")
    el(extent, "measure", f"{n_turns} intervenciones",
       unit="speeches", quantity=n_turns, lang="es")
    el(extent, "measure", f"{n_words} palabras",
       unit="words", quantity=n_words, lang="es")
    ps = el(fd, "publicationStmt")
    pub = el(ps, "publisher", lang="es")
    el(pub, "orgName", PROJECT, lang="es")
    el(ps, "idno", REPO_URL, type="URI")
    avail = el(ps, "availability", status="free")
    el(avail, "licence", LICENCE)
    el(avail, "p", "Texto oficial del Diario de Sesiones de la Asamblea de "
                   "Madrid; codificación TEI según Parla-CLARIN/ParlaMint, "
                   "licencia CC BY 4.0 con atribución.", lang="es")
    el(ps, "date", today, when=today)
    sd = el(fd, "sourceDesc")
    bibl = el(sd, "bibl")
    el(bibl, "title", f"Diario de Sesiones de la Asamblea de Madrid núm. {a.numero}",
       lang="es")
    spub = el(bibl, "publisher", lang="es")
    el(spub, "orgName", "Asamblea de Madrid", lang="es")
    el(bibl, "idno", a.fuente_url, type="URI")
    el(bibl, "date", a.fecha, when=a.fecha)
    if a.mediateca_url:
        # Alineación temporal: la grabación de la mediateca consta en
        # sourceDesc/recordingStmt (media = página de visionado, no un
        # flujo directo inventado). Las horas son apertura y
        # levantamiento según el Diario, no duración verificada de la
        # grabación. Sin tiempos por turno verificados no se asigna
        # @source a ningún u: ver --tiempos-turnos.
        rec = el(el(sd, "recordingStmt"), "recording", type="video")
        el(rec, "media", mimeType="text/html", url=a.mediateca_url)
        if a.hora_inicio or a.hora_fin:
            el(rec, "time",
               f"{a.hora_inicio or '?'}–{a.hora_fin or '?'} "
               "(apertura y levantamiento según el Diario)",
               **{"from": f"{a.fecha}T{a.hora_inicio}" if a.hora_inicio else None,
                  "to": f"{a.fecha}T{a.hora_fin}" if a.hora_fin else None})

    enc = el(header, "encodingDesc")
    proj = el(enc, "projectDesc")
    el(proj, "p", "Componente de sesión TEI válido contra ParlaMint-TEI.rng. "
                  "Un debateSection por punto del orden del día y un u por "
                  "turno literal, con @who enlazando a la persona y @ana con "
                  "su rol (#chair presidencia, #guest compareciente, "
                  "#regular resto) y su tipo de turno según la secuencia de "
                  "pregunta oral (#turno.intervencion formulación/respuesta "
                  "y presidencia, #turno.replica turnos posteriores de quien "
                  "pregunta, #turno.duplica turnos posteriores de quien "
                  "comparece). Las listas de personas y organizaciones "
                  "van en la cabecera de la raíz teiCorpus, no en el "
                  "componente, según ParlaMint. La grabación de la "
                  "mediateca consta en sourceDesc/recordingStmt; un "
                  "turno solo lleva @source con start= cuando su "
                  "tiempo de inicio está verificado "
                  "(--tiempos-turnos), nunca estimado.", lang="es")
    tags = el(enc, "tagsDecl")
    namespace_el = el(tags, "namespace", name=TEI)

    pd = el(header, "profileDesc")
    setting = el(el(pd, "settingDesc"), "setting")
    el(setting, "name", "Asamblea de Madrid", type="parliament", lang="es")
    el(setting, "name", a.organo, type="plenary" if a.organo == "Pleno" else "committee", lang="es")
    el(setting, "date", a.fecha, when=a.fecha)

    rev = el(header, "revisionDesc")
    el(rev, "change", "Conversión del Diario a TEI con convertir_diario_tei.py; "
                      "tipo de turno (intervención/réplica/dúplica) codificado "
                      "en @ana según la secuencia de pregunta oral; "
                      "encabezados de compareciente con cargo largo "
                      "reconocidos aunque se partan entre líneas, ruegos "
                      "y preguntas en sección propia y pie editorial "
                      "fuera del texto, sin tocar el texto literal; "
                      "grabación de la mediateca en recordingStmt y "
                      "alineación por turno solo con tiempos "
                      "verificados; validado contra ParlaMint-TEI.rng.",
       when=today)

    text_el = el(root, "text", ana="#parla.sitting", lang="es")
    body = el(text_el, "body")
    n = 0
    types = Counter()
    for i, (title, items) in enumerate((d for d in debates if d[1]), 1):
        has_turns = any(kind == "u" for kind, _ in items)
        div = el(body, "div", type="debateSection" if has_turns else "commentSection",
                 id=f"debate-{i}")
        el(div, "head", title)
        seen = set()
        for kind, data in items:
            if kind == "note":
                el(div, "note", data, type="transcriber")
            else:
                name, paras, pg = data
                n += 1
                tipo = turn_type(name, title, seen)
                types[tipo] += 1
                fuente = None
                if a.tiempos.get(f"u{n}") is not None and a.mediateca_url:
                    sep = "&" if "?" in a.mediateca_url else "?"
                    fuente = (f"{a.mediateca_url}{sep}"
                              f"start={int(a.tiempos[f'u{n}'])}")
                who = slug(name)
                # Genéricos de Mesa colisionan entre órganos (@presidenta de
                # Sanidad != presidenta de otra comisión): sufijo de órgano
                # fuera de Sanidad, donde el id histórico se conserva.
                if who in ("presidente", "presidenta", "vicepresidente",
                           "vicepresidenta", "vicepresidente-primero",
                           "vicepresidenta-primera", "vicepresidente-segundo",
                           "vicepresidenta-segunda", "secretario", "secretaria",
                           "letrado", "letrada") and slug(a.organo) != "comision-de-sanidad":
                    who = f"{who}-{slug(a.organo)}"
                u = el(div, "u", who="#" + who,
                       ana=f"{role(name)} #turno.{tipo}", id=f"u{n}",
                       source=fuente)
                if pg:
                    el(u, "pb", n=pg)
                for para in paras:
                    if para:
                        el(u, "seg", re.sub(r"\s+", " ", para))
    fill_tags_decl(root, namespace_el)
    return root, n, types

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("txt"); ap.add_argument("xml")
    ap.add_argument("--numero", required=True)
    ap.add_argument("--fecha", required=True)
    ap.add_argument("--organo", required=True)
    ap.add_argument("--legislatura", default="XIII")
    ap.add_argument("--fuente-url", default="https://mediateca.asambleamadrid.es/",
                    help="URL de la sesión en la mediateca o del Diario")
    ap.add_argument("--mediateca-url", default=None,
                    help="URL de visionado en la mediateca, sin start=")
    ap.add_argument("--hora-inicio", default=None,
                    help="hora de apertura según el Diario (HH:MM:SS)")
    ap.add_argument("--hora-fin", default=None,
                    help="hora de levantamiento según el Diario (HH:MM:SS)")
    ap.add_argument("--tiempos-turnos", default=None,
                    help='JSON {"turnos": {"u10": segundos}} con inicios '
                         "verificados por turno; sin él, ningún u lleva "
                         "@source temporal")
    a = ap.parse_args()
    a.tiempos = {}
    if a.tiempos_turnos:
        datos = json.load(open(a.tiempos_turnos, encoding="utf-8"))
        a.tiempos = datos.get("turnos", {})

    lines = open(a.txt, encoding="utf-8").read().splitlines()
    # Encabezados de orador partidos entre líneas (cargo largo, nombre
    # entre paréntesis partido): unir hasta que el encabezado cierre con
    # «):» o «:», como mucho tres líneas.
    joined, i = [], 0
    while i < len(lines):
        line = lines[i]
        if SPEAKER_START.match(line) and not SPEAKER.match(line):
            for _ in range(3):
                if i + 1 >= len(lines):
                    break
                i += 1
                line = line.rstrip() + " " + lines[i].strip()
                if SPEAKER.match(line):
                    break
        joined.append(line); i += 1
    lines = joined
    # El cuerpo empieza tras el sumario: "(Se abre la sesión"
    start = next(i for i, l in enumerate(lines) if "(Se abre la sesión" in l)

    persons = {}
    debates = []  # (titulo, [elementos (tipo, datos)])
    current = ("Apertura y orden del día", [])
    debates.append(current)
    turn = None  # [speaker, [parrafos], pagina]

    def flush():
        nonlocal turn
        if turn:
            current[1].append(("u", turn)); turn = None

    page = None
    resume = None  # orador que continúa tras un encabezado de sección
    for raw in lines[start:]:
        if EDITORIAL.match(raw):
            break  # pie editorial: fuera del texto de la sesión
        line = raw.rstrip()
        if HEADER.search(line) or line.strip() == "\f":
            continue
        m = PAGE.match(line)
        if m:
            page = m.group(1); continue
        s = SPEAKER.match(line)
        if s and s.group(2).strip().isupper() or (s and "(" in s.group(2)):
            flush()
            name = normalize_name(s.group(2).strip())
            persons.setdefault(name, GROUPS.get(name))
            turn = [name, [s.group(3).strip()], page]
            continue
        g = AGENDA.match(line)
        if g:
            flush()
            current = (g.group(1).strip(), [])
            debates.append(current)
            continue
        sec = SECTION.match(line)
        if sec:
            # Ruegos y preguntas: sección propia; quien seguía hablando
            # (la presidencia) continúa en un turno nuevo de la sección.
            resume = turn[0] if turn else None
            flush()
            current = (sec.group(1).strip().capitalize(), [])
            debates.append(current)
            continue
        text = line.strip()
        if not text:
            if turn and turn[1][-1]:
                turn[1].append("")
            continue
        if SESSION_NOTE.match(text):
            flush()
            current[1].append(("note", text)); continue
        if text.startswith("(") and text.endswith(").") and not turn:
            current[1].append(("note", text)); continue
        if not turn and resume:
            turn = [resume, [text], page]; resume = None; continue
        if turn:
            if turn[1][-1]:
                turn[1][-1] += " " + text
            else:
                turn[1][-1] = text
        else:
            # Continuación del título del punto del orden del día
            debates[-1] = (debates[-1][0] + " " + text, debates[-1][1])
            current = debates[-1]
    flush()

    root, n_turns, types = build_tei(a, debates, persons)
    ET.indent(root)
    ET.ElementTree(root).write(a.xml, encoding="utf-8", xml_declaration=True)
    print(f"turnos={n_turns} oradores={len(persons)} "
          f"debates={sum(1 for _, i in debates if i)} "
          f"intervencion={types['intervencion']} replica={types['replica']} "
          f"duplica={types['duplica']}")
    for name, group in persons.items():
        print(f"  #{slug(name)} {name.title()}"
              + (f" — Grupo Parlamentario {group}" if group else ""))

if __name__ == "__main__":
    main()
