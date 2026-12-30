#!/usr/bin/env python3
"""Identificación de personas del corpus Sanidad (XIII Legislatura).

Corrige de forma idempotente el registro listPerson/listOrg de la raíz
teiCorpus sin tocar el texto literal ni los @who de los componentes:

- resuelve encabezados genéricos/erratas (presidenta/presidente,
  vicepresidenta, «Carmona Ossorio», «Director Geneal…») a la persona
  verificada en el Diario o en actas oficiales, declarando la identidad
  canónica en una nota;
- completa nombre, sexo y cargo de comparecientes desde el encabezado de
  comparecencia del propio Diario;
- retira la afiliación/ocupación de diputada/o que la generación
  automática asignó a comparecientes externos y los afilia a su
  organización (listOrg ampliada);
- añade las sustituciones comunicadas al abrir las sesiones codificadas
  de 2026 que aún no constaban;
- audita: ningún @who sin registro, ninguna afiliación a organización
  inexistente, sexo/nombre/cargo presentes en todo registro.

Uso: python3 identificar_personas.py [--check]
Validación: python3 validar_tei.py ParlaMint-ES-MAD.xml ParlaMint-teiCorpus.rng
"""
import glob
import sys
from collections import Counter
from pathlib import Path

from lxml import etree

NS = "http://www.tei-c.org/ns/1.0"
XML = "http://www.w3.org/XML/1998/namespace"
HERE = Path(__file__).parent
ROOT = HERE / "ParlaMint-ES-MAD.xml"
Q = lambda t: f"{{{NS}}}{t}"
XID = f"{{{XML}}}id"

# Organizaciones de comparecientes (id, rol, nombre)
ORGS = [
    ("feder", "ngo",
     "Federación Española de Enfermedades Raras (FEDER)"),
    ("organizacion-medica-colegial", "ngo",
     "Organización Médica Colegial"),
    ("anpo", "ngo",
     "Asociación Nacional de Personas que Viven con Obesidad (ANPO)"),
    ("asociacion-caminando-con-laia", "ngo",
     "Asociación Caminando con Laia"),
    ("amasuve", "ngo", "Amasuve"),
    ("fundacion-menudos-corazones", "ngo",
     "Fundación Menudos Corazones"),
    ("colegio-medicos-madrid", "ngo",
     "Colegio de Médicos de Madrid"),
    ("eapn-madrid", "ngo",
     "Red Madrileña de Lucha contra la Pobreza y la Exclusión Social "
     "(EAPN Madrid)"),
    ("comision-evaluacion-garantias-ayuda-morir", "commission",
     "Comisión de Evaluación y Garantías de la Prestación de Ayuda para "
     "Morir de la Comunidad de Madrid"),
]

