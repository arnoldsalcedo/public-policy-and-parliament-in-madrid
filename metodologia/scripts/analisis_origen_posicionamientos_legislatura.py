#!/usr/bin/env python3
"""Rastreo literal en Comisión de Sanidad, XIII Legislatura (49/50 sesiones;
Diario 672 fuera, declarado): apelaciones a nacionalidad/raza/origen como
causa raíz y posicionamientos sobre aborto, eutanasia/ayuda para morir y
financiación pública de la sanidad. Unidad: frase. Diccionario explícito de
reglas léxicas; la posición solo se codifica cuando la frase contiene un
marcador literal de esa posición (sin inferir intención). Presidencia y
entidades externas excluidas; comparecientes del Gobierno = PP/Gobierno,
distinguidos de diputadas/os del Popular. Página impresa verificada en el
PDF oficial de cada Diario cuando la cita se localiza en él.
"""
import sys, csv, re, glob, collections, unicodedata, subprocess, os
import xml.etree.ElementTree as ET
sys.path.insert(0, '/home/hatch/workspace/custom-skills/analisis_intervencion_parlamentaria/plantillas/visuales')
from docx import Document
from generar_plantillas import sistema, cabecera, metadatos, caja_mensajes, tabla, p, vinetas

REPO = '/home/hatch/workspace/repos/public-policy-and-parliament-in-madrid'
BASE = f'{REPO}/ejemplo-tei'
NS = {'t': 'http://www.tei-c.org/ns/1.0'}
T = '{http://www.tei-c.org/ns/1.0}'
XID = '{http://www.w3.org/XML/1998/namespace}id'

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower())
                   if unicodedata.category(c) != 'Mn')

# --- Diccionarios (sobre texto normalizado sin acentos) ---
ORIGEN_TEMA = [r'\binmigra\w*', r'\bmigrantes?\b', r'\bsin papeles\b',
               r'\bprioridad nacional\b', r'\bmena\b', r'\bmenores extranjeros\b',
               r'\bpoblacion (inmigrante|extranjera|nacional)\b',
               r'\b(ciudadanos|personas|pacientes|menores) extranjeros?\b',
               r'\bextranjeros (en|sin|no|alojados|que|procedentes)\b',
               r'\bnacionalidad espanola\b', r'\braza\b', r'\bracial\w*',
               r'\betnia\w*', r'\borigen (etnico|nacional)\b',
               r'\bpaises de origen\b', r'\bhospital del mundo\b']
ORIGEN_CAUSAL = [r'prioridad nacional', r'priorizar.*espanoles',
                 r'limitar.*acceso.*inmigrantes', r'restringir.*inmigrantes',
                 r'perjudicados por.*inmigracion', r'tensionan los servicios',
                 r'efectos que la inmigracion.*provocando',
                 r'inmigracion.*(colapso|presion|saturacion|revientan|problema|impacto|coste|gasto)',
                 r'(presion|saturacion|colapso).*inmigracion',
                 r'pagar.*sanidad.*inmigrantes', r'acceso gratuito de inmigrantes',
                 r'atencion sanitaria universal a inmigrantes.*problema',
                 r'crecimiento poblacional.*inmigrantes',
                 r'poblacion inmigrante acude mas a urgencias',
                 r'sostenibilidad.*inmigracion', r'aumento de la poblacion atendida']
ORIGEN_REPLICA = [r'no (es|hay|son).*inmigra', r'culpabiliz\w*.*inmigra',
                  r'responsabilizar a la inmigracion', r'echar la culpa a la inmigracion',
                  r'mentiras como que.*inmigrantes', r'no en la inmigracion',
                  r'discriminad\w* porque es inmigrante',
                  r'penalizar.*personas inmigrantes',
                  r'obstaculos sanitarios a personas.*inmigrantes',
                  r'negandoles el derecho a la sanidad',
                  r'facturaciones indebidas.*extranjeros',
                  r'supremacista', r'prioridad nacional.*ya la tenemos', r'racismo que practica',
                  r'politicas contra las personas migrantes',
                  r'acceso a la sanidad para personas migrantes no esta garantizado',
                  r'dejo a casi.*personas sin cobertura sanitaria',
                  r'violentar a migrantes', r'quemar en hogueras a personas migrantes']
ORIGEN_GESTION = [r'\bdase\b', r'documento de asistencia sanitaria',
                  r'mismas condiciones que las personas con nacionalidad',
                  r'real decreto 180/2026', r'sin residencia legal',
                  r'condicion de extranjero', r'proteccion internacional',
                  r'marco legal.*extranjeros', r'desplazados de ucrania']

