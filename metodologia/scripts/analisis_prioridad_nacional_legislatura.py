#!/usr/bin/env python3
"""Análisis del término «prioridad nacional» asociado a sanidad, Comisión de
Sanidad XIII Legislatura (49/50 sesiones; Diario 672 fuera, declarado).
Rastreo literal y variantes sobre turnos TEI; página impresa verificada en
el PDF oficial. Las menciones en pleno quedan fuera del corpus y se
declaran como tales. Skill intacta."""
import sys, csv, re, glob, unicodedata
import xml.etree.ElementTree as ET
sys.path.insert(0, '/home/hatch/workspace/custom-skills/analisis_intervencion_parlamentaria/plantillas/visuales')
from docx import Document
from generar_plantillas import sistema, cabecera, metadatos, caja_mensajes, tabla, p, vinetas

REPO = '/home/hatch/workspace/repos/public-policy-and-parliament-in-madrid'
BASE = f'{REPO}/ejemplo-tei'
NS = {'t': 'http://www.tei-c.org/ns/1.0'}; T = '{http://www.tei-c.org/ns/1.0}'
XID = '{http://www.w3.org/XML/1998/namespace}id'

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower())
                   if unicodedata.category(c) != 'Mn')

PATRONES = [(r'prioridad nacional', 'literal'),
            (r'prioriz\w+.{0,40}espanoles', 'variante'),
            (r'espanol\w+ primero', 'variante'),
            (r'primero.{0,30}espanoles', 'variante'),
            (r'preferencia nacional', 'variante')]

root = ET.parse(f'{BASE}/ParlaMint-ES-MAD.xml').getroot()
persons = {}
for per in root.iter(T + 'person'):
    pn = per.find('.//t:persName', NS)
    name = ' '.join(''.join(pn.itertext()).split()) if pn is not None else per.get(XID)
    name = re.sub(r'([a-záéíóúñ])([A-ZÁÉÍÓÚÑ])', r'\1 \2', name).lstrip('—- ')
    persons[per.get(XID)] = (name, [a.get('ref') for a in per.findall('t:affiliation', NS)])
GROUP = {'#grupo-popular': 'Popular', '#grupo-mas-madrid': 'Más Madrid',
         '#grupo-socialista': 'Socialista', '#grupo-vox-madrid': 'Vox',
         '#gobierno-comunidad-madrid': 'PP/Gobierno'}
# Página impresa verificada a mano en el PDF oficial de cada Diario
PAGINA = {('561', 'Ana María Cuartero Lorenzo', 'literal'): '25692',
          ('561', 'Ana María Cuartero Lorenzo', 'variante'): '25693',
          ('561', 'Carlos Moreno Vinués', 'variante'): '25694',
          ('646', 'María Belén González Moreno', 'literal'): '29664',
          ('814', 'Lorena Morales Porro', 'literal'): '37301'}
CONTEXTO = {'561': 'PNL-477/2024 de Vox (prioridad en acceso sanitario)',
            '646': 'Comparecencia Asociación de Vecinos de Las Águilas (reclamaciones al SERMAS)',
            '814': 'Comparecencia EAPN Madrid (barreras de acceso, RD 180/2026)'}
FUNCION = {('561', 'Vox'): 'Introduce y defiende el concepto',
           ('561', 'Socialista'): 'Réplica: lo cita para rechazarlo',
           ('646', 'Vox'): 'Reutiliza el concepto como principio de acceso',
           ('814', 'Socialista'): 'Reapropiación: lo atribuye a la práctica del PP (DASE)'}

rows = []
for f in sorted(glob.glob(f'{BASE}/comision-sanidad/*/diario-*-comision-sanidad.xml')):
    m = re.search(r'diario-(\d+)-(\d{4}-\d{2}-\d{2})', f)
    diario, fecha = m.group(1), m.group(2)
    for u in ET.parse(f).getroot().iter(T + 'u'):
        who = (u.get('who') or '').lstrip('#')
        name, affs = persons.get(who, (who, []))
        grupo = next((GROUP[a] for a in affs if a in GROUP), '—')
        text = ' '.join(' '.join(s.itertext()) for s in u.findall('t:seg', NS))
        text = ' '.join(re.sub(r'\([^)]*\)', ' ', text).split())
        for sent in re.split(r'(?<=[.!?;:])\s+', text):
            for pat, tipo in PATRONES:
                if re.search(pat, norm(sent)):
                    rows.append({'fecha': fecha, 'diario': diario,
                                 'pagina_impresa': PAGINA.get((diario, name, tipo), ''),
                                 'orador': name, 'grupo': grupo, 'tipo': tipo,
                                 'patron': pat, 'contexto': CONTEXTO.get(diario, ''),
                                 'funcion': FUNCION.get((diario, grupo), ''),
                                 'frase': sent.strip()[:600]})
                    break