# id -> (nombre, [apellidos], sexo, ocupación, [(org, rol, denominación)],
#        nota de identidad/fuente)
# Fuente: encabezado de comparecencia del Diario citado en la nota, salvo
# vicepresidenta (acta oficial de asistentes 05-10-2026) y erratas, donde
# la propia sesión identifica a la persona.
PERSONAS = {
    "presidente": ("Susana", ["Pérez", "Quislant"], "F",
        "Presidenta de la Comisión de Sanidad",
        [("grupo-popular", "member", "Diputada"),
         ("asamblea-madrid", "member", "Diputada")],
        "Encabezado genérico con errata de género en los Diarios 784 y "
        "833: la sesión se dirige a la presidenta; misma persona que "
        "#presidenta."),
    "vicepresidenta": ("Nora", ["San", "Martín", "Fabro"], "F",
        "Vicepresidenta de la Comisión de Sanidad",
        [("grupo-mas-madrid", "member", "Diputada"),
         ("asamblea-madrid", "member", "Diputada")],
        "Turnos de presidencia en el Diario 842 (05-10-2026); acta "
        "oficial de asistentes de esa sesión: Vicepresidenta, Nora San "
        "Martín Fabro. Misma persona que #san-martin-fabro."),
    "carmona-ossorio": ("Marta", ["Carmona", "Osorio"], "F",
        "Diputada de la Asamblea de Madrid",
        [("grupo-mas-madrid", "member", "Diputada"),
         ("asamblea-madrid", "member", "Diputada")],
        "Errata del encabezado en el Diario 814; misma persona que "
        "#carmona-osorio."),
    "directora-general-salud-publica-andradas-aragones": (
        "Elena", ["Andradas", "Aragonés"], "F",
        "Directora General de Salud Pública",
        [("gobierno-comunidad-madrid", "member",
          "Directora General de Salud Pública")],
        "Variante de encabezado en el Diario 814; misma persona que "
        "#directora-general-de-salud-publica-andradas-aragones."),
    "suplente-por-vacante-del-titular-de-la-direccion-general-de-"
    "gestion-economico-financiera-nieves-gonzalez": (
        "José", ["Nieves", "González"], "M",
        "Director General de Gestión Económico-Financiera (suplente por "
        "vacante del titular)",
        [("gobierno-comunidad-madrid", "member",
          "Director General de Gestión Económico-Financiera, suplente")],
        "Encabezado del Diario 889; misma persona que "
        "#director-general-de-gestion-economico-financiera-"
        "nieves-gonzalez."),
    "secretaria-general-de-la-federacion-espanola-de-enfermedades-raras-"
    "rodriguez-garcia": ("Mónica", ["Rodríguez", "García"], "F",
        "Secretaria General de la Federación Española de Enfermedades "
        "Raras (FEDER)",
        [("feder", "member", "Secretaria General")],
        "Encabezado de comparecencia C-128/2026, Diario 691."),
    "representante-nacional-de-medicos-jovenes-y-promocion-de-empleo-de-"
    "la-organizacion-medica-colegial-sanchez-martinez": (
        "Domingo", ["Sánchez", "Martínez"], "M",
        "Representante nacional de médicos jóvenes y promoción de empleo "
        "de la Organización Médica Colegial",
        [("organizacion-medica-colegial", "member",
          "Representante nacional de médicos jóvenes")],
        "Encabezado de comparecencia C-1153/2024, Diario 704."),
    "presidente-de-la-asociacion-nacional-de-personas-que-viven-con-"
    "obesidad-luis-moya": ("Federico", ["Luis", "Moya"], "M",
        "Presidente de la Asociación Nacional de Personas que Viven con "
        "Obesidad (ANPO)",
        [("anpo", "member", "Presidente")],
        "Encabezado de comparecencia C-1559/2025, Diario 704."),
    "presidenta-de-la-asociacion-caminando-con-laia-pena-acedo": (
        "Julia María", ["Peña", "Acedo"], "F",
        "Presidenta de la Asociación Caminando con Laia",
        [("asociacion-caminando-con-laia", "member", "Presidenta")],
        "Encabezado de comparecencia C-50/2026, Diario 725."),
    "presidenta-de-la-asociacion-amasuve-navaridas-zomeno": (
        "Leire", ["Navaridas"], "F",
        "Presidenta de Amasuve",
        [("amasuve", "member", "Presidenta")],
        "Encabezado de comparecencia C-1262/2025, Diario 725 (el Diario "
        "escribe también «Navarides»; la compareciente se presenta como "
        "Leire Navaridas)."),
    "directora-de-la-fundacion-menudos-corazones-saez-mancebo": (
        "Amaya", ["Sáez", "Mancebo"], "F",
        "Directora de la Fundación Menudos Corazones",
        [("fundacion-menudos-corazones", "member", "Directora")],
        "Encabezado de comparecencia C-480/2026, Diario 765."),
    "presidente-de-la-comision-deontologica-del-colegio-de-medicos-de-"
    "madrid-del-rio-villegas": ("Rafael", ["del Río", "Villegas"], "M",
        "Presidente de la Comisión Deontológica del Colegio de Médicos "
        "de Madrid",
        [("colegio-medicos-madrid", "member",
          "Presidente de la Comisión Deontológica")],
        "Encabezado de comparecencia C-606/2026, Diario 784."),
    "representante-de-la-red-madrilena-de-lucha-contra-la-pobreza-y-la-"
    "exclusion-social-garcia-blanco": ("Daniel", ["García", "Blanco"],
        "M", "Representante de la Red Madrileña de Lucha contra la "
        "Pobreza y la Exclusión Social (EAPN Madrid)",
        [("eapn-madrid", "member", "Representante")],
        "Encabezado de comparecencia C-670/2026, Diario 814."),
    "representante-de-la-red-madrilena-de-lucha-contra-la-pobreza-y-la-"
    "exclusion-social-kirchhoffer": ("Damien", ["Kirchhoffer"], "M",
        "Representante de la Red Madrileña de Lucha contra la Pobreza y "
        "la Exclusión Social (EAPN Madrid)",
        [("eapn-madrid", "member", "Representante")],
        "Encabezado de comparecencia C-670/2026, Diario 814."),
    "presidenta-de-la-comision-de-evaluacion-y-garantias-de-la-"
    "prestacion-de-ayuda-a-morir-de-la-comunidad-de-madrid-navio-"
    "acosta": ("Mercedes", ["Navío", "Acosta"], "F",
        "Presidenta de la Comisión de Evaluación y Garantías de la "
        "Prestación de Ayuda para Morir de la Comunidad de Madrid",
        [("comision-evaluacion-garantias-ayuda-morir", "member",
          "Presidenta")],
        "Encabezado de comparecencia C-697/2026, Diario 814; misma "
        "persona que la variante «…ayuda-para-morir…»."),
    "presidenta-de-la-comision-de-evaluacion-y-garantias-de-la-"
    "prestacion-de-ayuda-para-morir-de-la-comunidad-de-madrid-navio-"
    "acosta": ("Mercedes", ["Navío", "Acosta"], "F",
        "Presidenta de la Comisión de Evaluación y Garantías de la "
        "Prestación de Ayuda para Morir de la Comunidad de Madrid",
        [("comision-evaluacion-garantias-ayuda-morir", "member",
          "Presidenta")],
        "Encabezado de comparecencia C-697/2026, Diario 814."),
    "abogado-del-estado-y-juez-del-tribunal-europeo-de-derechos-"
    "humanos-por-espana-2003-2008-borrego-borrego": (
        "Javier", ["Borrego", "Borrego"], "M",
        "Abogado del Estado y juez del Tribunal Europeo de Derechos "
        "Humanos por España (2003-2008)",
        [("asamblea-madrid", "observer", "Compareciente invitado")],
        "Encabezado de comparecencia C-882/2026, Diario 842. Sin "
        "afiliación vigente declarada en la sesión: consta como "
        "compareciente invitado, no como diputado ni Gobierno."),
}