ABORTO_TEMA = [r'\baborto\w*', r'interrupcion voluntaria del embarazo',
               r'\bive\b', r'no nacido', r'\bconcebido\b',
               r'clinicas (acreditadas|de aborto)']
ABORTO_CONTRA = [r'defensa de la vida', r'defender la vida', r'defendemos la vida',
                 r'derecho a la vida del', r'vida desde la concepcion',
                 r'(defender|cuidar|proteger) al no nacido',
                 r'contra el aborto', r'oposicion al aborto',
                 r'ley del aborto.*(derog|inconstitucional)',
                 r'derogar.*aborto', r'aborto.*(negocio|asesinato)',
                 r'alternativas al aborto', r'ayudas a la maternidad',
                 r'aborto no (es|puede ser) (un derecho|una extension)',
                 r'contradicen.*principios de la fe']
ABORTO_PRO = [r'derecho a decidir', r'libre eleccion', r'derechos reproductivos',
              r'garantizar el acceso.*(aborto|ive|interrupcion)',
              r'acceso (seguro|garantizado|equitativo).*(aborto|ive)',
              r'acos\w*.*clinicas', r'barreras.*(aborto|ive)',
              r'prestacion sanitaria.*interrupcion',
              r'salud sexual y reproductiva', r'decidir sobre su cuerpo',
              r'derecho al aborto']

EUT_TEMA = [r'\beutanasia\b', r'ayuda para morir', r'muerte digna',
            r'ley de eutanasia', r'suicidio asistido']
EUT_CONTRA = [r'contra la eutanasia', r'oposicion a la eutanasia',
              r'prohibir la eutanasia', r'derogar.*eutanasia',
              r'lo mas grave es aprobar una ley de eutanasia',
              r'contradicen.*principios de la fe',
              r'ley de eutanasia.*(derog|inconstitucional|error)',
              r'eutanasia.*(matar|asesinato|negocio)',
              r'cuidados paliativos.*alternativa',
              r'alternativa.*eutanasia', r'defensa de la vida.*eutanasia',
              r'defender la objecion de conciencia']
EUT_PRO = [r'derecho a.*(eutanasia|muerte digna|ayuda para morir)',
           r'muerte digna', r'autonomia.*(eutanasia|morir)',
           r'garantizar.*(eutanasia|ayuda para morir)',
           r'obstaculos.*(eutanasia|ayuda para morir)',
           r'aplicacion de la ley de eutanasia', r'libertad.*morir']

FIN_TEMA = [r'financiacion publica', r'sanidad publica', r'privatiz\w*',
            r'externaliz\w*', r'colaboracion publico', r'\bconciertos?\b',
            r'infrafinanciacion', r'inversion publica', r'gasto sanitario',
            r'presupuesto.*sanidad', r'fondos publicos']
FIN_PUBLICA = [r'defensa de la sanidad publica', r'defender la sanidad publica',
               r'infrafinanciacion', r'recortes',
               r'(denunci|critic|contra|frenar|revertir)\w*.*(privatiz|externaliz)',
               r'(privatiz|externaliz)\w*.*(negocio|deterioro|desmantelamiento|perjuicio)',
               r'mas inversion', r'aumentar.*inversion',
               r'financiacion publica.*(necesari|garantiz|defend)',
               r'desmantelamiento.*public', r'deterioro.*sanidad publica',
               r'externaliz\w*.*(nefast|delet|masiva)', r'esquilmando',
               r'menos invierte en sanidad', r'deriva.*dinero a la gestion privada',
               r'expulsar.*poliza privada', r'barreras de acceso a la sanidad publica',
               r'negocio.*sanidad', r'mercantiliz\w*']
FIN_COLAB = [r'(defend|apost|apoy|impuls)\w*.*colaboracion publico',
             r'no nos oponemos a la colaboracion publico',
             r'colaboracion publico-privada.*(funciona|eficien|necesari|garantiz|calidad)',
             r'concierto.*(necesari|garantiz|eficien|funciona)',
             r'no existe.*externaliz', r'no es privatizacion',
             r'no se ha externalizado', r'funciona este modelo',
             r'modelo.*concesion.*(funciona|eficien|calidad)']
FIN_CONTENCION = [r'sostenibilidad.*(sistema|gasto)', r'fondos.*limitados',
                  r'contener el gasto', r'eficiencia en el gasto',
                  r'no se puede gastar']

