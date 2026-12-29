#!/usr/bin/env python3
"""Informe: iniciativas sobre listas de espera, Comisión de Sanidad 2026.
Fuente: corpus TEI ParlaMint (13 sesiones; Diario 672 fuera) y
tematicas-2026-iniciativas.csv. Conjunto núcleo: 14 iniciativas donde la
espera/demora es objeto o argumento central (Socialista 5, Más Madrid 6,
Vox 3; Popular 0 preguntas, 3 comparecencias de entidades con menciones).
Cifras atribuidas a quien las pronunció; sin verificación externa."""
import sys, csv
sys.path.insert(0, '/home/hatch/workspace/custom-skills/analisis_intervencion_parlamentaria/plantillas/visuales')
from docx import Document
from generar_plantillas import sistema, cabecera, metadatos, caja_mensajes, tabla, p, vinetas

BASE = '/home/hatch/workspace/repos/public-policy-and-parliament-in-madrid/ejemplo-tei'
doc = Document()
sistema(doc, 'Public Policy and Parliament in Madrid · Comisión de Sanidad 2026',
        'Listas de espera en la Comisión de Sanidad 2026: causa raíz según grupo')
cabecera(doc, 'Análisis de iniciativas · Corpus TEI ParlaMint',
         'Listas de espera: qué causa raíz intenta demostrar cada grupo',
         'Comisión de Sanidad de la Asamblea de Madrid, 2026. Catorce iniciativas núcleo '
         'y tres comparecencias de entidades; argumentos, cifras, respuesta del Gobierno y réplicas.')
metadatos(doc, [('Corpus', '13 sesiones TEI ParlaMint, feb–nov 2026'),
                ('Fuera, declarado', 'Diario 672 (02-02-2026), adjunto 404'),
                ('Iniciativas núcleo', '14 (Socialista 5, Más Madrid 6, Vox 3, Popular 0)'),
                ('Comparecencias', '3 de entidades a petición del Popular'),
                ('Cifras', 'Atribuidas a quien las pronunció; sin verificar'),
                ('Fecha', '29-12-2026')])
caja_mensajes(doc, 'Síntesis', [
    ('Tres causas raíz en disputa. ', 'Socialista y Más Madrid atribuyen la espera a recursos e inversión regional insuficientes y a un modelo que deriva actividad a medios ajenos; Vox, a demanda añadida por población y cobertura sin financiación estatal; el Gobierno responde que la demora baja y que Madrid lidera los indicadores nacionales.'),
    ('El Popular no pregunta. ', 'Ninguna iniciativa propia sobre listas de espera; en sus tres comparecencias de entidades no pronuncia «listas de espera» ni una vez y desplaza el marco a resultados comparados, paraguas nacional o humanización.'),
    ('La batalla es también de medición. ', 'La oposición denuncia esperas invisibles (sin cita asignada, solicitudes reclasificadas, prioridades rebajadas); el Gobierno contesta con demora media oficial y comparativa nacional.'),
    ('Respuestas sin la cifra pedida. ', 'En Atención Temprana, reproducción asistida, citas forzadas de matronas e impacto del decreto de cobertura, el Gobierno no da la magnitud solicitada.'),
])

p(doc, '1. Conjunto analizado', 'PB Encabezado 1')
p(doc, 'Del inventario de 92 iniciativas de 2026 se seleccionan las 14 donde la lista de espera, la demora o el acceso demorado son objeto o argumento central, más las tres comparecencias de entidades pedidas por el Grupo Popular en las que otros grupos plantearon esperas. El resto de menciones a «lista(s) de espera» en el corpus (28 secciones en total) son tangenciales y quedan fuera, declarado.')
tabla(doc, 'Tabla 1. Iniciativas núcleo por grupo', ['Grupo', 'Iniciativas', 'Expedientes'],
 [['**Socialista', '5', 'PCOC-686/2026; C-585/2026; PCOC-3495/2026; PCOC-3633/2026; PCOC-2959/2025'],
  ['**Más Madrid', '6', 'PCOC-4741/2025; PCOC-6739/2024; PCOC-827/2026; PCOC-3836/2025; PCOC-1869/2025; PCOC-2296/2026'],
  ['**Vox', '3', 'PCOC-1842/2026; PCOC-2422/2026; PCOC-3055/2026'],
  ['**Popular', '0 preguntas', 'C-128/2026, C-1559/2025 y C-480/2026 (comparecencias de entidades)']],
 [3.2, 2.8, 11.0], nota='Fuente: tematicas-2026-iniciativas.csv y texto literal de los turnos TEI.')

