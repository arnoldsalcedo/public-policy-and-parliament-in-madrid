#!/usr/bin/env python3
"""Capa mínima TEI, parte 2, sobre el ejemplo Diario 737 (idempotente):

Raíz teiCorpus (ParlaMint-ES-MAD.xml):
- Cargo: occupation en cada persona con cargo conocido (presidencia de
  comisión y direcciones generales comparecientes; diputada/o en el
  resto del registro de la mediateca).
- Mandato: affiliation a la Asamblea con roleName diputada/o y
  note type=period «XIII Legislatura» para las personas del registro;
  los comparecientes llevan note type=period con el cargo en la fecha
  de la sesión. Sin fechas de inicio/fin inventadas: el mandato se
  declara por legislatura, que es lo que consta en la fuente.
- Sustituciones de la sesión (u2 y u8 del Diario 737): affiliation
  role=replacement con note type=period que nombra a la persona
  sustituida por su xml:id, la sesión y el turno que lo comunica.
  Sin sustituciones en Socialista y Más Madrid (u4, u6).

Componente de sesión (diario-737-...xml):
- Relaciones explícitas de respuesta: @corresp en cada turno
  sustantivo de pregunta oral apuntando al turno al que responde
  (respuesta -> formulación; réplica -> último turno compareciente;
  dúplica -> último turno de quien pregunta). Las continuaciones tras
  aviso de presidencia (u56, u66) apuntan a su réplica anterior y al
  turno compareciente. Presidencia sin @corresp: ordena, no responde.
- Acotaciones como eventos: (Pausa.) -> incident type=pause,
  (Rumores.) -> vocal type=murmuring, palabras no percibidas ->
  gap reason=inaudible, apertura/cierre -> incident
  type=entering/leaving, con desc literal sin paréntesis. El texto
  hablado queda en los seg; extent y tagsDecl se recuentan.
  Quedan 4 (Pausa.) dentro de head de sección, absorbidos con la
  presentación de presidencia: pendientes de segmentación, no se
  duplican como incident.

Uso: python3 aplicar_capa_minima.py
Validación: python3 validar_tei.py diario-737-2026-04-06-comision-sanidad.xml
             python3 validar_tei.py ParlaMint-ES-MAD.xml ParlaMint-teiCorpus.rng
"""
import re
from collections import Counter
from pathlib import Path
from lxml import etree

NS = "http://www.tei-c.org/ns/1.0"
XML = "http://www.w3.org/XML/1998/namespace"
HERE = Path(__file__).parent
ROOT_XML = HERE / "ParlaMint-ES-MAD.xml"
SESSION_XML = HERE / "diario-737-2026-04-06-comision-sanidad.xml"
MEDIATECA_PEOPLE = ("https://mediateca.asambleamadrid.es/people"
                    "?gbody_id=default&leg_id=current&page=1&sort=1")
DIARIO = "Diario 737, Comisión de Sanidad, 2026-04-06"

# Cargos de comparecientes y presidencia en la sesión (constan en el
# encabezado del Diario); el resto del registro es diputada/o.
CARGOS = {
    "presidenta": "Presidenta de la Comisión de Sanidad",
    "director-general-de-recursos-humanos-y-relaciones-laborales-rodriguez-roiloa":
        "Director General de Recursos Humanos y Relaciones Laborales",
    "director-geneal-de-recursos-humanos-y-relaciones-laborales-rodriguez-roiloa":
        "Director General de Recursos Humanos y Relaciones Laborales",
    "directora-general-asistencial-quintana-morgado":
        "Directora General Asistencial",
    "directora-general-de-salud-publica-andradas-aragones":
        "Directora General de Salud Pública",
    "director-general-de-gestion-economico-financiera-nieves-gonzalez":
        "Director General de Gestión Económico-Financiera",
    "directora-general-de-inspeccion-y-ordenacion-sanitaria-jimeno-alcalde":
        "Directora General de Inspección y Ordenación Sanitaria",
}
# Sustituciones comunicadas en la apertura: sustituta/o -> (sustituida/o,
# turno que lo comunica, detalle)
SUSTITUCIONES = {
    "gonzalez-moreno": ("cuartero-lorenzo", "u2",
                        "sustanciará la segunda pregunta (PCOC-1130/2025)"),
    "de-las-heras-tundidor": ("perez-bordeje", "u8", "sustituye en la comisión"),
    "pelegrina-lopez": ("brabezo-carballo", "u8", "sustituye en la comisión"),
}

