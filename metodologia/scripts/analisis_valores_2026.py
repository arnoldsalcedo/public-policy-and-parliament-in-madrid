#!/usr/bin/env python3
"""Valores defendidos por grupo, Comisión de Sanidad 2026.
Corpus TEI ParlaMint, 13 sesiones (Diario 672 fuera, declarado).
Seis fundamentos morales, dos polos cada uno. Unidad: frase; una frase
puede codificar en varios fundamentos/polos. Diccionario de reglas
léxicas en español (abajo, explícito). Presidencia excluida; entidades
externas excluidas; comparecientes del Gobierno atribuidos a
PP/Gobierno, distinguidos de diputadas/os del PP en el CSV y en tablas.
"""
import sys, csv, re, glob, collections, unicodedata
import xml.etree.ElementTree as ET
sys.path.insert(0, '/home/hatch/workspace/custom-skills/analisis_intervencion_parlamentaria/plantillas/visuales')
from docx import Document
from generar_plantillas import sistema, cabecera, metadatos, caja_mensajes, tabla, p, vinetas

BASE = '/home/hatch/workspace/repos/public-policy-and-parliament-in-madrid/ejemplo-tei'
NS = {'t': 'http://www.tei-c.org/ns/1.0'}
T = '{http://www.tei-c.org/ns/1.0}'
XID = '{http://www.w3.org/XML/1998/namespace}id'

# Diccionario: fundamento -> polo -> patrones (sobre texto sin acentos, minúsculas)
LEX = {
 'Cuidado/daño': {
  'cuidado': [r'\bcuid\w*', r'\bproteg\w*', r'\bproteccion\b', r'\bacompanamiento\b', r'\bacompanar a\b',
              r'\bhumaniz\w*', r'\bbienestar\b', r'\bvulnerab\w*', r'\bsalvar vidas\b',
              r'\bseguridad del paciente\b', r'\bno dejar a nadie\b', r'\batender a\b'],
  'daño': [r'\bdano\w*', r'\bperjudic\w*', r'\bperjuicio\w*', r'\bsufr\w*',
           r'\babandon\w*', r'\bdesatencion\b', r'\bdesproteg\w*', r'\bnegligencia\b',
           r'\bmaltrat\w*', r'\bdolor\b', r'\bmuertes evitables\b', r'\bdejar morir\b']},
 'Equidad/engaño': {
  'equidad': [r'\bequidad\b', r'\bequitativ\w*', r'\bigualdad\b', r'\bjusticia\b',
              r'\bjusto\b', r'\bjusta\b', r'\buniversal\w*', r'\bno discrimin\w*',
              r'\bdiscrimin\w*', r'\bbrecha\b', r'\bgradiente de clase\b',
              r'\bpara todos\b', r'\bindependientemente de\b'],
  'engaño': [r'\bengan\w*', r'\bmentir\w*', r'\bmentira\w*', r'\bfalso\b', r'\bfalsa\b',
             r'\bfraude\b', r'\btrampa\b', r'\bocult\w*', r'\bmaquill\w*',
             r'\bmanipul\w*', r'\bopacidad\b', r'\bopaco\b', r'\breclasific\w*',
             r'\bno es verdad\b', r'\bfalta a la verdad\b']},
 'Libertad/opresión': {
  'libertad': [r'\blibertad\b', r'\blibre eleccion\b', r'\belegir\b', r'\bautonomia\b',
               r'\bderecho a decidir\b', r'\bdecidir libremente\b', r'\bvoluntari[oa]s?\b', r'\bvoluntariamente\b',
               r'\bobjecion de conciencia\b', r'\bsin imposiciones\b'],
  'opresión': [r'\bimposicion\b', r'\bimponer\b', r'\boblig(ar|a|an|ado|ada|ados|adas|ando)\b', r'\bprohib\w*',
               r'\bcoercion\b', r'\bbarrera\w*', r'\bimpedir\b', r'\bimpide\b',
               r'\bsometer\b', r'\brecorte de derechos\b', r'\bquitar derechos\b',
               r'\bno se les permite\b', r'\bse les niega\b']},
 'Lealtad/traición': {
  'lealtad': [r'\blealtad\b', r'\bleal\b', r'\bcompromiso con\b', r'\bdefender a\b',
              r'\bdefensa de\b', r'\bestar al lado de\b',
              r'\bnuestros (pacientes|profesionales|vecinos|madrilenos)\b'],
  'traición': [r'\btraicion\w*', r'\btraicionar\b', r'\bdesleal\w*',
               r'\bdejar tirad\w*', r'\bincumplir su promesa\b', r'\bprometio y no\b',
               r'\bdar la espalda\b', r'\bde espaldas a\b']},
 'Autoridad/subversión': {
  'autoridad': [r'\bautoridad\b', r'\bcumplir la ley\b', r'\bcumplimiento de la ley\b',
                r'\bmarco legal\b', r'\blegalidad\b', r'\bnormativa vigente\b',
                r'\bordenamiento\b', r'\brespeto a la ley\b'],
  'subversión': [r'\bincumpl\w* la ley\b', r'\bincumplimiento de la ley\b', r'\bilegal\w*',
                 r'\bdesobedec\w*', r'\bsaltarse\b', r'\bvulnerar la ley\b',
                 r'\bcontra la ley\b', r'\binconstitucional\b', r'\bprevaric\w*']},
 'Santidad/degradación': {
  'santidad': [r'\bdignidad\b', r'\bdigno\b', r'\bdigna\b', r'\bdefensa de la vida\b',
               r'\bderecho a la vida\b', r'\bproteger la vida\b', r'\bsagrado\b',
               r'\bconciencia\b', r'\bvalores\b', r'\bno nacido\b', r'\bconcebido\b'],
  'degradación': [r'\bdegrad\w*', r'\bindign\w*', r'\bhumill\w*', r'\bcosific\w*',
                  r'\bmercantiliz\w*', r'\bnegocio con\b', r'\bhacer negocio\b',
                  r'\bdeshumaniz\w*', r'\btratar como mercancia\b', r'\bmercancia\b']},
}
COMPILED = {f: {polo: [re.compile(pat) for pat in pats] for polo, pats in polos.items()}
            for f, polos in LEX.items()}

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower())
                   if unicodedata.category(c) != 'Mn')

