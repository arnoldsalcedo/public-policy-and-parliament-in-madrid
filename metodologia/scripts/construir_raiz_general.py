#!/usr/bin/env python3
"""Raíz teiCorpus generalizada (cualquier órgano, XIII Legislatura).

Parte de una raíz base ya curada (p. ej. ejemplo-tei/ParlaMint-ES-MAD.xml,
Comisión de Sanidad) y la actualiza con TODAS las sesiones TEI de un
directorio, sin tocar el registro curado ni el texto de los componentes:

- XInclude de cada sesión (TEI con turnos <u>; se excluyen *.ana.xml y
  *-en.xml) en orden cronológico (fecha, n.º de Diario, nombre).
- listPerson: conserva intactas las personas de la base y añade solo los
  @who nuevos. Nombre/sexo/grupo/cargo solo si constan en una fuente:
  (1) cabecera de sección del propio TEI («a iniciativa de la Sra. D.ª
  Nombre Apellidos, diputada del Grupo Parlamentario X», «Comparecencia
  del Sr. D. Nombre Apellidos, Cargo…»), asignada solo si los apellidos
  coinciden con el @who; (2) el *-meta.tsv hermano de la sesión
  (speaker_name/sex/group; ojo: se genera DESDE la raíz con
  convertir_tei_derivados.py, así que para oradores nuevos vendrá vacío
  hasta regenerarlo tras actualizar la raíz); (3) el propio slug del
  @who, que en comparecientes codifica cargo+apellidos.
  Sin evidencia: sexo «U», persName «Sin nombre en el Diario» + apellidos
  del slug (convención ya usada en la raíz de Sanidad) y marca en la
  auditoría. Nunca se infiere sexo por el nombre de pila ni grupo por el
  órgano.
- listOrg: conserva las de la base; añade grupos parlamentarios u
  organizaciones de compareciente que consten en meta/cabecera/slug y no
  existan. Los órganos (comisiones/pleno) NO se añaden como org por
  defecto (en la raíz actual viven en settingDesc del componente);
  --incluir-organos los añade con role=committee/parliament.
- extent recalculado: intervenciones = n.º de <u>; palabras habladas =
  texto de los <seg> sin el <desc> de incident/vocal/gap (la raíz de
  Sanidad contaba 1.028.666 incluyendo esos desc; las sesiones suman
  1.028.441 habladas). --palabras seg reproduce el criterio antiguo.
- tagsDecl recuentado, settingDesc con el rango de fechas del corpus,
  revisionDesc con un <change> determinista (no se duplica si el texto
  ya existe: idempotente).
- Auditoría (stdout + JSON con --informe): @who sin registro tras la
  ampliación (debe ser 0), personas nuevas con datos incompletos,
  conflictos de evidencia, afiliaciones a org inexistente, y AVISO de
  identificadores genéricos de Mesa (presidenta, vicepresidente,
  secretaria, letrada…) usados en más de un órgano o en un órgano
  distinto del que consta en su occupation de la base: esos @who
  colisionan entre órganos (la #presidenta de Sanidad no es la de otra
  comisión) y hay que resolverlos en el conversor, no aquí.
- Validación contra ParlaMint-teiCorpus.rng con lxml antes de escribir;
  si no valida, no escribe (salvo --sin-validar).

El .registry hermano de cada sesión es el registro CWB/noSketch Engine
(STRUCTURE/ATTRIBUTE), no contiene personas; se comprueba y se declara
en la auditoría. Si algún día trae líneas TSV con cabecera speaker_id,
se leen igual que el -meta.tsv.

Uso:
  construir_raiz_general.py --sesiones DIR --raiz-base ParlaMint-ES-MAD.xml \
      --salida DIR/ParlaMint-ES-MAD.xml [--esquema ParlaMint-teiCorpus.rng] \
      [--informe auditoria.json] [--check]
--check audita sin escribir. Los href de XInclude se calculan relativos
al directorio de --salida (si la raíz va junto a las sesiones, quedan
como nombre de fichero, igual que en la raíz actual).
"""
import argparse
import csv
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from lxml import etree

