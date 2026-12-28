#!/usr/bin/env python3
"""Convierte el texto (pdftotext -layout) de un Diario de Sesiones de la
Asamblea de Madrid a XML TEI siguiendo las recomendaciones Parla-CLARIN:
sesión (div type=session), debate por punto del orden del día
(div type=debate), turno (u who=...), notas del transcriptor (note) y
saltos de página impresa (pb n=...).

Uso: convertir_diario_tei.py diario.txt salida.xml --numero 284 \
     --fecha 2024-09-16 --organo "Comisión de Sanidad"
"""
import argparse, re, unicodedata
import xml.etree.ElementTree as ET

TEI = "http://www.tei-c.org/ns/1.0"
ET.register_namespace("", TEI)
ET.register_namespace("xml", "http://www.w3.org/XML/1998/namespace")

SPEAKER = re.compile(r"^\s*(La Sra\.|El Sr\.)\s+([A-ZÁÉÍÓÚÜÑ][^:]{2,90}):\s*(.*)$")
AGENDA = re.compile(r"^\s*((?:PCOC|PCOP|PNL|C|PL|PROP\.?L)-[\d/]+(?:\s+RGEP\.[\d.]+)?\..*)$")
PAGE = re.compile(r"^\s*(\d{5})\s*$")
HEADER = re.compile(r"DIARIO DE SESIONES DE LA ASAMBLEA DE MADRID")

# Grupo conocido solo cuando consta en el propio Diario/contexto verificado.
GROUPS = {
    "CARMONA OSORIO": "Más Madrid",
    "CUARTERO LORENZO": "Vox en Madrid",
    "BONMATÍ GARCÍA": "Socialista",
    "MARBÁN DE FRUTOS": "Popular",
}

def slug(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()

def q(tag):
    return f"{{{TEI}}}{tag}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("txt"); ap.add_argument("xml")
    ap.add_argument("--numero", required=True)
    ap.add_argument("--fecha", required=True)
    ap.add_argument("--organo", required=True)
    ap.add_argument("--legislatura", default="XIII")
    a = ap.parse_args()

    lines = open(a.txt, encoding="utf-8").read().splitlines()
    # Encabezados de orador partidos en dos líneas: unir con la siguiente.
    joined, i = [], 0
    while i < len(lines):
        if (re.match(r"^\s*(La Sra\.|El Sr\.)\s+[A-ZÁÉÍÓÚÜÑ ]+$", lines[i])
                and i + 1 < len(lines) and re.match(r"^\s*\([^)]*\):", lines[i + 1])):
            joined.append(lines[i].rstrip() + " " + lines[i + 1].strip()); i += 2
        else:
            joined.append(lines[i]); i += 1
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
    for raw in lines[start:]:
        line = raw.rstrip()
        if HEADER.search(line) or line.strip() == "\f":
            continue
        m = PAGE.match(line)
        if m:
            page = m.group(1); continue
        s = SPEAKER.match(line)
        if s and s.group(2).strip().isupper() or (s and "(" in s.group(2)):
            flush()
            name = s.group(2).strip()
            persons.setdefault(name, GROUPS.get(name))
            turn = [name, [s.group(3).strip()], page]
            continue
        g = AGENDA.match(line)
        if g:
            flush()
            current = (g.group(1).strip(), [])
            debates.append(current)
            continue
        text = line.strip()
        if not text:
            if turn and turn[1][-1]:
                turn[1].append("")
            continue
        if text.startswith("(") and text.endswith(").") and not turn:
            current[1].append(("note", text)); continue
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

    root = ET.Element(q("TEI"))
    header = ET.SubElement(root, q("teiHeader"))
    fd = ET.SubElement(header, q("fileDesc"))
    ts = ET.SubElement(fd, q("titleStmt"))
    ET.SubElement(ts, q("title")).text = (
        f"Diario de Sesiones núm. {a.numero}, {a.organo}, {a.fecha} "
        f"({a.legislatura} Legislatura) — codificación TEI Parla-CLARIN")
    ps = ET.SubElement(fd, q("publicationStmt"))
    ET.SubElement(ps, q("p")).text = (
        "Ejemplo de codificación TEI según Parla-CLARIN; texto oficial del "
        "Diario de Sesiones de la Asamblea de Madrid.")
    sd = ET.SubElement(fd, q("sourceDesc"))
    ET.SubElement(sd, q("p")).text = (
        f"Asamblea de Madrid, Diario de Sesiones núm. {a.numero}, "
        f"{a.organo}, sesión de {a.fecha}.")
    pd = ET.SubElement(header, q("profileDesc"))
    part = ET.SubElement(pd, q("particDesc"))
    lp = ET.SubElement(part, q("listPerson"))
    for name, group in persons.items():
        p = ET.SubElement(lp, q("person"), {f"{{http://www.w3.org/XML/1998/namespace}}id": slug(name)})
        ET.SubElement(p, q("persName")).text = name.title()
        if group:
            ET.SubElement(p, q("affiliation")).text = f"Grupo Parlamentario {group}"
    setting = ET.SubElement(pd, q("settingDesc"))
    st = ET.SubElement(setting, q("setting"))
    ET.SubElement(st, q("name")).text = f"Asamblea de Madrid, {a.organo}"
    ET.SubElement(st, q("date"), {"when": a.fecha}).text = a.fecha

    text_el = ET.SubElement(root, q("text"))
    body = ET.SubElement(text_el, q("body"))
    session = ET.SubElement(body, q("div"), {"type": "session"})
    ET.SubElement(session, q("head")).text = f"{a.organo}, {a.fecha}"
    n_turns = 0
    for title, items in debates:
        if not items:
            continue
        div = ET.SubElement(session, q("div"), {"type": "debate"})
        ET.SubElement(div, q("head")).text = title
        for kind, data in items:
            if kind == "note":
                ET.SubElement(div, q("note"), {"type": "transcriber"}).text = data
            else:
                name, paras, pg = data
                n_turns += 1
                u = ET.SubElement(div, q("u"),
                                  {"who": "#" + slug(name),
                                   f"{{http://www.w3.org/XML/1998/namespace}}id": f"u{n_turns}"})
                if pg:
                    ET.SubElement(u, q("pb"), {"n": pg})
                for para in paras:
                    if para:
                        seg = ET.SubElement(u, q("seg"))
                        seg.text = re.sub(r"\s+", " ", para)
    ET.indent(root)
    ET.ElementTree(root).write(a.xml, encoding="utf-8", xml_declaration=True)
    print(f"turnos={n_turns} oradores={len(persons)} debates={sum(1 for _, i in debates if i)}")

if __name__ == "__main__":
    main()