p(doc, '2. Grupo Socialista: infrainversión, medición incompleta y modelo inclinado', 'PB Encabezado 1')
p(doc, 'Causa raíz que intenta demostrar: Madrid espera más porque invierte menos por habitante, rebaja impuestos, no usa la capacidad pública por las tardes y favorece a la gestión privada con la libre elección; y la espera real es mayor que la publicada porque el cálculo excluye a quienes aún no tienen cita.', negrita_prefijo='Tesis. ')
vinetas(doc, [
 ('PCOC-686/2026 (20-04, Moreno Vinués). ', 'De 619.000 personas en lista al llegar Ayuso a 1.023.000 (+65 %); especialista de 34 a 62 días con población +7 %; casos de un año para un ecocardiograma. Gobierno (Quintana): demora quirúrgica 50 días frente a 121 nacionales, 0,8 % con más de seis meses frente a 21,6 %; «no es un relato, son datos». Réplica: 43.000 M€ más del Gobierno central y hasta 5.000 M€ no recaudados por rebajas fiscales.'),
 ('PCOC-3495/2026 (21-09). ', 'Ecografías externalizadas por falta de equipos y radiólogos: La Paz de 26 ecógrafos a 23 y 12 de Octubre de 26 a 18; sin cita asignada, de 2.900 a 29.000; espera real de pruebas 278.000 frente a 184.000 publicados. Gobierno: 654.783 ecografías hasta agosto, 7,2 % por medios ajenos; demora de técnicas 51,23 días.'),
 ('PCOC-3633/2026 (05-10, Morales Porro). ', 'Cervicam en caída (cribadas de 4.935 a 1.432 al mes), ginecología de 44.000 a 67.000 mujeres en lista, 19.500 en mamografía estructural. Gobierno da actividad y detección (1.591 cánceres Deprecam) sin concretar profesionales ni presupuesto.'),
 ('PCOC-2959/2025 (16-11, Bonmati García). ', '87.494 reclamaciones en 2025, un tercio por demora; 67.128 «solicitudes» reclasificadas: «cambiar el nombre al termómetro no baja la fiebre». Gobierno confirma 87.494 y el 31 % por demora, con espera de consultas 68 días frente a 102 nacionales.'),
 ('C-585/2026 (04-05). ', 'Libre elección como «terreno de juego muy inclinado en favor de gestión privada»: públicos sin tardes que generan espera y privados pagados por acto extra; pregunta por 71 M€ no facturados a Quirón y Ribera. Gobierno: cápita, balance intercentros auditado, Sermas factura al 100 % y concesionados al 80-90 %; no confirma el documento.'),
])

p(doc, '3. Más Madrid: falta de personal e inversión, inequidad territorial y derivación a medios ajenos', 'PB Encabezado 1')
p(doc, 'Causa raíz que intenta demostrar: la espera nace de plantillas e inversión insuficientes en lo público —con gradiente de clase y territorial— y se resuelve derivando trozos de hospitales a contratos privados en lugar de presupuestar los centros.', negrita_prefijo='Tesis. ')
vinetas(doc, [
 ('PCOC-4741/2025 (16-02, Carmona Osorio). ', 'Radiología de Alcalá externalizada con más de 1.800 pruebas sin informar y brecha territorial de informes en Vallecas. Gobierno: técnicas diagnósticas 187.609 pacientes, demora media 56,44 días, objetivo de 45; «la eficiencia no se mide por dónde se realiza una prueba sino por cuánto tarda el paciente».'),
 ('PCOC-827/2026 (16-03). ', '«Sacar a la venta trozos concretos de hospitales públicos»: radiología, unidad del dolor y resonancias del Infanta Leonor. Gobierno: 98,41 % de imagen en centros propios, colaboración «subsidiaria, puntual y complementaria», sin plan de externalizar servicios clínicos.'),
 ('PCOC-6739/2024 (16-03). ', '1.318 niños en espera de Atención Temprana; intervenir tarde cuesta hasta 20 puntos de cociente intelectual y crea «gradiente de clase». Gobierno: 40 M€ y 7.000 plazas, sin cifra de espera ni evaluación del daño.'),
 ('PCOC-3836/2025 (20-04) y PCOC-1869/2025 (05-10). ', 'Matronas que fuerzan agenda en verano y traumatología del Ramón y Cajal rebajando prioridades por falta de quirófanos (8 frente a 15 necesarios). Gobierno: 13.333 partos y 291.626 consultas de matronas; plantilla del hospital +193 plazas, sin desglose ni respuesta sobre prioridades.'),
 ('PCOC-2296/2026 (19-10). ', 'Reproducción asistida sin listas transparentes y barrera económica de acceso. Gobierno enumera medidas sin ninguna cifra de espera, demora o plantilla.'),
])