NS = "http://www.tei-c.org/ns/1.0"
XI = "http://www.w3.org/2001/XInclude"
XML = "http://www.w3.org/XML/1998/namespace"
Q = lambda t: f"{{{NS}}}{t}"
XID = f"{{{XML}}}id"

# Identificadores genéricos de Mesa: la misma cadena en otro órgano es
# otra persona. Colisión segura si se expanden órganos sin renombrar.
GENERICOS = {
    "presidenta", "presidente", "vicepresidenta", "vicepresidente",
    "vicepresidenta-primera", "vicepresidente-primero",
    "vicepresidenta-segunda", "vicepresidente-segundo",
    "vicepresidenta-tercera", "vicepresidente-tercero",
    "secretaria", "secretario", "secretaria-primera", "secretario-primero",
    "secretaria-segunda", "secretario-segundo", "secretaria-tercera",
    "secretario-tercero", "letrada", "letrado", "vocal",
}
GRUPOS_CONOCIDOS = {  # nombre en meta/cabecera -> xml:id ya usado en la base
    "Grupo Parlamentario Popular": "grupo-popular",
    "Grupo Parlamentario Más Madrid": "grupo-mas-madrid",
    "Grupo Parlamentario Socialista": "grupo-socialista",
    "Grupo Parlamentario Vox en Madrid": "grupo-vox-madrid",
}
# Cargo de compareciente externo: presidenta-de-la-asociacion-…-apellidos
CARGO_EXTERNO = re.compile(
    r"^(presidenta|presidente|directora|director|representante|secretaria|"
    r"secretario|gerente|coordinadora|coordinador|portavoz|tesorera|"
    r"tesorero|vicepresidenta|vicepresidente)-de-(la|el|los|las)-(.+)$")
ORG_NGO = ("asociacion", "federacion", "fundacion", "plataforma",
           "confederacion", "sociedad", "colegio", "red-", "liga",
           "coordinadora", "union", "sindicato")
# Evidencia en cabecera de sección (head del div)
RE_INICIATIVA = re.compile(
    r"a iniciativa de (?:la|el) (Sra\.|Sr\.)\s*D\.ª?\.?\s+"
    r"([A-ZÁÉÍÓÚÜÑ][^,]{2,60}?),\s+diputad([oa]) del "
    r"(Grupo Parlamentario [^,]+),")
RE_COMPARECENCIA = re.compile(
    r"Comparecencia de (?:la|el) (Sra\.|Sr\.)\s*D\.ª?\.?\s+"
    r"([A-ZÁÉÍÓÚÜÑ][^,]{2,60}?),\s+([^,]{3,90}?), a petición")
RE_FECHA_NOMBRE = re.compile(r"(\d{4}-\d{2}-\d{2})")
RE_DIARIO_NOMBRE = re.compile(r"diario-(\d+)-")


def slug(texto):
    s = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()


def humanizar(slug_txt):
    """Slug -> texto legible sin inventar acentos: 'directora-general' ->
    'Directora general'. Se declara como derivado del encabezado."""
    t = slug_txt.replace("-", " ").strip()
    return t[:1].upper() + t[1:] if t else t


def texto(el):
    return " ".join("".join(el.itertext()).split()) if el is not None else ""


CON_LANG = {"title", "meeting", "resp", "orgName", "p", "desc", "catDesc",
            "name", "language", "persName", "roleName", "note", "occupation",
            "measure", "publisher", "listOrg", "listPerson", "taxonomy"}

def el(parent, tag, text=None, **attrs):
    e = etree.SubElement(parent, Q(tag), attrs)
    if tag in CON_LANG:  # tagUsage/change/forename/surname no lo admiten
        e.set(f"{{{XML}}}lang", "es")
    if text:
        e.text = text
    return e


def descubrir_sesiones(directorio, raiz_base):
    """Sesiones TEI con turnos; excluye derivados .ana/-en y la propia raíz."""
    sesiones = []
    for path in sorted(Path(directorio).rglob("*.xml")):
        if ".ana." in path.name or path.name.endswith("-en.xml"):
            continue
        if raiz_base and path.resolve() == Path(raiz_base).resolve():
            continue
        try:
            root = etree.parse(str(path)).getroot()
        except etree.XMLSyntaxError:
            continue
        if etree.QName(root).localname != "TEI":
            continue
        turnos = root.findall(f".//{Q('u')}")
        if not turnos:
            continue
        sesiones.append((path, root, turnos))
    return sesiones


