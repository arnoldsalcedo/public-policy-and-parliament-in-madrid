#!/usr/bin/env python3
"""Base de datos etiquetada consolidada: un registro por turno del corpus
Comisión de Sanidad XIII Legislatura (49/50 sesiones; Diario 672 fuera).
Cruza el TEI ParlaMint con las etiquetas ya codificadas en ejemplo-tei/*.csv
y las afirmaciones/veredictos del Diario 737. Salida: base-datos/turnos.tsv
y base-datos/turnos.csv (mismo contenido)."""
import csv, glob, os, re
import xml.etree.ElementTree as ET
from collections import defaultdict

NS = {'t': 'http://www.tei-c.org/ns/1.0'}
XMLID = '{http://www.w3.org/XML/1998/namespace}id'
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
TEI = os.path.join(ROOT, 'ejemplo-tei')
OUT = os.path.join(ROOT, 'base-datos')
os.makedirs(OUT, exist_ok=True)

def txt(e):
    return re.sub(r'\s+', ' ', ''.join(e.itertext())).strip() if e is not None else ''

# Registro de personas y organizaciones (raíz teiCorpus)
root = ET.parse(os.path.join(TEI, 'ParlaMint-ES-MAD.xml')).getroot()
orgs = {o.get(XMLID): txt(o.find('t:orgName', NS)) for o in root.findall('.//t:org', NS)}
persons = {}
for p in root.findall('.//t:person', NS):
    pn=p.find('t:persName', NS); name=' '.join(txt(c) for c in pn) if pn is not None and len(pn) else txt(pn)
    occ = txt(p.find('t:occupation', NS))
    affs = []
    for a in p.findall('t:affiliation', NS):
        ref = (a.get('ref') or '').lstrip('#')
        if ref and ref != 'asamblea-madrid':
            affs.append(orgs.get(ref, ref))
    persons[p.get(XMLID)] = (name, occ, '; '.join(dict.fromkeys(affs)))

# Etiquetas ya codificadas
def load(name):
    with open(os.path.join(TEI, name), encoding='utf-8') as f:
        return list(csv.DictReader(f))

tematicas = {(r['diario'], r['expediente']): r for r in load('tematicas-legislatura-iniciativas.csv')}
# frase -> etiquetas (valores 2026, origen/posicionamientos, prioridad nacional)
frase_tags = defaultdict(list)
for r in load('valores-2026-codificacion.csv'):
    frase_tags[(r['diario'], r['frase'].strip())].append(f"valor:{r['fundamento']}/{r['polo']}")
for r in load('origen-posicionamientos-legislatura-codificacion.csv'):
    frase_tags[(r['diario'], r['frase'].strip())].append(f"posicionamiento:{r['eje']}={r['posicion']}")
for r in load('prioridad-nacional-legislatura-codificacion.csv'):
    frase_tags[(r['diario'], r['frase'].strip())].append(f"prioridad_nacional:{r['tipo']}")
tags_por_diario = defaultdict(list)
for (diario, frase), tags in frase_tags.items():
    tags_por_diario[diario].append((frase, tags))

# Afirmaciones/veredictos Diario 737, por turno
afirmaciones = defaultdict(list)
anot = ET.parse(os.path.join(TEI, 'anotaciones-diario-737.xml')).getroot()
for a in anot.findall('.//t:annotation', NS):
    turno = a.get('target', '').split('#')[-1]
    ver = a.find('t:note[@type="veredicto"]', NS)
    afirmaciones[turno].append(f"{a.get(XMLID)}:{(ver.get('ana') or '').replace('#veredicto.','') if ver is not None else ''}")

files = sorted(f for f in glob.glob(os.path.join(TEI, 'comision-sanidad', '*', 'diario-*-comision-sanidad.xml'))
               if not f.endswith(('-en.xml', '.ana.xml')))
rows = []
for path in files:
    m = re.search(r'diario-(\d+)-(\d{4}-\d{2}-\d{2})-', os.path.basename(path))
    diario, fecha = m.group(1), m.group(2)
    doc = ET.parse(path).getroot()
    for div in doc.findall('.//t:div[@type="debateSection"]', NS):
        head = txt(div.find('t:head', NS))
        exp = re.search(r'\b(PCOC|PCOP|PNL|PL|C)-\d+/\d{4}\b', head)
        expediente = exp.group(0) if exp else ''
        tema = tematicas.get((diario, expediente), {})
        for u in div.findall('t:u', NS):
            who = (u.get('who') or '').lstrip('#')
            name, occ, grupo = persons.get(who, (who, '', ''))
            ana = (u.get('ana') or '').split()
            rol = next((a[1:] for a in ana if not a.startswith('#turno.')), '')
            tipo = next((a.replace('#turno.', '') for a in ana if a.startswith('#turno.')), '')
            texto = ' '.join(txt(s) for s in u.findall('t:seg', NS)) or txt(u)
            tags = []
            for frase, ft in tags_por_diario.get(diario, []):
                if frase and frase in texto:
                    tags.extend(ft)
            rows.append({
                'fecha': fecha, 'diario': diario, 'sesion': f'Comisión de Sanidad {fecha}',
                'seccion': div.get(XMLID), 'expediente': expediente,
                'iniciativa': head, 'tema_iniciativa': tema.get('tema', ''),
                'grupo_proponente': tema.get('grupo', ''),
                'turno_id': u.get(XMLID), 'orador_id': who, 'orador': name,
                'grupo_org': grupo, 'cargo': occ, 'rol': rol, 'tipo_turno': tipo,
                'responde_a': (u.get('corresp') or '').replace('#', ''),
                'palabras': len(texto.split()), 'texto': texto,
                'etiquetas_frase': '; '.join(sorted(set(tags))),
                'afirmaciones_veredictos_737': '; '.join(afirmaciones.get(u.get(XMLID), [])) if diario == '737' else '',
            })

rows.sort(key=lambda r: (r['fecha'], int(r['diario']), int(r['turno_id'][1:])))
fields = list(rows[0])
for name, delim in [('turnos.tsv', '\t'), ('turnos.csv', ',')]:
    with open(os.path.join(OUT, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter=delim)
        w.writeheader(); w.writerows(rows)
print(f"sesiones={len(files)} turnos={len(rows)} palabras={sum(r['palabras'] for r in rows)}")
print('con tema:', sum(1 for r in rows if r['tema_iniciativa']),
      '| con etiquetas de frase:', sum(1 for r in rows if r['etiquetas_frase']),
      '| turnos 737 con afirmaciones:', sum(1 for r in rows if r['afirmaciones_veredictos_737']))
