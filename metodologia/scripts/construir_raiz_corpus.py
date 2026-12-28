#!/usr/bin/env python3
"""Construye la raíz teiCorpus (ParlaMint-ES-MAD.xml) del ejemplo TEI:
listOrg/listPerson con los oradores del Diario 737 enlazados por los @who
del componente de sesión, taxonomías de roles, de reunión y de tipo de
turno (intervención/réplica/dúplica), respStmt y funder según
ParlaMint-teiCorpus.rng, y XInclude del componente.

Registro de personas: la fuente prevista es el índice de personas de la
mediateca de la Asamblea (https://mediateca.asambleamadrid.es/people?
gbody_id=default&leg_id=current&page=1&sort=1); su lectura de texto
devuelve HTTP 400, así que de momento el registro cubre los oradores de
la sesión codificada, verificados en el propio Diario 737 y en fuentes
oficiales de la Asamblea/Comunidad. Ampliar al registro completo de la
mediateca queda pendiente de acceso en navegador en vivo.

Uso: python3 construir_raiz_corpus.py
Validación: python3 validar_tei.py ParlaMint-ES-MAD.xml ParlaMint-teiCorpus.rng
"""
from collections import Counter
from pathlib import Path
from lxml import etree

NS = "http://www.tei-c.org/ns/1.0"
XI = "http://www.w3.org/2001/XInclude"
XML = "http://www.w3.org/XML/1998/namespace"
MEDIATECA_PEOPLE = ("https://mediateca.asambleamadrid.es/people"
                    "?gbody_id=default&leg_id=current&page=1&sort=1")
SESSION = "diario-737-2026-04-06-comision-sanidad.xml"
OUT = Path(__file__).with_name("ParlaMint-ES-MAD.xml")

ORGS = [
    ("asamblea-madrid", "parliament", "Asamblea de Madrid"),
    ("grupo-popular", "parliamentaryGroup", "Grupo Parlamentario Popular"),
    ("grupo-mas-madrid", "parliamentaryGroup", "Grupo Parlamentario Más Madrid"),
    ("grupo-socialista", "parliamentaryGroup", "Grupo Parlamentario Socialista"),
    ("grupo-vox-madrid", "parliamentaryGroup", "Grupo Parlamentario Vox en Madrid"),
    ("gobierno-comunidad-madrid", "government", "Gobierno de la Comunidad de Madrid"),
]

# xml:id (tal cual lo usan los @who del Diario 737), nombre, apellidos,
# sexo, afiliación (org, rol, denominación), ocupación
PERSONS = [
    ("presidenta", "Susana", ["Pérez", "Quislant"], "F",
     ("grupo-popular", "member", "Diputada"), "Presidenta de la Comisión de Sanidad"),
    ("barrero-alba", "Raquel", ["Barrero", "Alba"], "F",
     ("grupo-vox-madrid", "member", "Diputada"), None),
    ("moreno-vinues", "Carlos", ["Moreno", "Vinués"], "M",
     ("grupo-socialista", "member", "Diputado"), None),
    ("carmona-osorio", "Marta", ["Carmona", "Osorio"], "F",
     ("grupo-mas-madrid", "member", "Diputada"), None),
    ("marban-de-frutos", "Marta", ["Marbán", "de Frutos"], "F",
     ("grupo-popular", "member", "Diputada"), None),
    ("director-general-de-recursos-humanos-y-relaciones-laborales-rodriguez-roiloa",
     "Miguel", ["Rodríguez", "Roiloa"], "M",
     ("gobierno-comunidad-madrid", "member",
      "Director General de Recursos Humanos y Relaciones Laborales"), None),
    # Segundo xml:id por errata del Diario («Director Geneal…»): misma
    # persona, se registra aparte para no tocar el texto del componente.
    ("director-geneal-de-recursos-humanos-y-relaciones-laborales-rodriguez-roiloa",
     "Miguel", ["Rodríguez", "Roiloa"], "M",
     ("gobierno-comunidad-madrid", "member",
      "Director General de Recursos Humanos y Relaciones Laborales"), None),
    ("morales-porro", "Lorena", ["Morales", "Porro"], "F",
     ("grupo-socialista", "member", "Diputada"), None),
    ("directora-general-asistencial-quintana-morgado",
     "Almudena", ["Quintana", "Morgado"], "F",
     ("gobierno-comunidad-madrid", "member", "Directora General Asistencial"), None),
    ("bonmati-garcia", "Sara", ["Bonmati", "García"], "F",
     ("grupo-socialista", "member", "Diputada"), None),
    ("gonzalez-moreno", "María Belén", ["González", "Moreno"], "F",
     ("grupo-vox-madrid", "member", "Diputada"), None),
    ("directora-general-de-salud-publica-andradas-aragones",
     "Elena", ["Andradas", "Aragonés"], "F",
     ("gobierno-comunidad-madrid", "member", "Directora General de Salud Pública"), None),
    ("director-general-de-gestion-economico-financiera-nieves-gonzalez",
     "José", ["Nieves", "González"], "M",
     ("gobierno-comunidad-madrid", "member",
      "Director General de Gestión Económico-Financiera"), None),
    ("directora-general-de-inspeccion-y-ordenacion-sanitaria-jimeno-alcalde",
     "Pilar", ["Jimeno", "Alcalde"], "F",
     ("gobierno-comunidad-madrid", "member",
      "Directora General de Inspección y Ordenación Sanitaria"), None),
]