# Sustituciones comunicadas al abrir sesión (sustituto, sustituido, fecha,
# diario): las del Diario 737 ya constaban.
SUSTITUCIONES = [
    ("rubio-caballero", "bonmati-garcia", "2026-03-16", "725"),
    ("fernandez-revuelta", "zamora-sanchez", "2026-06-01", "795"),
    ("padilla-estrada", "arce-garcia", "2026-09-21", "833"),
    ("sanchez-perez", "arce-garcia", "2026-10-19", "861"),
]


def el(parent, tag, text=None, **attrs):
    e = etree.SubElement(parent, Q(tag), attrs)
    e.set(f"{{{XML}}}lang", "es")
    if text:
        e.text = text
    return e


def aplicar(root):
    cambios = []
    partic = root.find(f".//{Q('particDesc')}")
    list_org = partic.find(Q("listOrg"))
    org_ids = {o.get(XID) for o in list_org.findall(Q("org"))}
    for oid, role, name in ORGS:
        if oid not in org_ids:
            org = etree.SubElement(list_org, Q("org"), role=role)
            org.set(XID, oid)
            el(org, "orgName", name, full="yes")
            cambios.append(f"org +{oid}")
    list_person = partic.find(Q("listPerson"))
    persons = {p.get(XID): p for p in list_person.findall(Q("person"))}

    for pid, (fore, surnames, sex, occ, affs, nota) in PERSONAS.items():
        p = persons.get(pid)
        if p is None:
            continue
        # Reconstruir el registro conservando su posición y xml:id
        idx = list(list_person).index(p)
        nuevo = etree.Element(Q("person"))
        nuevo.set(XID, pid)
        pn = el(nuevo, "persName")
        el(pn, "forename", fore)
        for s in surnames:
            el(pn, "surname", s)
        sx = etree.SubElement(nuevo, Q("sex"), value=sex)
        el(nuevo, "occupation", occ)
        for i, (org, role, role_name) in enumerate(affs):
            aff = etree.SubElement(nuevo, Q("affiliation"),
                                   ref=f"#{org}", role=role)
            el(aff, "roleName", role_name)
            if i == 0:
                texto = nota
                if any(o == "asamblea-madrid" and r == "member"
                       for o, r, _ in affs):
                    texto = "Mandato: XIII Legislatura. " + nota
                n = el(aff, "note", texto)
                n.set("type", "period")
        def firma(e):
            return ([" ".join("".join(x.itertext()).split())
                     for x in e.findall(Q("persName"))],
                    e.find(Q("sex")).get("value"),
                    [" ".join("".join(x.itertext()).split())
                     for x in e.findall(Q("occupation"))],
                    [(a.get("ref"), a.get("role"),
                      " ".join("".join(a.itertext()).split()))
                     for a in e.findall(Q("affiliation"))])
        if firma(nuevo) != firma(p):
            list_person.remove(p)
            list_person.insert(idx, nuevo)
            persons[pid] = nuevo
            cambios.append(f"persona {pid}")

    # Comparecientes restantes (direcciones generales): retirar la
    # ocupación/afiliación de diputada/o asignada por defecto.
    for pid, p in persons.items():
        occs = p.findall(Q("occupation"))
        textos = [" ".join("".join(o.itertext()).split()) for o in occs]
        if "Compareciente" in textos:
            for o, t in zip(occs, textos):
                if t.startswith("Diputada/o"):
                    p.remove(o)
                    cambios.append(f"{pid}: -ocupación diputada/o")
            for aff in p.findall(Q("affiliation")):
                if aff.get("ref") == "#asamblea-madrid":
                    p.remove(aff)
                    cambios.append(f"{pid}: -afiliación Asamblea")

    for sub, sust, fecha, diario in SUSTITUCIONES:
        p = persons.get(sub)
        if p is None:
            continue
        ya = any(a.get("role") == "replacement" and
                 a.get("when") == fecha
                 for a in p.findall(Q("affiliation")))
        if not ya:
            aff = etree.SubElement(p, Q("affiliation"),
                                   ref="#asamblea-madrid",
                                   role="replacement", when=fecha)
            el(aff, "roleName", "Sustituta/o en la Comisión de Sanidad")
            n = el(aff, "note",
                   f"Sustituye a #{sust} (Diario {diario}, Comisión de "
                   f"Sanidad, {fecha}, comunicado al abrir la sesión)")
            n.set("type", "period")
            cambios.append(f"sustitución {sub} por {sust} {fecha}")
    return cambios


