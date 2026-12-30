#!/usr/bin/env python3
"""Base de datos de turnos partida por órgano/año (repo ligero, consulta
abierta por agentes). Lee todo el TEI base de ejemplo-tei/<organo>/<año>/
(estructura por órgano y año desde 2026-12-30) y escribe:
  base-datos/indice.tsv            índice maestro de particiones
  base-datos/sesiones.tsv          una fila por sesión integrada
  base-datos/<organo>/turnos-<año>.tsv
Clave compuesta de turno: <diario>-<turno_id>. Los ficheros legacy
base-datos/turnos.tsv|csv (Sanidad consolidado) no se tocan."""
import csv, glob, os, re
import xml.etree.ElementTree as ET
from collections import defaultdict

NS = {'t': 'http://www.tei-c.org/ns/1.0'}
XMLID = '{http://www.w3.org/XML/1998/namespace}id'
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
TEI = os.path.join(ROOT, 'ejemplo-tei')
OUT = os.path.join(ROOT, 'base-datos')

def txt(e):
    return re.sub(r'\s+', ' ', ''.join(e.itertext())).strip() if e is not None else ''

root = ET.parse(os.path.join(TEI, 'ParlaMint-ES-MAD.xml')).getroot()
orgs = {o.get(XMLID): txt(o.find('t:orgName', NS)) for o in root.findall('.//t:org', NS)}
persons = {}
for p in root.findall('.//t:person', NS):
    pn = p.find('t:persName', NS)
    name = ' '.join(txt(c) for c in pn) if pn is not None and len(pn) else txt(pn)
    affs = [orgs.get((a.get('ref') or '').lstrip('#'), (a.get('ref') or '').lstrip('#'))
            for a in p.findall('t:affiliation', NS)
            if (a.get('ref') or '').lstrip('#') not in ('', 'asamblea-madrid')]
    persons[p.get(XMLID)] = (name, txt(p.find('t:occupation', NS)),
                             '; '.join(dict.fromkeys(affs)))

# Etiquetas propias ya codificadas (solo Sanidad por ahora)
def load(name):
    p = os.path.join(TEI, name)
    return list(csv.DictReader(open(p, encoding='utf-8'))) if os.path.exists(p) else []

tematicas = {(r['diario'], r['expediente']): r
             for r in load('tematicas-legislatura-iniciativas.csv')}
frase_tags = defaultdict(list)
for r in load('valores-2026-codificacion.csv'):
    frase_tags[(r['diario'], r['frase'].strip())].append(f"valor:{r['fundamento']}/{r['polo']}")
for r in load('origen-posicionamientos-legislatura-codificacion.csv'):
    frase_tags[(r['diario'], r['frase'].strip())].append(f"posicionamiento:{r['eje']}={r['posicion']}")
for r in load('prioridad-nacional-legislatura-codificacion.csv'):
    frase_tags[(r['diario'], r['frase'].strip())].append(f"prioridad_nacional:{r['tipo']}")
tags_por_diario = defaultdict(list)
for (d, f), t in frase_tags.items():
    tags_por_diario[d].append((f, t))

afirmaciones = defaultdict(list)
anot = ET.parse(os.path.join(TEI, 'anotaciones-diario-737.xml')).getroot()
for a in anot.findall('.//t:annotation', NS):
    ver = a.find('t:note[@type="veredicto"]', NS)
    afirmaciones[a.get('target', '').split('#')[-1]].append(
        f"{a.get(XMLID)}:{(ver.get('ana') or '').replace('#veredicto.', '') if ver is not None else ''}")

FIELDS = ['clave', 'organo', 'fecha', 'diario', 'sesion', 'seccion', 'expediente',
          'iniciativa', 'tema_iniciativa', 'grupo_proponente', 'turno_id',
          'orador_id', 'orador', 'grupo_org', 'cargo', 'rol', 'tipo_turno',
          'responde_a', 'palabras', 'texto', 'etiquetas_frase',
          'afirmaciones_veredictos_737']
particiones, sesiones = defaultdict(list), []
files = sorted(f for f in glob.glob(os.path.join(TEI, '*', '*', 'diario-*.xml'))
               if not f.endswith(('-en.xml', '.ana.xml')))