def any_pat(pats, ns):
    return [pat for pat in pats if re.search(pat, ns)]

def clasifica(ns):
    """Devuelve lista (eje, posicion, patrones)."""
    out = []
    if any_pat(ORIGEN_TEMA, ns) and 'medicamentos extranjeros' not in ns \
       and 'medicamento extranjero' not in ns:
        if any_pat(ORIGEN_REPLICA, ns):
            out.append(('Nacionalidad/origen', 'Réplica/defensa de acceso', any_pat(ORIGEN_REPLICA, ns)))
        elif any_pat(ORIGEN_CAUSAL, ns):
            out.append(('Nacionalidad/origen', 'Causa raíz/exclusión', any_pat(ORIGEN_CAUSAL, ns)))
        elif any_pat(ORIGEN_GESTION, ns):
            out.append(('Nacionalidad/origen', 'Gestión/marco legal', any_pat(ORIGEN_GESTION, ns)))
        else:
            out.append(('Nacionalidad/origen', 'Mención', any_pat(ORIGEN_TEMA, ns)))
    if any_pat(ABORTO_TEMA, ns):
        if any_pat(ABORTO_CONTRA, ns) and not re.search(
                r'(hablan ustedes de que defienden|se oponen al aborto)', ns):
            out.append(('Aborto/IVE', 'Contra el aborto', any_pat(ABORTO_CONTRA, ns)))
        elif any_pat(ABORTO_PRO, ns) and 'bajo el supuesto' not in ns:
            out.append(('Aborto/IVE', 'A favor del acceso', any_pat(ABORTO_PRO, ns)))
        else:
            out.append(('Aborto/IVE', 'Mención/gestión', any_pat(ABORTO_TEMA, ns)))
    if any_pat(EUT_TEMA, ns):
        if any_pat(EUT_CONTRA, ns) and not re.search(
                r'(campana de vox|buscar que se prohiba|debate sobre la prohibicion)', ns):
            out.append(('Eutanasia/ayuda para morir', 'Contra', any_pat(EUT_CONTRA, ns)))
        elif any_pat(EUT_PRO, ns):
            out.append(('Eutanasia/ayuda para morir', 'A favor del derecho', any_pat(EUT_PRO, ns)))
        else:
            out.append(('Eutanasia/ayuda para morir', 'Mención/gestión', any_pat(EUT_TEMA, ns)))
    if any_pat(FIN_TEMA, ns):
        hits = []
        if any_pat(FIN_PUBLICA, ns):
            hits.append(('Financiación pública', 'Defensa de lo público/crítica a externalización', any_pat(FIN_PUBLICA, ns)))
        if any_pat(FIN_COLAB, ns):
            hits.append(('Financiación pública', 'Defensa colaboración/conciertos', any_pat(FIN_COLAB, ns)))
        if any_pat(FIN_CONTENCION, ns):
            hits.append(('Financiación pública', 'Contención/sostenibilidad', any_pat(FIN_CONTENCION, ns)))
        out.extend(hits if hits else
                   [('Financiación pública', 'Mención/gestión', any_pat(FIN_TEMA, ns))])
    return out

# --- Registro de personas ---
root = ET.parse(f'{BASE}/ParlaMint-ES-MAD.xml').getroot()
persons = {}
for per in root.iter(T + 'person'):
    pn = per.find('.//t:persName', NS)
    name = ' '.join(''.join(pn.itertext()).split()) if pn is not None else per.get(XID)
    name = re.sub(r'([a-záéíóúñ])([A-ZÁÉÍÓÚÑ])', r'\1 \2', name).lstrip('—- ')
    persons[per.get(XID)] = (name, [a.get('ref') for a in per.findall('t:affiliation', NS)])
GROUP = {'#grupo-popular': 'Popular (diputadas/os)', '#grupo-mas-madrid': 'Más Madrid',
         '#grupo-socialista': 'Socialista', '#grupo-vox-madrid': 'Vox',
         '#gobierno-comunidad-madrid': 'PP/Gobierno (comparecientes)'}
CHAIR = {'presidenta', 'presidente', 'vicepresidenta'}
ORDER = ['Más Madrid', 'Socialista', 'Vox', 'Popular (diputadas/os)',
         'PP/Gobierno (comparecientes)']

rows = []
words = collections.Counter(); turns = collections.Counter()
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
        if grupo is None:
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
            for eje, pos, pats in clasifica(norm(sent)):
                rows.append({'fecha': fecha, 'anio': fecha[:4], 'diario': diario,
                             'grupo': grupo, 'orador': name, 'eje': eje,
                             'posicion': pos, 'patrones': ';'.join(pats),
                             'frase': sent[:500], 'pagina_impresa': ''})