def auditar(root):
    partic = root.find(f".//{Q('particDesc')}")
    org_ids = {o.get(XID) for o in partic.findall(f"{Q('listOrg')}/{Q('org')}")}
    persons = partic.findall(f"{Q('listPerson')}/{Q('person')}")
    ids = {p.get(XID) for p in persons}
    problemas = []
    for p in persons:
        pid = p.get(XID)
        if p.find(Q("persName")) is None:
            problemas.append(f"{pid}: sin persName")
        sex = p.find(Q("sex"))
        if sex is None or sex.get("value") not in ("F", "M", "U"):
            problemas.append(f"{pid}: sexo ausente o no válido")
        if p.find(Q("occupation")) is None:
            problemas.append(f"{pid}: sin occupation/cargo")
        for aff in p.findall(Q("affiliation")):
            if (aff.get("ref") or "").lstrip("#") not in org_ids:
                problemas.append(f"{pid}: afiliación a org inexistente "
                                 f"{aff.get('ref')}")
    who = Counter()
    sesiones = 0
    for f in sorted(glob.glob(str(HERE / "*" / "*" / "diario-*.xml"))):
        if ".ana." in f or f.endswith("-en.xml"):
            continue
        sesiones += 1
        for u in etree.parse(f).findall(f".//{Q('u')}"):
            who[(u.get("who") or "").lstrip("#")] += 1
    sin_registro = {k: v for k, v in who.items() if k not in ids}
    if sin_registro:
        problemas.append(f"@who sin registro: {sin_registro}")
    sexo = Counter(p.find(Q("sex")).get("value") for p in persons)
    grupos = Counter(a.get("ref") for p in persons
                     for a in p.findall(Q("affiliation"))
                     if a.get("role") == "member")
    sust = sum(1 for p in persons for a in p.findall(Q("affiliation"))
               if a.get("role") == "replacement")
    print(f"registros listPerson: {len(persons)} | organizaciones: "
          f"{len(org_ids)} | sexo: {dict(sexo)}")
    print(f"afiliaciones member: {dict(grupos)} | sustituciones: {sust}")
    print(f"sesiones codificadas auditadas: {sesiones} | turnos: "
          f"{sum(who.values())} | @who distintos: {len(who)} | "
          f"sin registro: {len(sin_registro)}")
    return problemas


if __name__ == "__main__":
    tree = etree.parse(str(ROOT))
    root = tree.getroot()
    if "--check" not in sys.argv:
        cambios = aplicar(root)
        # tagsDecl: recuento real tras los cambios
        counts = Counter(etree.QName(e).localname for e in root.iter()
                         if isinstance(e.tag, str))
        for tu in root.findall(f".//{Q('tagUsage')}"):
            tu.set("occurs", str(counts.get(tu.get("gi"), 0)))
        tree.write(str(ROOT), encoding="utf-8", xml_declaration=True,
                   pretty_print=True)
        print(f"cambios aplicados: {len(cambios)}")
        for c in cambios:
            print(" -", c)
    problemas = auditar(etree.parse(str(ROOT)).getroot())
    if problemas:
        print("PROBLEMAS:")
        for p in problemas:
            print(" -", p)
        sys.exit(1)
    print("auditoría de personas: OK")