def q(tag):
    return f"{{{NS}}}{tag}"

def el(parent, tag, text=None, **attrs):
    e = etree.SubElement(parent, q(tag), attrs)
    if text:
        e.text = text
    return e

def lang(e):
    e.set(f"{{{XML}}}lang", "es")
    return e

def recount_tags_decl(root):
    counts = Counter(etree.QName(e).localname for e in root.iter()
                     if isinstance(e.tag, str))
    ns_el = root.find(f".//{q('tagsDecl')}/{q('namespace')}")
    if ns_el is None:
        return
    for child in list(ns_el):
        ns_el.remove(child)
    counts["tagUsage"] = len(counts)
    for gi in sorted(counts):
        el(ns_el, "tagUsage", gi, gi=gi, occurs=str(counts[gi]))

def add_change(root, text):
    rev = root.find(f".//{q('revisionDesc')}")
    if rev is None or any(c.text == text for c in rev):
        return
    el(rev, "change", text, when="2026-12-28")

# --- Raíz: cargo, mandato, sustituciones ---

def apply_root(words=None):
    tree = etree.parse(str(ROOT_XML))
    root = tree.getroot()
    persons = root.findall(f".//{q('listPerson')}/{q('person')}")
    for person in persons:
        pid = person.get(f"{{{XML}}}id")
        affs = person.findall(q("affiliation"))
        cargo = CARGOS.get(pid)
        # Cargo como occupation (sin duplicar)
        occ_text = cargo or "Diputada/o de la Asamblea de Madrid"
        if not any(o.text == occ_text for o in person.findall(q("occupation"))):
            lang(el(person, "occupation", occ_text))
        if cargo and pid != "presidenta":
            # Compareciente: cargo fechado en la sesión, sin mandato.
            for aff in affs:
                if aff.get("ref") == "#gobierno-comunidad-madrid" and \
                        aff.find(q("note")) is None:
                    note = lang(el(aff, "note",
                                   f"Cargo en la sesión del {DIARIO}",
                                   type="period"))
            continue
        # Mandato: afiliación a la Asamblea, XIII Legislatura.
        if not any(a.get("ref") == "#asamblea-madrid" and
                   a.get("role") == "member" for a in affs):
            aff = el(person, "affiliation", ref="#asamblea-madrid",
                     role="member", source=MEDIATECA_PEOPLE)
            lang(el(aff, "roleName", "Diputada/o"))
            lang(el(aff, "note", "Mandato: XIII Legislatura", type="period"))
        # Sustitución en la sesión.
        if pid in SUSTITUCIONES and not any(
                a.get("role") == "replacement" for a in affs):
            sustituida, turno, detalle = SUSTITUCIONES[pid]
            aff = el(person, "affiliation", ref="#asamblea-madrid",
                     role="replacement", when="2026-04-06",
                     source=MEDIATECA_PEOPLE)
            lang(el(aff, "roleName", "Sustituta/o en la Comisión de Sanidad"))
            lang(el(aff, "note",
                    f"Sustituye a #{sustituida}: {detalle} "
                    f"({DIARIO}, comunicado en {turno})", type="period"))
    if words is not None:
        for measure in root.findall(f".//{q('extent')}/{q('measure')}"):
            if measure.get("unit") == "words":
                measure.set("quantity", str(words))
                measure.text = f"{words} palabras"
    add_change(root, "Cargo (occupation), mandato XIII Legislatura "
                     "(affiliation a la Asamblea con note type=period) y "
                     "sustituciones de la sesión (affiliation "
                     "role=replacement: González Moreno por Cuartero "
                     "Lorenzo, De las Heras Tundidor por Pérez Bordejé, "
                     "Pelegrina López por Brabezo Carballo; sin "
                     "sustituciones en Socialista y Más Madrid) "
                     "codificados como metadatos.")
    recount_tags_decl(root)
    tree.write(str(ROOT_XML), encoding="utf-8", xml_declaration=True,
               pretty_print=True)
    return len(persons)

# --- Sesión: relaciones de respuesta e incidentes ---