for path in files:
    m = re.search(r'diario-(\d+)-(\d{4})-(\d{2}-\d{2})-(.+)\.xml$', os.path.basename(path))
    diario, anio, organo = m.group(1), m.group(2), m.group(4)
    fecha = f"{anio}-{m.group(3)}"
    doc = ET.parse(path).getroot()
    n_turnos = n_palabras = 0
    for div in doc.findall('.//t:div[@type="debateSection"]', NS):
        head = txt(div.find('t:head', NS))
        exp = re.search(r'\b(PCOC|PCOP|PNL|PL|C)-\d+/\d{4}\b', head)
        expediente = exp.group(0) if exp else ''
        tema = tematicas.get((diario, expediente), {})
        for u in div.findall('t:u', NS):
            who = (u.get('who') or '').lstrip('#')
            name, occ, grupo = persons.get(who, (who, '', ''))
            ana = (u.get('ana') or '').split()
            texto = ' '.join(txt(s) for s in u.findall('t:seg', NS)) or txt(u)
            tags = [t for frase, ft in tags_por_diario.get(diario, [])
                    if frase and frase in texto for t in ft]
            row = {'clave': f"{diario}-{u.get(XMLID)}", 'organo': organo,
                   'fecha': fecha, 'diario': diario,
                   'sesion': f"{organo} {fecha}", 'seccion': div.get(XMLID),
                   'expediente': expediente, 'iniciativa': head,
                   'tema_iniciativa': tema.get('tema', ''),
                   'grupo_proponente': tema.get('grupo', ''),
                   'turno_id': u.get(XMLID), 'orador_id': who, 'orador': name,
                   'grupo_org': grupo, 'cargo': occ,
                   'rol': next((a[1:] for a in ana if not a.startswith('#turno.')), ''),
                   'tipo_turno': next((a.replace('#turno.', '') for a in ana
                                       if a.startswith('#turno.')), ''),
                   'responde_a': (u.get('corresp') or '').replace('#', ''),
                   'palabras': len(texto.split()), 'texto': texto,
                   'etiquetas_frase': '; '.join(sorted(set(tags))),
                   'afirmaciones_veredictos_737':
                       '; '.join(afirmaciones.get(u.get(XMLID), [])) if diario == '737' else ''}
            particiones[(organo, anio)].append(row)
            n_turnos += 1; n_palabras += row['palabras']
    sesiones.append({'organo': organo, 'fecha': fecha, 'diario': diario,
                     'turnos': n_turnos, 'palabras': n_palabras,
                     'tei': os.path.relpath(path, ROOT),
                     'tei_en': os.path.relpath(path, ROOT)[:-4] + '-en.xml',
                     'particion': f"base-datos/{organo}/turnos-{anio}.tsv"})

indice = []
for (organo, anio), rows in sorted(particiones.items()):
    rows.sort(key=lambda r: (r['fecha'], int(r['diario']),
                             int(re.sub(r'\D', '', r['turno_id']) or 0)))
    d = os.path.join(OUT, organo); os.makedirs(d, exist_ok=True)
    rel = f"base-datos/{organo}/turnos-{anio}.tsv"
    with open(os.path.join(ROOT, rel), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, delimiter='\t')
        w.writeheader(); w.writerows(rows)
    indice.append({'organo': organo, 'anio': anio, 'ruta': rel,
                   'sesiones': len({r['diario'] for r in rows}),
                   'turnos': len(rows),
                   'palabras': sum(r['palabras'] for r in rows)})
sesiones.sort(key=lambda r: (r['fecha'], int(r['diario'])))
for name, rows in [('indice.tsv', indice), ('sesiones.tsv', sesiones)]:
    with open(os.path.join(OUT, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter='\t')
        w.writeheader(); w.writerows(rows)
print(f"sesiones={len(sesiones)} particiones={len(indice)} "
      f"turnos={sum(i['turnos'] for i in indice)} "
      f"palabras={sum(i['palabras'] for i in indice)}")
for i in indice: print(i)