# Registro de personas
root = ET.parse(f'{BASE}/ParlaMint-ES-MAD.xml').getroot()
persons = {}
for per in root.iter(T + 'person'):
    pn = per.find('.//t:persName', NS)
    name = ' '.join(''.join(pn.itertext()).split()) if pn is not None else per.get(XID)
    affs = [a.get('ref') for a in per.findall('t:affiliation', NS)]
    persons[per.get(XID)] = (name, affs)

GROUP = {'#grupo-popular': 'Popular (diputadas/os)', '#grupo-mas-madrid': 'Más Madrid',
         '#grupo-socialista': 'Socialista', '#grupo-vox-madrid': 'Vox',
         '#gobierno-comunidad-madrid': 'PP/Gobierno (comparecientes)'}
CHAIR = {'presidenta', 'presidente', 'vicepresidenta'}

rows = []
words = collections.Counter(); turns = collections.Counter(); sents = collections.Counter()
for f in sorted(glob.glob(f'{BASE}/comision-sanidad/*/diario-*-comision-sanidad.xml')):
    m = re.search(r'diario-(\d+)-(\d{4}-\d{2}-\d{2})', f)
    diario, fecha = m.group(1), m.group(2)
    r = ET.parse(f).getroot()
    for u in r.iter(T + 'u'):
        who = (u.get('who') or '').lstrip('#')
        if who in CHAIR:
            continue
        name, affs = persons.get(who, (who, []))
        grupo = next((GROUP[a] for a in affs if a in GROUP), None)
        if grupo is None:  # entidades externas
            continue
        text = ' '.join(' '.join(seg.itertext()) for seg in u.findall('t:seg', NS))
        text = re.sub(r'\([^)]*\)', ' ', text)
        text = ' '.join(text.split())
        if not text:
            continue
        words[grupo] += len(text.split()); turns[grupo] += 1
        for sent in re.split(r'(?<=[.!?;:])\s+', text):
            sent = sent.strip()
            if len(sent.split()) < 4:
                continue
            sents[grupo] += 1
            ns = norm(sent)
            for fund, polos in COMPILED.items():
                for polo, pats in polos.items():
                    hits = [pat.pattern for pat in pats if pat.search(ns)]
                    if hits:
                        rows.append({'fecha': fecha, 'diario': diario, 'grupo': grupo,
                                     'orador': name, 'fundamento': fund, 'polo': polo,
                                     'patrones': ';'.join(hits), 'frase': sent[:400]})