def fecha_y_organo(path, root):
    m = RE_FECHA_NOMBRE.search(path.name)
    fecha = m.group(1) if m else None
    if not fecha:
        d = root.find(f".//{Q('setting')}/{Q('date')}")
        fecha = d.get("when") if d is not None else "9999-12-31"
    nombres = [texto(n) for n in root.findall(f".//{Q('setting')}/{Q('name')}")]
    organo = nombres[1] if len(nombres) > 1 else (nombres[0] if nombres else "")
    diario = RE_DIARIO_NOMBRE.search(path.name)
    return fecha, organo, int(diario.group(1)) if diario else 0


def leer_meta(path):
    """speaker_id -> {name, sex, group} desde -meta.tsv (o .registry TSV)."""
    datos = {}
    for sufijo in ("-meta.tsv", ".registry"):
        f = Path(str(path)[:-4] + sufijo) if sufijo == "-meta.tsv" \
            else path.with_suffix(".registry")
        if not f.exists():
            continue
        lineas = f.read_text(encoding="utf-8", errors="replace").splitlines()
        if not lineas or "speaker_id" not in lineas[0]:
            continue  # .registry CWB: sin personas, se declara en auditoría
        for r in csv.DictReader(lineas, delimiter="\t"):
            sid = (r.get("speaker_id") or "").strip()
            if sid:
                datos[sid] = {
                    "name": (r.get("speaker_name") or "").strip(),
                    "sex": (r.get("speaker_sex") or "").strip(),
                    "group": (r.get("speaker_group") or "").strip(),
                }
    return datos


def evidencia_cabeceras(root):
    """Nombre/sexo/grupo/cargo desde los head de sección, por apellidos."""
    ev = []  # (slug_apellidos, dict)
    for div in root.findall(f".//{Q('div')}"):
        head = texto(div.find(Q("head")))
        for m in RE_INICIATIVA.finditer(head):
            nombre = m.group(2).strip()
            ev.append((nombre, {
                "name": nombre,
                "sex": "F" if m.group(1) == "Sra." else "M",
                "group": m.group(4).strip(),
                "cargo": "Diputada de la Asamblea de Madrid"
                         if m.group(3) == "a"
                         else "Diputado de la Asamblea de Madrid",
                "fuente": "cabecera de sección (iniciativa)",
            }))
        for m in RE_COMPARECENCIA.finditer(head):
            nombre = m.group(2).strip()
            ev.append((nombre, {
                "name": nombre,
                "sex": "F" if m.group(1) == "Sra." else "M",
                "group": "",
                "cargo": m.group(3).strip(),
                "fuente": "cabecera de sección (comparecencia)",
            }))
    return ev


def apellidos_slug(nombre):
    """Posibles slugs de apellidos de un nombre completo (1-3 últimos
    tokens, con partículas) para casar con el @who."""
    toks = slug(nombre).split("-")
    return {"-".join(toks[-k:]) for k in (1, 2, 3) if len(toks) >= k}