ACOTACIONES = [
    (re.compile(r"\(Pausa\.\)"), "incident", {"type": "pause"}, "Pausa."),
    (re.compile(r"\(Rumores\.\)"), "vocal", {"type": "murmuring"}, "Rumores."),
    (re.compile(r"\(Palabras que no se perciben al no estar encendido "
                r"el micrófono\.\)"),
     "gap", {"reason": "inaudible"},
     "Palabras que no se perciben al no estar encendido el micrófono."),
]

def split_seg(seg):
    """Parte el texto de un seg en acotaciones -> incident/vocal/gap."""
    changed = 0
    # Trabaja sobre nodos de texto sin hijos (los seg del ejemplo).
    while True:
        text = seg.text or ""
        match = None
        for pattern, tag, attrs, desc in ACOTACIONES:
            m = pattern.search(text)
            if m and (match is None or m.start() < match[0].start()):
                match = (m, tag, attrs, desc)
        if not match:
            break
        m, tag, attrs, desc = match
        before, after = text[:m.start()].rstrip(), text[m.end():].lstrip()
        seg.text = before if before else None
        event = etree.Element(q(tag), attrs)
        lang(el(event, "desc", desc))
        event.tail = (" " + after) if after else None
        seg.append(event)
        changed += 1
        # El resto queda en la cola del evento; si trae otra acotación,
        # se parte creando un seg nuevo tras el actual.
        if any(p.search(after) for p, *_ in ACOTACIONES):
            new_seg = etree.Element(q("seg"))
            new_seg.text = after
            event.tail = None
            seg.addnext(new_seg)
            seg = new_seg
        else:
            break
    return changed

def apply_session():
    tree = etree.parse(str(SESSION_XML))
    root = tree.getroot()
    # Apertura/cierre: note -> incident entering/leaving en el div.
    for note in root.findall(f".//{q('note')}"):
        text = (note.text or "").strip().strip("()").rstrip(".") + "."
        tipo = "entering" if "abre" in text else "leaving"
        event = etree.Element(q("incident"), {"type": tipo})
        lang(el(event, "desc", text))
        note.addprevious(event)
        note.getparent().remove(note)
    n_events = 0
    for seg in root.findall(f".//{q('seg')}"):
        if not len(seg):  # sin hijos: aún no partido
            n_events += split_seg(seg)
    # Relaciones explícitas de respuesta (@corresp).
    n_rel = 0
    for div in root.findall(f".//{q('div')}"):
        head = div.findtext(q("head")) or ""
        if not re.match(r"(?:PCOC|PCOP)-", head):
            continue
        last = {}  # bando -> xml:id del último turno sustantivo
        for u in div.findall(q("u")):
            ana = u.get("ana") or ""
            uid = u.get(f"{{{XML}}}id")
            if "#chair" in ana:
                continue
            bando = "#guest" if "#guest" in ana else "#regular"
            otro = "#regular" if bando == "#guest" else "#guest"
            if otro in last:
                targets = [last[otro]]
                # Continuación tras aviso: también a su turno anterior.
                if uid in ("u56", "u66") and bando in last:
                    targets = [last[bando], last[otro]]
                u.set("corresp", " ".join("#" + t for t in targets))
                n_rel += 1
            last[bando] = uid
    # Recuento: palabras habladas en seg (sin desc de incidentes).
    words = 0
    for seg in root.findall(f".//{q('seg')}"):
        texts = [seg.text or ""] + [c.tail or "" for c in seg]
        words += len(" ".join(texts).split())
    for measure in root.findall(f".//{q('extent')}/{q('measure')}"):
        if measure.get("unit") == "words":
            measure.set("quantity", str(words))
            measure.text = f"{words} palabras"
    add_change(root, "Relaciones explícitas de respuesta (@corresp al "
                     "turno respondido) y acotaciones como eventos "
                     "(incident type=pause/entering/leaving, vocal "
                     "type=murmuring, gap reason=inaudible); quedan 4 "
                     "(Pausa.) en head de sección pendientes de "
                     "segmentación.")
    recount_tags_decl(root)
    tree.write(str(SESSION_XML), encoding="utf-8", xml_declaration=True,
               pretty_print=True)
    return n_rel, n_events, words

if __name__ == "__main__":
    n_rel, n_events, words = apply_session()
    n_persons = apply_root(words)
    print(f"raíz: {n_persons} personas con cargo/mandato; "
          f"sesión: {n_rel} relaciones @corresp, {n_events} acotaciones "
          f"en seg convertidas, {words} palabras habladas")