p(doc, '4. Vox: demanda añadida sin financiación y sobrecarga no medida', 'PB Encabezado 1')
p(doc, 'Causa raíz que intenta demostrar: la espera crece porque entra más demanda —crecimiento de población, en su relato mayoritariamente extranjera, y ampliación de cobertura por el RD 180/2026— sin financiación estatal equivalente, sostenida por médicos sobrecargados cuya carga ni siquiera se mide.', negrita_prefijo='Tesis. ')
vinetas(doc, [
 ('PCOC-1842/2026 (20-04, Barrero Alba). ', 'El decreto suprime requisitos y traerá «más presión asistencial… más listas de espera»; pide estimación de tarjetas e impacto. Gobierno: cumple el decreto, alega por el padrón y anuncia circuitos y control documental, sin estimar impacto ni responder si exigirá financiación.'),
 ('PCOC-3055/2026 (19-10). ', '387.000 residentes más en cuatro años, 94 % de nacionalidad extranjera según INE citado; «no se pueden fabricar médicos por decreto». Gobierno: planificación por necesidades, 7,19 millones de habitantes, sin cuantificar impacto por origen.'),
 ('PCOC-2422/2026 (01-06). ', '¿Cuántos pacientes por médico y día, bajas sin cubrir, peonadas? «El sistema puede aparentar que funciona si está sostenido por la sobrecarga». Gobierno: la sobrecarga «no constituye una magnitud que pueda medirse directamente», sin valores ni umbral de actuación.'),
])

p(doc, '5. Grupo Popular y Gobierno: sin pregunta propia; demora a la baja y liderazgo nacional', 'PB Encabezado 1')
p(doc, 'El Popular no trae ninguna iniciativa sobre listas de espera en 2026. En sus tres comparecencias de entidades (FEDER, obesidad, cardiopatías congénitas) interviene en último lugar, tras las menciones de la oposición, y no pronuncia «listas de espera» ni una vez: pone en valor resultados comparados (obesidad 10 % frente a 15 % nacional), CSUR y área única, y desplaza la solución al paraguas nacional, la prevención o la humanización.', negrita_prefijo='Popular. ')
p(doc, 'El Gobierno, respondiendo sobre todo Almudena Quintana Morgado, sostiene una única línea: demora media oficial a la baja (técnicas diagnósticas 56,44 días en enero y 51,23 en junio; quirúrgica en torno a 50 frente a 121-122 nacionales), gestión en red y uso subsidiario de medios ajenos (98,41 % de imagen en centros propios; 7,2 % de ecografías externas). No da la cifra pedida en Atención Temprana, reproducción asistida, citas forzadas, desglose de plazas ni impacto del decreto.', negrita_prefijo='Gobierno. ')