def partir_nombre(nombre):
    """(forename, [surname...]) heurístico: dos últimos tokens apellidos
    (partícula de/la/del/los/las pegada al apellido siguiente). Se marca
    para revisión en la auditoría; no es un dato verificado."""
    toks = nombre.split()
    if len(toks) == 1:
        return None, toks
    if len(toks) == 2:
        return toks[0], [toks[1]]
    if toks[-3].lower() in ("de", "del", "la", "las", "los") and len(toks) > 3:
        return " ".join(toks[:-3]), [" ".join(toks[-3:-1]), toks[-1]]
    return " ".join(toks[:-2]), toks[-2:]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sesiones", required=True, help="directorio de sesiones TEI")
    ap.add_argument("--raiz-base", required=True, help="teiCorpus curado de partida")
    ap.add_argument("--salida", required=True, help="raíz actualizada a escribir")
    ap.add_argument("--esquema", help="ParlaMint-teiCorpus.rng (por defecto: "
                    "junto a las sesiones, la base o este script)")
    ap.add_argument("--informe", help="ruta JSON de auditoría")
    ap.add_argument("--incluir-organos", action="store_true",
                    help="añadir comisiones/pleno como org en listOrg")
    ap.add_argument("--palabras", choices=("habladas", "seg"), default="habladas")
    ap.add_argument("--fecha-revision", default=date.today().isoformat())
    ap.add_argument("--check", action="store_true", help="auditar sin escribir")
    ap.add_argument("--sin-validar", action="store_true")
    a = ap.parse_args()

    base_path, salida = Path(a.raiz_base), Path(a.salida)
    tree = etree.parse(str(base_path))
    root = tree.getroot()
    partic = root.find(f".//{Q('particDesc')}")
    list_org, list_person = partic.find(Q("listOrg")), partic.find(Q("listPerson"))
    orgs = {o.get(XID): o for o in list_org.findall(Q("org"))}
    persons = {p.get(XID): p for p in list_person.findall(Q("person"))}
    n_personas_base, n_orgs_base = len(persons), len(orgs)
    xincludes_base = [i.get("href") for i in root.findall(f"{{{XI}}}include")]

    sesiones = descubrir_sesiones(a.sesiones, base_path)
    if not sesiones:
        print(f"sin sesiones TEI con turnos en {a.sesiones}", file=sys.stderr)
        return 2
    datos_sesion = []
    for path, sroot, turnos in sesiones:
        fecha, organo, diario = fecha_y_organo(path, sroot)
        datos_sesion.append(dict(path=path, root=sroot, turnos=turnos,
                                 fecha=fecha, organo=organo, diario=diario))
    datos_sesion.sort(key=lambda s: (s["fecha"], s["diario"], s["path"].name))

    # Evidencia por @who en todo el corpus
    who_turnos, who_organos, who_roles = Counter(), defaultdict(set), defaultdict(set)
    who_primera = {}
    evidencia = defaultdict(list)   # who -> [dicts con fuente]
    palabras = 0
    for s in datos_sesion:
        meta = leer_meta(s["path"])
        cabeceras = evidencia_cabeceras(s["root"])
        for u in s["turnos"]:
            who = (u.get("who") or "").lstrip("#")
            if not who:
                continue
            who_turnos[who] += 1
            who_primera.setdefault(who, s["fecha"])
            who_organos[who].add(s["organo"])
            who_roles[who].update(t.lstrip("#") for t in (u.get("ana") or "").split())
            for seg in u.findall(Q("seg")):
                if a.palabras == "seg":
                    palabras += len("".join(seg.itertext()).split())
                else:
                    palabras += len(" ".join(
                        [seg.text or ""] + [c.tail or "" for c in seg]).split())
        for who in {((u.get("who") or "").lstrip("#")) for u in s["turnos"]}:
            if who in meta and any(meta[who].values()):
                evidencia[who].append({**meta[who], "cargo": "",
                                       "fuente": f"{s['path'].stem}-meta.tsv"})
            for nombre, ev in cabeceras:
                # Solo si los apellidos casan con el @who (slug de
                # apellidos o slug cargo+apellidos que termina en ellos)
                if any(who == ap_ or who.endswith("-" + ap_)
                       for ap_ in apellidos_slug(nombre)):
                    evidencia[who].append(ev)

    avisos, nuevas, orgs_nuevas = [], [], []

    def asegurar_org(oid, role, nombre):
        if oid not in orgs:
            org = etree.SubElement(list_org, Q("org"), role=role)
            org.set(XID, oid)
            el(org, "orgName", nombre, full="yes")
            orgs[oid] = org
            orgs_nuevas.append({"id": oid, "role": role, "nombre": nombre})
        return oid

    if a.incluir_organos:
        for organo in sorted({s["organo"] for s in datos_sesion if s["organo"]}):
            role = "parliament" if organo.lower().startswith("pleno") else "committee"
            asegurar_org(slug(organo), role, organo)

    # Personas nuevas: solo @who sin registro en la base
    for who in sorted(set(who_turnos) - set(persons)):
        evs = evidencia.get(who, [])
        def campo(k):
            vals = {e[k] for e in evs if e.get(k)}
            if len(vals) > 1:
                avisos.append(f"@{who}: evidencia contradictoria en {k}: "
                              f"{sorted(vals)} (se deja sin asignar/U)")
                return ""
            return vals.pop() if vals else ""
        nombre, sexo, grupo, cargo = (campo("name"), campo("sex"),
                                      campo("group"), campo("cargo"))
        if nombre.startswith("Sin nombre"):
            nombre = ""
        if sexo not in ("F", "M"):
            sexo = "U"
        faltan = []
        # Cargo/organización derivados del slug cargo+apellidos
        org_externa = None
        m = CARGO_EXTERNO.match(who)
        if m and not cargo:
            resto = m.group(3)
            # apellidos: sufijo del nombre si consta; si no, 2 tokens
            if nombre:
                ap_slug = slug(" ".join(nombre.split()[-2:]))
                org_slug = resto[: -len(ap_slug) - 1] if resto.endswith(ap_slug) else resto
            else:
                org_slug = "-".join(resto.split("-")[:-2])
            if org_slug:
                cargo = humanizar(f"{m.group(1)}-de-{m.group(2)}-{org_slug}")
                role = "ngo" if org_slug.startswith(ORG_NGO) else \
                    "commission" if org_slug.startswith("comision") else "institution"
                org_externa = (org_slug, role, humanizar(org_slug))
                faltan.append("cargo/organización derivados del slug "
                              "(sin acentos ni siglas: revisar)")
        if not cargo and who.startswith(("director-general-", "directora-general-",
                                         "consejero-", "consejera-",
                                         "viceconsejero-", "viceconsejera-")):
            resto = who
            if nombre:
                ap_slug = slug(" ".join(nombre.split()[-2:]))
                if resto.endswith("-" + ap_slug):
                    resto = resto[: -len(ap_slug) - 1]
            else:
                resto = "-".join(resto.split("-")[:-2])
            cargo = humanizar(resto)
            org_externa = ("gobierno-comunidad-madrid", "government",
                           "Gobierno de la Comunidad de Madrid")
            faltan.append("cargo derivado del slug (sin acentos: revisar)")
        if not cargo:
            if grupo:
                cargo = ("Diputada de la Asamblea de Madrid" if sexo == "F" else
                         "Diputado de la Asamblea de Madrid" if sexo == "M" else
                         "Diputada/o de la Asamblea de Madrid")
            elif who in GENERICOS:
                cargo = (f"{humanizar(who)} de sesión "
                         f"({', '.join(sorted(who_organos[who]))}; "
                         "identidad por verificar)")
            elif "guest" in who_roles[who]:
                cargo = "Compareciente"
            else:
                cargo = "Interviniente en sesión"
            faltan.append("cargo genérico por rol (sin cargo verificado)")

        person = etree.SubElement(list_person, Q("person"))
        person.set(XID, who)
        pn = el(person, "persName")
        if nombre:
            fore, surnames = partir_nombre(nombre)
            if fore:
                el(pn, "forename", fore)
            for s_ in surnames:
                el(pn, "surname", s_)
            faltan.append("partición nombre/apellidos heurística: revisar")
        else:
            el(pn, "forename", "Sin nombre en el Diario")
            for tok in who.split("-")[-2:]:
                el(pn, "surname", tok.capitalize())
            faltan.append("sin nombre en TEI/meta: apellidos del slug")
        etree.SubElement(person, Q("sex"), value=sexo)
        if sexo == "U":
            faltan.append("sexo U (no consta)")
        el(person, "occupation", cargo)
        fuentes = sorted({e["fuente"] for e in evs}) or ["slug del @who"]
        nota = (f"Registro añadido por construir_raiz_general.py desde "
                f"{'; '.join(fuentes)}; primera sesión "
                f"{who_primera.get(who, '')}. "
                "Pendiente de verificación: " + "; ".join(faltan) + ".")
        if grupo:
            oid = GRUPOS_CONOCIDOS.get(grupo, slug(grupo))
            asegurar_org(oid, "parliamentaryGroup", grupo)
            aff = etree.SubElement(person, Q("affiliation"),
                                   ref=f"#{oid}", role="member")
            el(aff, "roleName", "Diputada" if sexo == "F" else
               "Diputado" if sexo == "M" else "Diputada/o")
            n = el(aff, "note", "Mandato: XIII Legislatura. " + nota)
            n.set("type", "period")
            if "asamblea-madrid" in orgs:
                aff2 = etree.SubElement(person, Q("affiliation"),
                                        ref="#asamblea-madrid", role="member")
                el(aff2, "roleName", "Diputada/o")
                n2 = el(aff2, "note", "Mandato: XIII Legislatura")
                n2.set("type", "period")
        elif org_externa:
            oid, role, onombre = org_externa
            asegurar_org(oid, role, onombre)
            aff = etree.SubElement(person, Q("affiliation"),
                                   ref=f"#{oid}", role="member")
            el(aff, "roleName", cargo)
            n = el(aff, "note", nota)
            n.set("type", "period")
        else:
            faltan.append("sin grupo/organización (no consta)")
        persons[who] = person
        nuevas.append({"id": who, "turnos": who_turnos[who],
                       "organos": sorted(who_organos[who]),
                       "nombre": nombre or None, "sexo": sexo,
                       "grupo": grupo or None, "cargo": cargo,
                       "fuentes": fuentes, "pendiente": faltan})

    # Avisos de genéricos de Mesa (colisión entre órganos)
    for who in sorted(set(who_turnos) & GENERICOS):
        organos = sorted(who_organos[who])
        occ = texto(persons[who].find(Q("occupation"))) if who in persons else ""
        if len(organos) > 1:
            avisos.append(f"GENÉRICO @{who} usado en {len(organos)} órganos "
                          f"{organos}: casi seguro personas distintas con "
                          "el mismo @who; renombrar en el conversor "
                          "(p. ej. por órgano) antes de dar por bueno el "
                          f"registro. Occupation en raíz: «{occ}»")
        elif organos and occ and "por verificar" not in occ and \
                any(slug(o) != slug(organos[0]) for o in
                    re.findall(r"Comisión de [^,;]+|Pleno", occ)):
            avisos.append(f"GENÉRICO @{who} en «{organos[0]}» pero su "
                          f"occupation dice «{occ}»: posible colisión con "
                          "otra Mesa; verificar identidad.")

    # XInclude cronológicos (sustituye los de la base)
    for inc in root.findall(f"{{{XI}}}include"):
        root.remove(inc)
    hrefs = []
    for s in datos_sesion:
        href = os.path.relpath(s["path"], salida.parent if not a.check
                               else base_path.parent)
        hrefs.append(href)
        etree.SubElement(root, f"{{{XI}}}include", href=href)

    # extent + settingDesc (rango) + revisionDesc determinista
    n_turnos = sum(who_turnos.values())
    for measure in root.findall(f".//{Q('extent')}/{Q('measure')}"):
        if measure.get("unit") == "speeches":
            measure.set("quantity", str(n_turnos))
            measure.text = f"{n_turnos} intervenciones"
        elif measure.get("unit") == "words":
            measure.set("quantity", str(palabras))
            measure.text = f"{palabras} palabras"
    fechas = [s["fecha"] for s in datos_sesion]
    setting_date = root.find(f".//{Q('setting')}/{Q('date')}")
    if setting_date is not None and fechas:
        setting_date.attrib.clear()
        if min(fechas) == max(fechas):
            setting_date.set("when", min(fechas))
            setting_date.text = min(fechas)
        else:
            setting_date.set("from", min(fechas))
            setting_date.set("to", max(fechas))
            setting_date.text = f"{min(fechas)}–{max(fechas)}"
    organos = sorted({s["organo"] for s in datos_sesion if s["organo"]})
    cambio = (f"Raíz generalizada con construir_raiz_general.py: "
              f"{len(datos_sesion)} sesiones ({', '.join(organos)}), "
              f"{n_turnos} turnos, {palabras} palabras habladas, "
              f"{len(persons)} registros de persona, {len(orgs)} "
              "organizaciones; XInclude en orden cronológico.")
    rev = root.find(f".//{Q('revisionDesc')}")
    if rev is not None and not any((c.text or "") == cambio for c in rev):
        el(rev, "change", cambio, when=a.fecha_revision)

    # tagsDecl recuentado (fixpoint: tagUsage se cuenta a sí mismo)
    counts = Counter(etree.QName(e).localname for e in root.iter()
                     if isinstance(e.tag, str) and
                     etree.QName(e).localname != "tagUsage")
    counts["tagUsage"] = len(counts) + 1
    ns_el = root.find(f".//{Q('tagsDecl')}/{Q('namespace')}")
    if ns_el is not None:
        for child in list(ns_el):
            ns_el.remove(child)
        for gi in sorted(counts):
            el(ns_el, "tagUsage", gi, gi=gi, occurs=str(counts[gi]))

    # Auditoría final
    sin_registro = {k: v for k, v in who_turnos.items() if k not in persons}
    aff_sin_org = [f"{p.get(XID)} -> {aff.get('ref')}"
                   for p in persons.values() for aff in p.findall(Q("affiliation"))
                   if (aff.get("ref") or "").lstrip("#") not in orgs]
    informe = {
        "sesiones": len(datos_sesion), "organos": organos,
        "rango_fechas": [min(fechas), max(fechas)] if fechas else [],
        "turnos": n_turnos, "palabras": palabras,
        "criterio_palabras": a.palabras,
        "personas_base": n_personas_base, "personas_total": len(persons),
        "personas_nuevas": nuevas,
        "organizaciones_base": n_orgs_base, "organizaciones_total": len(orgs),
        "organizaciones_nuevas": orgs_nuevas,
        "xincludes_base": len(xincludes_base), "xincludes": hrefs,
        "who_distintos": len(who_turnos),
        "who_sin_registro": sin_registro,
        "afiliaciones_sin_org": aff_sin_org,
        "personas_sin_turnos": sorted(set(persons) - set(who_turnos)),
        "avisos": avisos,
        "nota_registry": "los .registry son CWB/noSketch Engine, sin "
                         "personas; nombre/sexo/grupo vienen de cabeceras "
                         "TEI y de -meta.tsv (derivado de la raíz)",
        "nota_prosa": "projectDesc/sourceDesc/title de la base no se "
                      "reescriben: revisar si el alcance ya no es solo "
                      "Comisión de Sanidad",
    }

    # Validación RNG antes de escribir
    valido = None
    if not a.sin_validar:
        candidatos = [a.esquema] if a.esquema else [
            str(Path(a.sesiones) / "ParlaMint-teiCorpus.rng"),
            str(base_path.parent / "ParlaMint-teiCorpus.rng"),
            str(Path(__file__).parent / "ParlaMint-teiCorpus.rng")]
        esquema = next((c for c in candidatos if c and Path(c).exists()), None)
        if esquema:
            schema = etree.RelaxNG(etree.parse(esquema))
            valido = schema.validate(tree)
            informe["validacion_rng"] = {"esquema": esquema, "valido": valido,
                "errores": [f"línea {e.line}: {e.message}"
                            for e in schema.error_log][:20]}
        else:
            informe["validacion_rng"] = {"valido": None,
                "errores": ["esquema no encontrado; usa --esquema"]}

    print(f"sesiones={len(datos_sesion)} órganos={organos} "
          f"turnos={n_turnos} palabras={palabras} ({a.palabras})")
    print(f"personas: {n_personas_base} base + {len(nuevas)} nuevas = "
          f"{len(persons)} | organizaciones: {n_orgs_base} + "
          f"{len(orgs_nuevas)} = {len(orgs)}")
    print(f"@who distintos={len(who_turnos)} sin registro={len(sin_registro)} "
          f"| afiliaciones sin org={len(aff_sin_org)} "
          f"| personas sin turnos={len(informe['personas_sin_turnos'])}")
    for av in avisos:
        print("AVISO:", av)
    if valido is not None:
        print(f"validación RNG: {'VÁLIDO' if valido else 'NO VÁLIDO'}")
    if a.informe:
        Path(a.informe).write_text(json.dumps(informe, ensure_ascii=False,
                                              indent=2), encoding="utf-8")
        print(f"informe: {a.informe}")
    if sin_registro or aff_sin_org or valido is False:
        print("NO se escribe: auditoría/validación con errores", file=sys.stderr)
        return 1
    if a.check:
        print("--check: no se escribe nada")
        return 0
    salida.parent.mkdir(parents=True, exist_ok=True)
    tree.write(str(salida), encoding="utf-8", xml_declaration=True,
               pretty_print=True)
    print(f"escrito: {salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