with open(f'{BASE}/valores-2026-codificacion.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

ORDER = ['Más Madrid', 'Socialista', 'Vox', 'Popular (diputadas/os)',
         'PP/Gobierno (comparecientes)']
cnt = collections.Counter((r['grupo'], r['fundamento'], r['polo']) for r in rows)
def rate(g, fund, polo):
    return cnt[(g, fund, polo)] * 10000 / max(words[g], 1)

print('palabras', dict(words)); print('turnos', dict(turns)); print('frases', dict(sents))
for fund in LEX:
    for polo in LEX[fund]:
        print(fund, polo, {g: (cnt[(g, fund, polo)], round(rate(g, fund, polo), 1)) for g in ORDER})

# Ejemplos: frase más corta y representativa por grupo/fundamento (polo positivo y negativo)
def example(g, fund, polo):
    cand = [r for r in rows if r['grupo'] == g and r['fundamento'] == fund and r['polo'] == polo]
    if not cand:
        return None
    cand.sort(key=lambda r: abs(len(r['frase']) - 160))
    return cand[0]

# ---------- Informe ----------
doc = Document()
sistema(doc, 'Public Policy and Parliament in Madrid · Comisión de Sanidad 2026',
        'Valores defendidos por cada grupo político, Comisión de Sanidad 2026')
cabecera(doc, 'Análisis de valores · Corpus TEI ParlaMint',
         'Seis fundamentos morales según grupo parlamentario',
         'Comisión de Sanidad de la Asamblea de Madrid, 2026. Cuidado/daño, equidad/engaño, '
         'libertad/opresión, lealtad/traición, autoridad/subversión y santidad/degradación '
         'en las intervenciones globales de cada grupo; el Gobierno es el PP.')
metadatos(doc, [('Corpus', '13 sesiones TEI ParlaMint, feb–nov 2026'),
                ('Fuera, declarado', 'Diario 672 (02-02-2026), adjunto 404'),
                ('Unidad', 'Frase; codificación múltiple permitida'),
                ('Atribución', 'Comparecientes del Gobierno = PP/Gobierno, aparte de diputadas/os PP'),
                ('Excluidos', 'Presidencia y entidades externas'),
                ('Fecha', '29-12-2026')])

# Síntesis generada desde los conteos
def top_fund(g):
    vals = [(sum(cnt[(g, f, polo)] for polo in LEX[f]) * 10000 / words[g], f) for f in LEX]
    return sorted(vals, reverse=True)
syn = []
for g in ORDER:
    t = top_fund(g)
    syn.append((f'{g}. ', f'Fundamentos dominantes por 10.000 palabras: '
                + ', '.join(f'{f.lower()} ({v:.1f})' for v, f in t[:3]) + '.'))
caja_mensajes(doc, 'Síntesis', syn[:5])

p(doc, '1. Método en breve', 'PB Encabezado 1')
p(doc, 'Cada frase de las intervenciones de diputadas/os de cada grupo y de los comparecientes '
       'del Gobierno (atribuidos al PP/Gobierno y distinguidos de las diputadas/os del Popular) '
       'se codifica con un diccionario explícito de reglas léxicas en español para los dos polos '
       'de cada fundamento. Una frase puede codificar en varios fundamentos. Se excluyen la '
       'presidencia, por su función procedimental, y las entidades externas comparecientes. '
       'Los conteos se dan en bruto y por 10.000 palabras, porque los volúmenes de intervención '
       'difieren mucho entre grupos. El diccionario completo está en el script '
       'metodologia/scripts/analisis_valores_2026.py y cada frase codificada, con Diario, '
       'orador y patrón que disparó el código, en valores-2026-codificacion.csv.')

p(doc, '2. Volumen por grupo', 'PB Encabezado 1')
tabla(doc, 'Tabla 1. Intervenciones analizadas por grupo',
      ['Grupo', 'Turnos', 'Frases', 'Palabras'],
      [[f'**{g}', str(turns[g]), str(sents[g]), f'{words[g]:,}'.replace(',', '.')] for g in ORDER],
      [6.0, 3.0, 3.0, 3.0],
      nota='Presidencia y entidades externas excluidas. Diario 672 fuera, declarado.')

p(doc, '3. Perfil por fundamento y polo', 'PB Encabezado 1')
for fund in LEX:
    polos = list(LEX[fund])
    tabla(doc, f'Tabla. {fund}: apelaciones por 10.000 palabras (n entre paréntesis)',
          ['Grupo'] + [x.capitalize() for x in polos],
          [[f'**{g}'] + [f'{rate(g, fund, polo):.1f} ({cnt[(g, fund, polo)]})' for polo in polos]
           for g in ORDER],
          [6.0, 4.5, 4.5])

p(doc, '4. Lectura comparativa', 'PB Encabezado 1')
for g in ORDER:
    t = top_fund(g)
    pos = {f: rate(g, f, list(LEX[f])[0]) for f in LEX}
    neg = {f: rate(g, f, list(LEX[f])[1]) for f in LEX}
    p(doc, f'{g}: dominan {t[0][1].lower()} ({t[0][0]:.1f}/10.000) y {t[1][1].lower()} '
           f'({t[1][0]:.1f}); el polo positivo más invocado es '
           f'{max(pos, key=pos.get).lower()} y la denuncia más frecuente, '
           f'{max(neg, key=neg.get).lower()}. '
           f'En conjunto, {sum(pos.values()):.1f} apelaciones a polos positivos y '
           f'{sum(neg.values()):.1f} a polos negativos por 10.000 palabras: '
           + ('discurso más de denuncia que de afirmación.' if sum(neg.values()) > sum(pos.values())
              else 'discurso más afirmativo que de denuncia.'),
      negrita_prefijo=f'{g}. ')

p(doc, '5. Ejemplos literales', 'PB Encabezado 1')
for g in ORDER:
    items = []
    for fund in LEX:
        for polo in LEX[fund]:
            ex = example(g, fund, polo)
            if ex:
                items.append((f'{fund} · {polo} (Diario {ex["diario"]}, {ex["orador"]}). ',
                              f'«{ex["frase"]}»'))
    p(doc, g, 'PB Encabezado 2')
    vinetas(doc, items)

p(doc, '6. Metodología y límites', 'PB Encabezado 1')
vinetas(doc, [
 'Diccionario de reglas léxicas explícito en el script; no es un clasificador semántico. '
 'Capta apelaciones explícitas, no ironía, presuposición ni marco implícito.',
 'Ambigüedad declarada: términos como «compromiso con», «defensa de» o «valores» pueden '
 'aparecer sin carga moral plena; «daño» y «dolor» pueden ser descripción clínica. '
 'El CSV permite auditar frase a frase el patrón que disparó cada código.',
 '«Equidad/engaño» sigue la escala pedida: polo positivo de justicia/igualdad frente a '
 'denuncia de engaño, ocultación o manipulación.',
 'Atribución: comparecientes del Gobierno al PP/Gobierno, separados de diputadas/os del '
 'Popular; presidencia y entidades externas fuera. Diario 672 fuera, declarado; sin '
 'sesión en diciembre de 2026.',
 'Datos ParlaMint por defecto; la escala de valores es capa de análisis propia, no del '
 'corpus. Skill analisis_intervencion_parlamentaria intacta.',
])
doc.save(f'{BASE}/informe-valores-grupo-sanidad-2026.docx')
print('codificaciones', len(rows))