# --- Página impresa: localizar la frase en el PDF oficial ---
pdfs = {}
for pf in glob.glob(f'{REPO}/diarios-sanidad-xiii/pdf/*.pdf'):
    m = re.search(r'xiii-ds-(\d+)\.pdf', pf)
    if m:
        pdfs[m.group(1)] = pf
page_cache = {}
def paginas(diario):
    if diario in page_cache:
        return page_cache[diario]
    out = []
    if diario in pdfs:
        try:
            txt = subprocess.run(['pdftotext', '-layout', pdfs[diario], '-'],
                                 capture_output=True, text=True, timeout=120).stdout
            for pg in txt.split('\f'):
                nums = re.findall(r'^\s*(\d{4,6})\s*$', pg, re.M)
                printed = nums[-1] if nums else ''
                out.append((printed, norm(re.sub(r'\s+', ' ', pg))))
        except Exception:
            out = []
    page_cache[diario] = out
    return out

for r in rows:
    frag = ' '.join(norm(r['frase']).split()[:9])
    frag = re.sub(r'[^a-z0-9 ]', '', frag)
    for printed, ptext in paginas(r['diario']):
        if frag and frag in re.sub(r'[^a-z0-9 ]', '', ptext):
            r['pagina_impresa'] = printed
            break

with open(f'{BASE}/origen-posicionamientos-legislatura-codificacion.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

cnt = collections.Counter((r['eje'], r['posicion'], r['grupo']) for r in rows)
by_year = collections.Counter((r['eje'], r['posicion'], r['anio']) for r in rows)
by_speaker = collections.Counter((r['eje'], r['posicion'], r['grupo'], r['orador']) for r in rows)
print('palabras', dict(words)); print('turnos', dict(turns)); print('filas', len(rows),
      'con página', sum(1 for r in rows if r['pagina_impresa']))
for eje in ['Nacionalidad/origen', 'Aborto/IVE', 'Eutanasia/ayuda para morir', 'Financiación pública']:
    for pos in sorted({r['posicion'] for r in rows if r['eje'] == eje}):
        print(eje, '|', pos, {g: cnt[(eje, pos, g)] for g in ORDER},
              {y: by_year[(eje, pos, y)] for y in ['2023', '2024', '2025', '2026']})

def rate(n, g):
    return n * 10000 / max(words[g], 1)

def cita(eje, pos, grupo=None, clave=None, maxlen=340):
    cand = [r for r in rows if r['eje'] == eje and r['posicion'] == pos
            and (grupo is None or r['grupo'] == grupo)
            and (clave is None or clave in norm(r['frase']))]
    if not cand:
        return None
    cand.sort(key=lambda r: (not r['pagina_impresa'], abs(len(r['frase']) - 190)))
    r = cand[0]
    fr = r['frase'] if len(r['frase']) <= maxlen else r['frase'][:maxlen].rsplit(' ', 1)[0] + '…'
    pg = f", p. {r['pagina_impresa']}" if r['pagina_impresa'] else ''
    return f'«{fr}» — {r["orador"]} ({r["grupo"]}), Diario {r["diario"]}{pg}, {r["fecha"]}.'

# ---------- Informe ----------
doc = Document()
sistema(doc, 'Public Policy and Parliament in Madrid · Comisión de Sanidad XIII Legislatura',
        'Origen como causa raíz y posicionamientos: aborto, eutanasia y financiación pública')
cabecera(doc, 'Rastreo en corpus TEI ParlaMint · XIII Legislatura',
         'Nacionalidad y origen como causa raíz; aborto, eutanasia y financiación pública',
         'Comisión de Sanidad de la Asamblea de Madrid, 2023-2026. Frases literales '
         'codificadas por grupo y orador, con Diario y página impresa; la posición '
         'solo se atribuye cuando la frase la dice.')
metadatos(doc, [('Corpus', '49 de 50 sesiones TEI ParlaMint, jul 2023-nov 2026'),
                ('Fuera, declarado', 'Diario 672 (02-02-2026), adjunto 404'),
                ('Unidad', 'Frase; un eje puede codificar junto a otro'),
                ('Atribución', 'Comparecientes del Gobierno = PP/Gobierno, aparte de diputadas/os PP'),
                ('Excluidos', 'Presidencia y entidades externas'),
                ('Fecha', '29-12-2026')])

def n(eje, pos, g=None):
    return sum(cnt[(eje, pos, x)] for x in ORDER if g is None or x == g)

syn = [
 ('Origen como causa raíz. ',
  f'{n("Nacionalidad/origen", "Causa raíz/exclusión")} frases lo atribuyen o proponen '
  f'excluir/priorizar por nacionalidad; de ellas, {n("Nacionalidad/origen", "Causa raíz/exclusión", "Vox")} '
  f'son de Vox. La réplica/defensa de acceso suma {n("Nacionalidad/origen", "Réplica/defensa de acceso")} frases, '
  'concentradas en Socialista y Más Madrid.'),
 ('Aborto/IVE. ',
  f'Contra el aborto: {n("Aborto/IVE", "Contra el aborto")} frases con marcador literal; '
  f'a favor del acceso: {n("Aborto/IVE", "A favor del acceso")}. El tema se menciona o gestiona '
  f'en {n("Aborto/IVE", "Mención/gestión")} frases más.'),
 ('Eutanasia. ',
  f'Contra: {n("Eutanasia/ayuda para morir", "Contra")} frases; a favor del derecho: '
  f'{n("Eutanasia/ayuda para morir", "A favor del derecho")}; mención/gestión: '
  f'{n("Eutanasia/ayuda para morir", "Mención/gestión")}.'),
 ('Financiación pública. ',
  f'Defensa de lo público o crítica a la externalización: '
  f'{n("Financiación pública", "Defensa de lo público/crítica a externalización")} frases; '
  f'defensa de colaboración/conciertos: {n("Financiación pública", "Defensa colaboración/conciertos")}; '
  f'contención/sostenibilidad: {n("Financiación pública", "Contención/sostenibilidad")}.'),
]
caja_mensajes(doc, 'Síntesis', syn)

p(doc, '1. Método en breve', 'PB Encabezado 1')
p(doc, 'Rastreo frase a frase sobre los turnos literales del corpus TEI de la Comisión de '
       'Sanidad de la XIII Legislatura. Cada eje tiene un diccionario explícito de reglas '
       'léxicas en español, publicado en el script '
       'metodologia/scripts/analisis_origen_posicionamientos_legislatura.py. Una frase solo '
       'cuenta como posición —causa raíz, contra, a favor, defensa— si contiene un marcador '
       'literal de esa posición; si solo nombra el tema, cuenta como mención/gestión. No se '
       'infiere intención, ideología ni efecto más allá de lo que la frase dice. Se excluyen '
       'la presidencia y las entidades externas; los comparecientes del Gobierno se atribuyen '
       'al PP/Gobierno y se distinguen de las diputadas y diputados del Popular. Cada frase '
       'codificada, con Diario, orador, patrón que disparó el código y página impresa cuando '
       'se localiza en el PDF oficial, está en '
       'origen-posicionamientos-legislatura-codificacion.csv. Conteos en bruto y por '
       '10.000 palabras, porque el volumen de intervención difiere entre grupos.')
tabla(doc, 'Tabla 1. Volumen analizado por grupo',
      ['Grupo', 'Turnos', 'Palabras'],
      [[g, str(turns[g]), f'{words[g]:,}'.replace(',', '.')] for g in ORDER],
      [7.0, 3.5, 3.5],
      nota='Presidencia y entidades externas excluidas. Diario 672 fuera, declarado.')

EJES = [('Nacionalidad/origen', '2. Nacionalidad, raza u origen como causa raíz',
         'La apelación causal o excluyente —priorizar por nacionalidad, limitar el acceso, '
         'atribuir presión, coste o colapso a la inmigración— aparece solo en un grupo y '
         'se concentra en 2025-2026, con la PNL de prioridad nacional y el debate del Real '
         'Decreto 180/2026. El Gobierno responde en registro de gestión: DASE, marco legal y '
         'asistencia en las mismas condiciones. Socialista y Más Madrid replican negando la '
         'causalidad y atribuyendo el deterioro a la infrafinanciación; una frase de Más Madrid '
         'acusa literalmente de racismo. No se localiza ninguna apelación a la raza o la etnia '
         'como causa del problema: raza/racial/etnia no aparecen en ese sentido.'),
        ('Aborto/IVE', '3. Posicionamiento contra el aborto y a favor del acceso',
         'El marcador contra el aborto —defensa de la vida, no nacido, alternativas, objeción— '
         'y el marcador a favor del acceso —derecho a decidir, acceso garantizado, acoso a '
         'clínicas— se reparten por grupo como muestra la tabla; la mención/gestión recoge el '
         'resto de frases que nombran la IVE sin marcador de posición en la misma frase, '
         'incluida buena parte de la respuesta administrativa del Gobierno.'),
        ('Eutanasia/ayuda para morir', '4. Posicionamiento sobre eutanasia y ayuda para morir',
         'El debate se ordena entre objeción y cuidados paliativos como alternativa, de un '
         'lado, y derecho, autonomía y aplicación efectiva de la ley, del otro. La '
         'mención/gestión incluye el registro de objetores y la tramitación administrativa.'),
        ('Financiación pública', '5. Financiación pública de la sanidad',
         'La defensa de lo público se dice sobre todo como crítica: infrafinanciación, recortes, '
         'externalización y privatización. La defensa de la colaboración público-privada y los '
         'conciertos se dice como eficiencia, libertad de elección y funcionamiento del modelo. '
         'La contención aparece como sostenibilidad y fondos limitados. Una misma frase puede '
         'codificar en dos posiciones de este eje si contiene ambos marcadores.')]
for eje, titulo, lectura in EJES:
    p(doc, titulo, 'PB Encabezado 1')
    ORDEN_POS = ['Causa raíz/exclusión', 'Réplica/defensa de acceso', 'Gestión/marco legal',
                 'Contra el aborto', 'A favor del acceso', 'Contra', 'A favor del derecho',
                 'Defensa de lo público/crítica a externalización',
                 'Defensa colaboración/conciertos', 'Contención/sostenibilidad',
                 'Mención', 'Mención/gestión']
    posiciones = sorted({r['posicion'] for r in rows if r['eje'] == eje},
                        key=lambda x: ORDEN_POS.index(x) if x in ORDEN_POS else 99)
    tabla(doc, f'Tabla. {eje}: frases por grupo (por 10.000 palabras entre paréntesis)',
          ['Posición'] + [g.replace(' (diputadas/os)', '').replace(' (comparecientes)', '') for g in ORDER],
          [[pos] + [f'{cnt[(eje, pos, g)]} ({rate(cnt[(eje, pos, g)], g):.1f})' for g in ORDER]
           for pos in posiciones],
          [4.6] + [2.1] * 5)
    tabla(doc, f'Tabla. {eje}: evolución por año (frases)',
          ['Posición', '2023', '2024', '2025', '2026'],
          [[pos] + [str(by_year[(eje, pos, y)]) for y in ['2023', '2024', '2025', '2026']]
           for pos in posiciones],
          [6.5, 2.0, 2.0, 2.0, 2.0],
          nota='2023 desde julio; 2026 sin Diario 672, declarado.')
    p(doc, lectura)
    principal = next((x for x in posiciones if not x.startswith('Mención')), posiciones[0])
    tops = sorted([(c, g, o) for (e, pos, g, o), c in by_speaker.items()
                   if e == eje and pos == principal], reverse=True)[:5]
    if tops:
        p(doc, f'Quién más lo dice en «{principal}»: ' +
          '; '.join(f'{o} ({g}, {c})' for c, g, o in tops) + '.')
    citas = []
    for pos in [x for x in posiciones if not x.startswith('Mención')]:
        for g in ORDER:
            c = cita(eje, pos, g)
            if c and cnt[(eje, pos, g)] >= 1:
                citas.append(c)
    if citas:
        p(doc, 'Citas literales', 'PB Encabezado 2')
        vinetas(doc, citas[:8])

p(doc, '6. Límites', 'PB Encabezado 1')
vinetas(doc, [
 'Diccionario léxico de marcadores explícitos: capta lo que la frase dice, no ironía, marco implícito ni posición sostenida en frases vecinas sin marcador propio.',
 'La mención/gestión no es neutralidad: es ausencia de marcador de posición en esa frase concreta.',
 '«Extranjero» referido a medicamentos y «origen» genérico quedan fuera por regla explícita; raza/etnia se buscaron con límite de palabra para no contar «terrazas».',
 'Página impresa localizada en el PDF oficial para la mayoría de frases; donde no se localiza, el CSV la deja en blanco y la cita se da con Diario y fecha.',
 'Diario 672 (02-02-2026) fuera del corpus, declarado; ninguna sesión de diciembre de 2026 consta en Sanidad.',
 'Cifras citadas en las frases se atribuyen a quien las pronunció; este rastreo no las verifica.',
])

doc.save(f'{BASE}/informe-origen-posicionamientos-legislatura.docx')
print('OK docx')