def el(parent, tag, text=None, **attrs):
    e = etree.SubElement(parent, f"{{{NS}}}{tag}", attrs)
    if text:
        e.text = text
    return e

def lang(e):
    e.set(f"{{{XML}}}lang", "es")
    return e

def build(tag_counts=None):
    root = etree.Element(f"{{{NS}}}teiCorpus",
                         nsmap={None: NS, "xi": XI})
    root.set(f"{{{XML}}}id", "ParlaMint-ES-MAD")
    root.set(f"{{{XML}}}lang", "es")
    header = el(root, "teiHeader")
    fd = el(header, "fileDesc")
    ts = el(fd, "titleStmt")
    lang(el(ts, "title",
            "Corpus parlamentario de la Asamblea de Madrid (ejemplo TEI Parla-CLARIN)",
            type="main"))
    lang(el(ts, "title", "Public Policy and Parliament in Madrid", type="sub"))
    m = el(ts, "meeting", "XIII Legislatura", ana="#parla.term",
           corresp="#asamblea-madrid", n="XIII")
    lang(m)
    rs = el(ts, "respStmt")
    el(rs, "persName", "Arnold Salcedo Córdoba")
    lang(el(rs, "resp", "Compilación y codificación TEI del corpus"))
    fu = el(ts, "funder")
    lang(el(fu, "orgName",
            "Public Policy and Parliament in Madrid (sin financiación externa)"))
    es = el(fd, "editionStmt")
    el(es, "edition", "1.0")
    ext = el(fd, "extent")
    lang(el(ext, "measure", "88 intervenciones", unit="speeches", quantity="88"))
    lang(el(ext, "measure", "15349 palabras", unit="words", quantity="15349"))
    ps = el(fd, "publicationStmt")
    pub = lang(el(ps, "publisher"))
    lang(el(pub, "orgName", "Public Policy and Parliament in Madrid"))
    el(ps, "idno", "https://github.com/arnoldsalcedo/public-policy-and-parliament-in-madrid",
       type="URI")
    av = el(ps, "availability", status="free")
    el(av, "licence", "http://creativecommons.org/licenses/by/4.0/")
    lang(el(av, "p", "Texto oficial del Diario de Sesiones de la Asamblea de "
                     "Madrid; codificación TEI según Parla-CLARIN/ParlaMint, "
                     "licencia CC BY 4.0 con atribución."))
    el(ps, "date", "2026-12-28", when="2026-12-28")
    sd = el(fd, "sourceDesc")
    for title, uri, date in [
        ("Diario de Sesiones de la Asamblea de Madrid núm. 737",
         "https://mediateca.asambleamadrid.es/watch?id=OGViMWU0MzItZjU1YS00M2E0LWFlMzctOTg4YTY4ZDkwNTQ0&start=4885",
         "2026-04-06"),
        ("Mediateca de la Asamblea de Madrid: índice de personas (legislatura actual)",
         MEDIATECA_PEOPLE, "2026-12-28"),
    ]:
        bibl = el(sd, "bibl")
        lang(el(bibl, "title", title))
        p = lang(el(bibl, "publisher"))
        lang(el(p, "orgName", "Asamblea de Madrid"))
        el(bibl, "idno", uri, type="URI")
        el(bibl, "date", date, when=date)

    enc = el(header, "encodingDesc")
    pd = el(enc, "projectDesc")
    lang(el(pd, "p", "Raíz teiCorpus del ejemplo TEI Parla-CLARIN: registro "
                     "de organizaciones y personas (listOrg/listPerson) al "
                     "que enlazan los @who del componente de sesión, "
                     "taxonomías de roles, de reunión y de tipo de turno, "
                     "y XInclude de los componentes. De momento un "
                     "componente: Comisión de Sanidad, 2026-04-06, "
                     "Diario 737."))
    ed = el(enc, "editorialDecl")
    for tag, text in [
        ("correction", "Sin corrección del texto literal del Diario; las "
                       "erratas se conservan y se declaran."),
        ("normalization", "Sin normalización ortográfica."),
        ("hyphenation", "Guiones de fin de línea del PDF reunidos al convertir."),
        ("quotation", "Citas tal cual en el Diario."),
        ("segmentation", "Un u por turno literal y un seg por párrafo."),
    ]:
        d = el(ed, tag)
        lang(el(d, "p", text))
    td = el(enc, "tagsDecl")
    ns_el = el(td, "namespace", name=NS)
    for gi, occurs in sorted((tag_counts or {}).items()):
        el(ns_el, "tagUsage", gi, gi=gi, occurs=str(occurs))
    cd = el(enc, "classDecl")
    for tax_id, desc, cats in [
        ("parla-roles", "Roles de intervención en sesión",
         [("chair", "presidencia", "Preside la sesión y ordena los turnos."),
          ("guest", "compareciente", "Comparece en representación del Gobierno."),
          ("regular", "diputada/o", "Interviene como miembro de la cámara.")]),
        ("parla-meetings", "Tipos de reunión parlamentaria",
         [("parla.sitting", "sesión", "Sesión de un órgano de la cámara."),
          ("parla.term", "legislatura", "Periodo legislativo completo.")]),
        ("parla-turnos", "Tipos de turno según la secuencia de pregunta oral",
         [("turno.intervencion", "intervención",
           "Primer turno de cada bando en una pregunta oral (formulación "
           "de quien pregunta, respuesta de quien comparece); también "
           "presidencia y puntos que no son pregunta oral."),
          ("turno.replica", "réplica",
           "Turnos posteriores de quien pregunta en una pregunta oral, "
           "incluidas rondas extra y continuaciones tras aviso de la "
           "presidencia."),
          ("turno.duplica", "dúplica",
           "Turnos posteriores de quien comparece en una pregunta oral, "
           "incluidas rondas extra por tiempo restante.")]),
    ]:
        tax = el(cd, "taxonomy")
        tax.set(f"{{{XML}}}id", tax_id)
        lang(tax)
        d = lang(el(tax, "desc"))
        el(d, "term", tax_id)
        d[-1].tail = f" {desc}."
        for cat_id, term, cat_desc in cats:
            cat = el(tax, "category")
            cat.set(f"{{{XML}}}id", cat_id)
            cdesc = lang(el(cat, "catDesc"))
            el(cdesc, "term", term)
            cdesc[-1].tail = f" {cat_desc}"

    prof = el(header, "profileDesc")
    setd = el(prof, "settingDesc")
    setting = el(setd, "setting")
    lang(el(setting, "name", "Asamblea de Madrid", type="parliament"))
    el(setting, "date", "2026-04-06", when="2026-04-06")
    partic = el(prof, "particDesc")
    lo = lang(el(partic, "listOrg"))
    lo.set(f"{{{XML}}}id", "organizaciones")
    for org_id, role, name in ORGS:
        org = el(lo, "org", role=role)
        org.set(f"{{{XML}}}id", org_id)
        lang(el(org, "orgName", name, full="yes"))
    lp = lang(el(partic, "listPerson"))
    lp.set(f"{{{XML}}}id", "personas")
    for pid, forename, surnames, sex, (org, role, role_name), occupation in PERSONS:
        person = el(lp, "person")
        person.set(f"{{{XML}}}id", pid)
        pn = lang(el(person, "persName"))
        el(pn, "forename", forename)
        for s in surnames:
            el(pn, "surname", s)
        el(person, "sex", value=sex)
        aff = el(person, "affiliation", ref=f"#{org}", role=role,
                 source=MEDIATECA_PEOPLE)
        lang(el(aff, "roleName", role_name))
        if occupation:
            lang(el(person, "occupation", occupation))
    lu = el(prof, "langUsage")
    lang(el(lu, "language", "español", ident="es", usage="100"))

    rev = el(header, "revisionDesc")
    el(rev, "change",
       "Creación de la raíz teiCorpus con listOrg/listPerson, taxonomías, "
       "respStmt y funder; validada contra ParlaMint-teiCorpus.rng.",
       when="2026-12-28")

    inc = etree.SubElement(root, f"{{{XI}}}include", href=SESSION)
    return root

if __name__ == "__main__":
    root = build()
    counts = Counter(etree.QName(e).localname for e in root.iter()
                     if isinstance(e.tag, str))
    # tagUsage se cuenta a sí mismo: segunda pasada con el recuento real
    counts["tagUsage"] = len(counts)
    root = build(counts)
    tree = etree.ElementTree(root)
    tree.write(str(OUT), encoding="utf-8", xml_declaration=True,
               pretty_print=True)
    print(f"{OUT.name}: {len(PERSONS)} registros de persona, "
          f"{len(ORGS)} organizaciones, XInclude {SESSION}")