p(doc, '6. Cruce: dónde chocan las causas raíz', 'PB Encabezado 1')
tabla(doc, 'Tabla 2. Causa raíz atribuida y prueba que cada grupo pone sobre la mesa',
 ['Grupo', 'Causa raíz', 'Prueba emblemática', 'Respuesta que recibe'],
 [['**Socialista', 'Infrainversión y medición incompleta; modelo inclinado a lo privado', '619.000 → 1.023.000 en lista; 29.000 ecografías sin cita', 'Demora quirúrgica 50 vs 121 días nacionales'],
  ['**Más Madrid', 'Plantillas e inversión insuficientes; inequidad y derivación privada', '1.318 niños en Atención Temprana; 1.800 pruebas sin informar', '187.609 pacientes, 56,44 días; 98,41 % en centros propios'],
  ['**Vox', 'Demanda añadida (población y cobertura) sin financiación; sobrecarga', '387.000 residentes más; decreto 180/2026', 'Planificación por necesidades; sobrecarga no medible directamente'],
  ['**Popular/Gobierno', 'Gestión en red eficaz; problema de escala nacional', 'Obesidad 10 % vs 15 %; 0,8 % >6 meses vs 21,6 %', '—']],
 [2.6, 5.2, 5.0, 4.2], nota='Interpretación política explícita a partir de los turnos literales; cifras atribuidas, sin verificación externa.')
p(doc, 'El choque central no es solo de magnitud sino de denominador: la oposición cuenta personas esperando —incluidas las sin cita, las reclasificadas como solicitudes y las de prioridad rebajada— y el Gobierno cuenta demora media de quienes ya están dentro del circuito, comparada con España. Vox desplaza el denominador a la demanda entrante. Por eso las tres causas raíz pueden sostenerse a la vez en sesión sin refutarse: cada grupo elige la magnitud que su causa predice.')

p(doc, '7. Metodología y límites', 'PB Encabezado 1')
vinetas(doc, [
 'Corpus TEI ParlaMint de 13 sesiones de 2026 (Diario 672 fuera, declarado; sin sesión en diciembre) e inventario tematicas-2026-iniciativas.csv de 92 iniciativas.',
 'Selección núcleo por objeto o argumento central de espera/demora; menciones tangenciales en otras 14 secciones excluidas y declarado el criterio.',
 'Cifras y citas atribuidas a quien las pronunció en sesión; no verificadas contra fuentes externas en este informe.',
 'Datos ParlaMint por defecto; la atribución de causa raíz es interpretación política explícita del análisis, no capa del corpus. Skill analisis_intervencion_parlamentaria intacta.',
])
doc.save(f'{BASE}/informe-listas-espera-sanidad-2026.docx')
rows = [
 ('2026-04-20','757','PCOC-686/2026','Socialista','Infrainversión y medición incompleta'),
 ('2026-05-04','765','C-585/2026','Socialista','Modelo inclinado a gestión privada'),
 ('2026-09-21','833','PCOC-3495/2026','Socialista','Falta de equipos; sin cita invisibles'),
 ('2026-10-05','842','PCOC-3633/2026','Socialista','Cribados sin profesionales ni presupuesto'),
 ('2026-11-16','889','PCOC-2959/2025','Socialista','Demora y reclasificación estadística'),
 ('2026-02-16','691','PCOC-4741/2025','Más Madrid','Externalización e inequidad territorial'),
 ('2026-03-16','725','PCOC-6739/2024','Más Madrid','Inversión insuficiente; gradiente de clase'),
 ('2026-03-16','725','PCOC-827/2026','Más Madrid','Derivación de servicios a medios ajenos'),
 ('2026-04-20','757','PCOC-3836/2025','Más Madrid','Plantillas insuficientes (matronas)'),
 ('2026-10-05','842','PCOC-1869/2025','Más Madrid','Plantillas insuficientes; prioridades rebajadas'),
 ('2026-10-19','861','PCOC-2296/2026','Más Madrid','Barrera económica; listas opacas'),
 ('2026-04-20','757','PCOC-1842/2026','Vox','Ampliación de cobertura sin financiación'),
 ('2026-06-01','795','PCOC-2422/2026','Vox','Sobrecarga médica no medida'),
 ('2026-10-19','861','PCOC-3055/2026','Vox','Crecimiento de población sin capacidad'),
]
with open(f'{BASE}/listas-espera-2026-iniciativas.csv','w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['fecha','diario','expediente','grupo','causa_raiz_atribuida']); w.writerows(rows)
print('ok', len(rows))