with open(f'{BASE}/prioridad-nacional-legislatura-codificacion.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('frases', len(rows))
for r in rows: print(r['fecha'], r['diario'], r['pagina_impresa'], r['orador'], r['grupo'], r['tipo'], r['frase'][:110])

doc = Document()
sistema(doc, 'Public Policy and Parliament in Madrid · Comisión de Sanidad XIII Legislatura',
        '«Prioridad nacional» y sanidad: rastreo del término en la legislatura')
cabecera(doc, 'Rastreo en corpus TEI ParlaMint · XIII Legislatura',
         'El término «prioridad nacional» asociado a sanidad',
         'Comisión de Sanidad de la Asamblea de Madrid, 2023-2026. Quién lo introduce, '
         'cuándo, a qué problema se asocia y cómo responden los demás grupos, con citas '
         'literales, Diario y página impresa.')
metadatos(doc, [('Corpus', '49 de 50 sesiones TEI ParlaMint, jul 2023-nov 2026'),
                ('Fuera, declarado', 'Diario 672 (02-02-2026), adjunto 404; plenos fuera del corpus'),
                ('Rastreo', 'Literal «prioridad nacional» + variantes de priorización por nacionalidad'),
                ('Unidad', 'Frase literal; debate completo leído en las sesiones con mención'),
                ('Fecha', '29-12-2026')])
caja_mensajes(doc, 'Síntesis', [
 ('Término tardío y escaso. ',
  'En 49 sesiones de Sanidad de la legislatura el literal «prioridad nacional» aparece '
  'solo 3 veces, en 3 sesiones, entre septiembre de 2025 y junio de 2026; con variantes '
  '(«priorizar de forma absoluta a los ciudadanos españoles», «pongamos a los españoles '
  'primero») son 5 frases. Ninguna mención en 2023, 2024 ni en la primera mitad de 2025.'),
 ('Lo introduce Vox como propuesta. ',
  'Ana María Cuartero Lorenzo lo presenta el 15-09-2025 en la PNL-477/2024 aplicado a la '
  'Atención Primaria, con tres medidas: priorización absoluta de españoles y residentes '
  'legales, limitación del acceso de inmigrantes en situación irregular a la ayuda '
  'humanitaria de riesgo vital y registro del coste de su atención. La PNL se rechazó '
  'por 16 votos contra 1.'),
 ('Problema al que se asocia. ',
  'Listas de espera, saturación de la Atención Primaria y coste fiscal: la demanda de la '
  'inmigración irregular como causa y el contribuyente español como perjudicado. En '
  'diciembre de 2025 Vox lo reutiliza ya como principio general de ordenación del acceso.'),
 ('Réplica y reapropiación. ',
  'Socialista y Más Madrid niegan la causalidad y la atribuyen a infrafinanciación y '
  'renta; el Popular lo califica de ilegal y xenófobo y defiende la gestión. En junio de '
  '2026 el Socialista reapropia el término contra el PP: «aquí no hace falta Vox para '
  'imponer la prioridad nacional… ya la tenemos», por el sistema DASE.'),
])

p(doc, '1. Método en breve', 'PB Encabezado 1')
p(doc, 'Rastreo frase a frase sobre los turnos literales del corpus TEI de la Comisión de '
       'Sanidad de la XIII Legislatura, con el literal «prioridad nacional» y variantes de '
       'priorización por nacionalidad («priorizar… españoles», «españoles primero», '
       '«preferencia nacional»). En las sesiones con mención se leyó el debate completo de '
       'la iniciativa para reconstruir argumentos, réplicas y respuesta del grupo del '
       'Gobierno; no hubo compareciente del Gobierno en ninguno de los tres debates, así que '
       'la respuesta gubernamental se recoge a través del Grupo Popular cuando interviene. '
       'Página impresa verificada en el PDF oficial de cada Diario. Las menciones en pleno '
       'quedan fuera de este corpus y se declaran aparte, sin mezclar denominadores. Cada '
       'frase está en prioridad-nacional-legislatura-codificacion.csv.')
tabla(doc, 'Tabla 1. Menciones del término y variantes en Comisión de Sanidad',
      ['Fecha', 'Diario (p.)', 'Orador/a (grupo)', 'Tipo', 'Función'],
      [[r['fecha'], f"{r['diario']} ({r['pagina_impresa']})", f"{r['orador']} ({r['grupo']})",
        r['tipo'], r['funcion']] for r in rows],
      [2.2, 2.2, 4.2, 1.8, 4.6],
      nota='5 frases en 3 sesiones de 49. Sin menciones en 2023-2024 ni ene-ago 2025.')

p(doc, '2. Quién lo introduce y cuándo: la PNL de Vox, septiembre de 2025', 'PB Encabezado 1')
p(doc, 'El término entra en la Comisión de Sanidad de la mano de Vox y como nombre de una '
       'propuesta, no como descripción de un problema. Ana María Cuartero Lorenzo defiende la '
       'PNL-477/2024 el 15 de septiembre de 2025 y declara que ya la habían propuesto en '
       'marzo de 2025 en el pleno, mención fuera de este corpus. El concepto se concreta en '
       'tres medidas sobre el acceso: priorización absoluta, limitación a la ayuda '
       'humanitaria de riesgo vital hasta la devolución y registro transparente del coste. '
       'El problema sanitario al que se asocia es la Atención Primaria deteriorada: listas '
       'de espera crecientes y demanda atribuida a la inmigración irregular, con ejemplos de '
       'Portugal, Francia y Andorra como precedentes de restricción y la pregunta de si los '
       'españoles deben pagar con sus impuestos una sanidad de la que disfrutan inmigrantes '
       'ilegales mientras crecen las listas de espera.')
vinetas(doc, [
 '«Proponemos que la Comunidad de Madrid aplique el concepto de prioridad nacional en la '
 'Atención Primaria, un concepto que se concreta en tres aspectos fundamentales» — Ana '
 'Cuartero Lorenzo (Vox), Diario 561, p. 25692, 15-09-2025.',
 '«Priorizar de forma absoluta a los ciudadanos españoles y a los residentes legales en '
 'el acceso a los servicios públicos sanitarios de nuestra región» — Ana María Cuartero Lorenzo '
 '(Vox), Diario 561, p. 25693, 15-09-2025.'])

p(doc, '3. Réplicas en el debate de la PNL y votación', 'PB Encabezado 1')
p(doc, 'El Socialista, con Carlos Moreno Vinués y Lorena Morales Porro, lo trata como debate '
       'ficticio que responsabiliza a las personas migrantes del colapso: no hay inmigrantes '
       'irregulares dilatando las listas de espera, la rapidez de acceso depende del nivel '
       'de renta y la presencia en Primaria equivaldría, con las cifras de la propia Vox, a '
       'un inmigrante irregular por centro de salud y día. Marta Carmona Osorio, de Más '
       'Madrid, lo califica de bochornoso y desplaza el foco al Gobierno: el PP no lo pone '
       'por escrito pero sus políticas se rigen por los mismos principios, con el sistema '
       'DASE como apartheid sanitario. El Grupo Popular, con García Molina, lo rechaza como '
       'populista, demagógico e ilegal, y también xenófobo y engañoso, defendiendo que '
       'Madrid tiene el menor tiempo de espera quirúrgica y atribuyendo la presión a las '
       'políticas del Gobierno de España. La PNL quedó rechazada por 16 votos en contra y '
       '1 a favor, sin enmiendas.')
vinetas(doc, [
 '«Pongamos a los españoles primero, dice Vox. […] No hay inmigrantes irregulares '
 'dilatando nuestras listas de espera» — Carlos Moreno Vinués (Socialista), Diario 561, '
 'p. 25694, 15-09-2025.',
 '«El problema de esta proposición no de ley no es la pataleta racista que trae Vox, el '
 'problema es que las políticas del Partido Popular […] se rigen por exactamente los '
 'mismos principios» — Marta Carmona Osorio (Más Madrid), Diario 561, 15-09-2025.'])

p(doc, '4. Reutilización como principio: diciembre de 2025', 'PB Encabezado 1')
p(doc, 'Dos meses y medio después, el término reaparece ya sin iniciativa propia: en la '
       'comparecencia de la Asociación de Vecinos y Consumidores de Las Águilas sobre su '
       'campaña de reclamaciones al SERMAS, el 1 de diciembre de 2025, María Belén González Moreno '
       '(Vox) lo invoca como principio de ordenación del acceso frente a listas de espera '
       'disparadas, saturación y falta de médico titular, asociándolo a crecimiento '
       'demográfico e inmigración sin planificación. La definición se desplaza del criterio '
       'de nacionalidad al de contribución: priorizar a quienes sostienen con sus impuestos '
       'la sanidad, viven y trabajan aquí. Ningún otro grupo recoge el término en esa '
       'sesión; el debate sigue sobre reclamaciones, financiación y gestión.')
vinetas(doc, [
 '«Desde nuestro grupo parlamentario defendemos un concepto muy similar, que es el de '
 'prioridad nacional […]: los recursos públicos deben priorizar a quienes sostienen con '
 'sus impuestos esta sanidad» — María Belén González Moreno (Vox), Diario 646, p. 29664, 01-12-2025.'])

p(doc, '5. Reapropiación contra el Gobierno: junio de 2026', 'PB Encabezado 1')
p(doc, 'La tercera mención cambia de manos y de sentido. En la comparecencia de EAPN '
       'Madrid sobre barreras de acceso, el 15 de junio de 2026, ya con el Real Decreto '
       '180/2026 de universalidad en vigor, Lorena Morales Porro (Socialista) usa el término '
       'para acusar al Gobierno regional de aplicarlo de hecho mediante el DASE: de unos '
       '26.300 documentos de asistencia sanitaria autorizados al año entre 2021 y 2023 a 5 '
       'en 2025, según la respuesta oficial que cita. Vox, con Barrero Alba, había defendido '
       'en la misma comparecencia la obligación de atender la urgencia y cumplir la ley, '
       'discrepando del enfoque de derechos y reclamando análisis de sostenibilidad e '
       'impacto de la inmigración irregular, sin pronunciar el término. El Grupo Popular '
       'defendió la gestión y la necesidad de verificar aseguramiento y cobertura previa. '
       'El término pasa así de propuesta de Vox a acusación contra el PP.')
vinetas(doc, [
 '«Aquí no hace falta Vox para imponer la prioridad nacional, señora Barrero, no hace '
 'falta usted, porque ya la tenemos aquí desde hace años y se va incrementando» — Marta '
 'Lorena Morales Porro (Socialista), Diario 814, p. 37301, 15-06-2026.'])

p(doc, '6. Fuera del corpus Sanidad: el pleno', 'PB Encabezado 1')
p(doc, 'Declarado aparte y sin contar en el denominador: Cuartero Lorenzo afirma en la '
       'comisión que la propuesta ya se llevó al pleno en marzo de 2025. En plenos ya '
       'documentados en proyectos anteriores, Isabel Pérez Moñino-Aranda (Vox) usó el marco '
       'de prioridad nacional en la pregunta de control del 10-12-2026 sobre becas comedor '
       '(Diario 913, p. 42139), con la fórmula «condenado a ser el hospital, el albergue del '
       'mundo entero», y el «hospital del mundo» el 09-04-2026 a propósito del Real Decreto '
       '180/2026 (Diario 745, p. 33911) y el 19-11-2026 sobre demoras en Primaria (Diario '
       '897, p. 41297). Es decir, el marco circula en pleno antes y después de su paso por '
       'la comisión, pero en Sanidad su presencia literal es breve y concentrada.')

p(doc, '7. Lectura de conjunto', 'PB Encabezado 1')
p(doc, 'En la Comisión de Sanidad, «prioridad nacional» no es un término de uso corriente '
       'sino una etiqueta de propuesta: entra en septiembre de 2025 con la PNL de Vox, se '
       'reutiliza en diciembre como principio de acceso ligado a listas de espera y '
       'contribución fiscal, y en junio de 2026 el Socialista lo reapropia contra la '
       'práctica administrativa del Gobierno regional. El problema sanitario asociado es '
       'siempre el mismo, el acceso a la Atención Primaria y las listas de espera, pero la '
       'causa raíz se disputa: demanda migratoria y sostenibilidad para Vox; '
       'infrafinanciación y renta para Socialista y Más Madrid; gestión y políticas '
       'estatales para el Popular. Que el Gobierno no compareciera en ninguno de los tres '
       'debates y que la única votación fuera 16 a 1 sitúa el término, en esta comisión, '
       'más en el terreno de la señalización política que en el de la decisión.')

p(doc, '8. Límites', 'PB Encabezado 1')
vinetas(doc, [
 'Rastreo literal y de variantes declaradas: marcos equivalentes sin esas palabras '
 '(«hospital del mundo», sostenibilidad, turismo sanitario) quedan fuera del conteo y '
 'solo se citan como contexto.',
 'Diario 672 (02-02-2026) fuera del corpus, declarado; si contuviera el término, el '
 'conteo cambiaría.',
 'Plenos fuera del corpus: las menciones de pleno se declaran sin enumeración completa '
 'de la legislatura.',
 'Cifras citadas por las oradoras y oradores se atribuyen a quien las pronunció; este '
 'rastreo no las verifica.',
 'Página impresa verificada en el PDF oficial para las menciones literales; la cita de '
 'Carmona Osorio se da con Diario y fecha.'])

doc.save(f'{BASE}/informe-prioridad-nacional-legislatura.docx')
print('OK docx')
