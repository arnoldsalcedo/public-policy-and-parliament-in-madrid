#!/usr/bin/env python3
"""Informe Comisión de Sanidad, XIII Legislatura (2023-2026).
Corpus TEI ParlaMint cerrado: 49/50 sesiones; Diario 672 fuera, declarado.
Temáticas por reglas sobre el objeto literal de cada iniciativa (extiende
analisis_tematicas_2026.py a toda la legislatura); radar por grupo en
porcentaje de las iniciativas de cada grupo. Citas literales seleccionadas
con página impresa verificada en el PDF oficial del Diario.
Genera CSV, PNG del radar y DOCX con identidad visual canónica.
"""
import sys, glob, re, csv, collections, unicodedata, math
sys.path.insert(0, '/home/hatch/workspace/custom-skills/analisis_intervencion_parlamentaria/plantillas/visuales')
from lxml import etree
from docx import Document
from generar_plantillas import sistema, cabecera, metadatos, caja_mensajes, tabla, p, vinetas, insertar_grafica

BASE = '/home/hatch/workspace/repos/public-policy-and-parliament-in-madrid/ejemplo-tei'
NS = {'t': 'http://www.tei-c.org/ns/1.0'}
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')

TEMAS = [
 ("IVE y salud reproductiva", ["interrupcion voluntaria del embarazo","interrupciones voluntarias del embarazo","ive","anticoncepcion","reproduccion asistida","post-aborto","clinicas acreditadas","aborto","derechos sexuales","salud sexual","gineco-obstetrica","sexualidad en igualdad"]),
 ("Objeción y ayuda para morir", ["objecion","objetores","ayuda para morir","eutanasia"]),
 ("Personal sanitario", ["recursos humanos","profesionales de la salud","hora de guardia","horas de guardia","guardias medicas","formacion mir","desiertos medicos","categoria profesional","tecnicos en emergencia","tecnicas en cuidados","plantillas","comite de medicos en huelga","sobrecarg","esterilizacion","oferta publica de empleo","ofertas publicas de empleo","profesionales sanitarios","falta de medicos","falta de equipos","fidelizar","residentes de formacion","formacion sanitaria especializada","agresiones en su puesto","rotacion de profesionales","facultativos","medicos y facultativos no fijos","abandono del ejercicio de la medicina","condiciones laborales del personal","equiparacion de condiciones laborales"]),
 ("Externalización y conciertos", ["externaliz","concierto","contratos menores","concesion","quiron","oximesa","contratacion de servicios","licitador","ecografias externalizadas","laboratorio","servicios no clinicos","servicios clinicos","modelos de gestion","hospitales privados","derivacion de pacientes"]),
 ("Prevención y salud pública", ["prevencion","transmision vectorial","deteccion precoz","obesidad","impacto sobre la salud","salud publica","tabaquismo","vacunal","vacunacion","screening","cribado","determinantes sociales","microplasticos","carga turistica","emisiones en los procedimientos","adiccion","drogodependencia","consumo de drogas","infecciones de transmision sexual","reticencia"]),
 ("Enfermedades y colectivos", ["enfermedades raras","sindrome","cardiopatias","diabetes","geriatrica","pediatrica","pobreza","exclusion social","coordinacion socio-sanitaria","personas que viven","alzheimer","pluripatologias","pacientes cronicos","pacientes oncologicos","oncologica","personas trans","disforia de genero","personas migrantes","personas mayores","residencias","medicamentos huerfanos","salud bucodental","mutacion del gen","oxigenoterapia","dependientes","cancer"]),
 ("Atención Primaria e infraestructuras", ["atencion primaria","centro de salud","centros de salud","infraestructuras","longitudinalidad","punto de atencion continuada","obras","ampliacion de infraestructuras","consultorio","zendal","hospital militar","camas de agudos","camas funcionantes","atencion medica en primaria","pequenos municipios","ambito rural","centro publico especializado","cocinas hospitalarias","matronas"]),
 ("Acceso, listas y urgencias", ["listas de espera","lista de espera","pruebas de imagen","urgencias","summa","tiempos de respuesta","consulta telefonica","acceso a","medicamentos extranjeros","reintegro de gastos","reclamaciones","libre eleccion","transporte sanitario","tiempos de espera","traslado de pacientes","centros diagnosticos","atencion urgente","asistencia sanitaria urgente"]),
 ("Salud mental y paliativos", ["salud mental","cuidados paliativos","paliativ","trastornos mentales","suicidio","conductas suicidas","sujeciones fisicas"]),
 ("Financiación y gestión", ["financiacion","sostenibilidad","facturacion","modificacion de credito","poblacion creciente","crecimiento de la poblacion","rd 180/2026","tasas mas elevad","precios de concierto","juridic","derecho sanitario","sexo de los pacientes","nueva regulacion","atencion sanitaria durante","adecuado la utilizacion","hospitalizacion","presupuestos","ejecucion presupuestaria","cuenta general","politica fiscal","investigacion biomedica","seguridad del paciente","calidad de la asistencia","planes y medidas que se van a poner en marcha","balance de su gestión","balance de su gestion","inteligencia artificial","consentimiento informado","equidad en materia de atencion sanitaria","desigualdades sociales en salud","acompanamiento de familiares","actividad que desarrollan"]),
]
GRUPOS = {'Grupo Parlamentario Popular':'Popular','Grupo Parlamentario Más Madrid':'Más Madrid',
          'Grupo Parlamentario Socialista':'Socialista','Grupo Parlamentario Vox en Madrid':'Vox'}
ORDEN = ['Más Madrid','Socialista','Vox','Popular']
def tema_de(objeto):
    o = norm(objeto)
    for tema, claves in TEMAS:
        if any(c in o for c in claves): return tema
    return "Otros"

root = etree.parse(f'{BASE}/ParlaMint-ES-MAD.xml').getroot()
orgs = {o.get('{http://www.w3.org/XML/1998/namespace}id'): o.findtext('t:orgName', namespaces=NS)
        for o in root.findall('.//t:listOrg/t:org', NS)}
personas = {}
for per in root.findall('.//t:listPerson/t:person', NS):
    pid = per.get('{http://www.w3.org/XML/1998/namespace}id')
    nombre = ' '.join(' '.join(per.find('t:persName', NS).itertext()).split()).replace('— ','') if per.find('t:persName', NS) is not None else pid
    grupo = None
    for a in per.findall('t:affiliation', NS):
        ref = (a.get('ref') or '').lstrip('#')
        if ref.startswith('grupo-'): grupo = GRUPOS.get(orgs.get(ref,''), orgs.get(ref))
    personas[pid] = {'nombre': nombre, 'grupo': grupo,
                     'cargo': per.findtext('t:occupation', default='', namespaces=NS)}

iniciativas = []; palabras = collections.Counter(); turnos = collections.Counter()
comparecientes = collections.Counter(); sesiones = 0
for f in sorted(glob.glob(f'{BASE}/comision-sanidad/*/diario-*-comision-sanidad.xml')):
    if '-en' in f or '.ana' in f: continue
    sesiones += 1
    m = re.search(r'diario-(\d+)-(\d{4})-(\d{2})-(\d{2})', f)
    diario, fecha = m.group(1), f"{m.group(2)}-{m.group(3)}-{m.group(4)}"
    r = etree.parse(f).getroot()
    for d in r.findall('.//t:div[@type="debateSection"]', NS):
        head = ' '.join(d.findtext('t:head', default='', namespaces=NS).split())
        if head.startswith(('Apertura','Ruegos')): continue
        exp = re.search(r'([A-Z]+-\d+/\d+)', head)
        grupo = min(((head.find(k), v) for k, v in GRUPOS.items() if k in head), default=(0, None))[1]
        mo = re.search(r'con el siguiente objeto:?\s*(.*?)(?:Comparece|Es la pregunta|Es la Pregunta|Pregunta de contestación|$)', head)
        objeto = (mo.group(1) if mo else head).strip()
        guests = []; primer_regular = None
        for u in d.findall('t:u', NS):
            who = (u.get('who') or '').lstrip('#'); ana = u.get('ana') or ''
            texto = ' '.join(''.join(s.itertext()) for s in u.findall('t:seg', NS))
            n = len(texto.split()); per = personas.get(who, {})
            if '#chair' in ana: actor = 'Presidencia'
            elif '#guest' in ana:
                actor = 'Compareciente/Gobierno'
                if per.get('nombre') and per['nombre'] not in guests: guests.append(per['nombre'])
            else:
                actor = per.get('grupo') or 'Entidad externa'
                if primer_regular is None and per.get('grupo'): primer_regular = per['grupo']
            palabras[actor] += n; turnos[actor] += 1
        if grupo is None: grupo = primer_regular or ('Más Madrid' if 'Figuera' in head else None)  # Diego Figuera Álvarez, Más Madrid
        for g in guests: comparecientes[g] += 1
        iniciativas.append({'fecha': fecha, 'diario': diario,
                            'expediente': exp.group(1) if exp else '',
                            'grupo': grupo or '', 'tema': tema_de(objeto),
                            'objeto': objeto[:220], 'comparecientes': '; '.join(guests)})

with open(f'{BASE}/tematicas-legislatura-iniciativas.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(iniciativas[0])); w.writeheader(); w.writerows(iniciativas)

por_grupo = collections.Counter(i['grupo'] for i in iniciativas)
por_tema = collections.Counter(i['tema'] for i in iniciativas)
gt = collections.Counter((i['grupo'], i['tema']) for i in iniciativas)
ano_grupo = collections.Counter((i['fecha'][:4], i['grupo']) for i in iniciativas)
ano_tema = collections.Counter((i['fecha'][:4], i['tema']) for i in iniciativas)
print('sesiones', sesiones, 'iniciativas', len(iniciativas))
print('por_grupo', dict(por_grupo)); print('por_tema', dict(por_tema.most_common()))
print('palabras', dict(palabras)); print('turnos', dict(turnos))
print('comparecientes', comparecientes.most_common(6))
for g in ORDEN:
    print(g, [(t, gt[(g,t)]) for t,_ in TEMAS], 'Otros', gt[(g,'Otros')])
for a in ['2023','2024','2025','2026']:
    print(a, {g: ano_grupo[(a,g)] for g in ORDEN}, ano_tema.most_common(0),
          sorted([(t, ano_tema[(a,t)]) for t,_ in TEMAS], key=lambda x:-x[1])[:4])

# --- Radar (telaraña): % de iniciativas de cada grupo por tema ---
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ejes = [t for t, _ in TEMAS]
ang = [n / len(ejes) * 2 * math.pi for n in range(len(ejes))]
colores = {'Más Madrid':'#1D5C99','Socialista':'#C0392B','Vox':'#2E7D32','Popular':'#7FB3D5'}
fig, ax = plt.subplots(figsize=(9.5, 7.2), dpi=200, subplot_kw=dict(polar=True))
for g in ORDEN:
    vals = [100 * gt[(g,t)] / por_grupo[g] for t in ejes]
    ax.plot(ang + ang[:1], vals + vals[:1], label=f"{g} (n={por_grupo[g]})",
            color=colores[g], linewidth=2)
    ax.fill(ang + ang[:1], vals + vals[:1], color=colores[g], alpha=0.08)
ax.set_xticks(ang)
ax.set_xticklabels([t.replace(' y ', ' y\n').replace(', ', ',\n') for t in ejes], fontsize=8.5)
ax.set_ylim(0, 45); ax.set_yticks([10, 20, 30, 40]); ax.set_yticklabels(['10 %','20 %','30 %','40 %'], fontsize=8)
ax.set_title('Cada grupo trae una agenda distinta: peso de cada tema\n'
             'en las iniciativas que firma (XIII Legislatura)',
             fontsize=12, fontweight='bold', color='#1B3A5C', loc='left', pad=28)
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.07), ncol=4, frameon=False, fontsize=9)
fig.tight_layout()
fig.savefig(f'{BASE}/radar-tematicas-grupo-legislatura.png', bbox_inches='tight')
plt.close(fig)

def num(n): return f"{n:,}".replace(',', '.')
doc = Document()
sistema(doc, 'Comisión de Sanidad · XIII Legislatura', 'Comisión de Sanidad de la XIII Legislatura')
cabecera(doc, 'Análisis parlamentario · Corpus TEI ParlaMint',
         'La Comisión de Sanidad en la XIII Legislatura',
         'Quién trae qué, qué causa raíz defiende cada grupo y qué valores invoca: '
         f'{len(iniciativas)} iniciativas en {sesiones} sesiones codificadas (2023-2026), '
         'con interpretación política y citas literales.')
metadatos(doc, [
    ('Corpus', f'{sesiones} sesiones TEI ParlaMint, sep 2023-nov 2026'),
    ('Denominador', '50 sesiones; Diario 672 (02-02-2026) fuera, declarado'),
    ('Iniciativas', f"{len(iniciativas)} (PCOC, comparecencias y PNL)"),
    ('Turnos en iniciativas', f"{num(sum(turnos.values()))} turnos; {num(sum(palabras.values()))} palabras"),
    ('Alcance', 'Temáticas: legislatura. Listas de espera y valores: 2026, declarado'),
    ('Fecha', '29-12-2026'),
])
caja_mensajes(doc, 'Síntesis', [
    'La agenda la pone la oposición durante toda la legislatura: Más Madrid, Socialista y Vox firman '
    f"{num(len(iniciativas)-por_grupo['Popular'])} de {len(iniciativas)} iniciativas; el Popular, que sostiene al Gobierno, "
    f"solo {por_grupo['Popular']}, casi todas comparecencias de entidades, y ninguna pregunta de control al Gobierno.",
    'El tema dominante de la legislatura es Atención Primaria e infraestructuras (74 iniciativas), seguido de '
    'personal sanitario (45) y acceso y listas de espera (44); pero cada grupo tiene una firma: el Socialista '
    'concentra lo reproductivo, Vox la Atención Primaria territorial y la objeción de conciencia, Más Madrid '
    'prevención, acceso y Atención Primaria a partes iguales.',
    'En listas de espera chocan denominadores: la oposición cuenta personas esperando y atribuye la causa a '
    'infrafinanciación, plantillas y derivación a lo privado; Vox, a demanda añadida sin financiación; el Gobierno '
    'responde con demora media a la baja y liderazgo nacional.',
    'En valores (2026), Más Madrid denuncia daño y engaño; el Socialista invoca cuidado y libertad; Vox, santidad '
    'y libertad; el PP/Gobierno se presenta como cuidado y cumplimiento, casi sin reconocer daño.',
])

p(doc, '1. Quién trae qué: la agenda de la legislatura', 'PB Encabezado 1')
p(doc, 'La Comisión de Sanidad funciona como instrumento de control de la oposición. '
       f"De las {len(iniciativas)} iniciativas de la legislatura, Más Madrid firma {por_grupo['Más Madrid']}, "
       f"el Socialista {por_grupo['Socialista']} y Vox {por_grupo['Vox']}; el Grupo Popular solo {por_grupo['Popular']}. "
       'El Gobierno no pregunta: responde, sobre todo por boca de la directora general Asistencial, '
       'Almudena Quintana Morgado, la compareciente más frecuente de la legislatura.')
filas = [[f"**{t}**"] + [str(gt[(g,t)]) for g in ORDEN] + [str(por_tema[t])] for t,_ in TEMAS]
filas.append(['**Otros**'] + [str(gt[(g,'Otros')]) for g in ORDEN] + [str(por_tema['Otros'])])
filas.append(['**Total**'] + [str(por_grupo[g]) for g in ORDEN] + [str(len(iniciativas))])
tabla(doc, 'Tabla 1. Iniciativas por tema y grupo proponente, XIII Legislatura',
      ['Tema'] + ORDEN + ['Total'], filas, [6.2, 2.4, 2.4, 2.0, 2.0, 2.0],
      'Fuente: corpus TEI ParlaMint (49 sesiones). Tema asignado por reglas sobre el objeto literal; véase metodología.')
insertar_grafica(doc, f'{BASE}/radar-tematicas-grupo-legislatura.png',
                 'Figura 1. Diagrama de telaraña: peso de cada tema en la agenda de cada grupo',
                 'Porcentaje de las iniciativas firmadas por cada grupo. El Popular firma pocas iniciativas, '
                 'casi todas comparecencias de entidades: su polígono es el menos estable.')
filas = [[f"**{a}**"] + [str(ano_grupo[(a,g)]) for g in ORDEN] +
         [str(sum(ano_grupo[(a,g)] for g in ORDEN))] for a in ['2023','2024','2025','2026']]
tabla(doc, 'Tabla 2. Iniciativas por año y grupo', ['Año'] + ORDEN + ['Total'], filas,
      [3.0, 3.0, 3.0, 2.5, 2.5, 3.0],
      '2023 desde la constitución de la legislatura (13-06-2023); 2026 sin el Diario 672. '
      'La oposición mantiene el volumen los cuatro años; el Popular nunca pasa de comparecencias.')

p(doc, '2. La firma temática de cada grupo', 'PB Encabezado 1')
p(doc, 'Más Madrid reparte su agenda entre prevención y salud pública, Atención Primaria y acceso y listas '
       '(20 iniciativas cada bloque), con personal y externalización detrás: '
       'es el grupo del sistema público como capacidad instalada —plantillas, centros, derivaciones— y el que más '
       'habla en comisión. Su tesis de fondo: la espera y el deterioro nacen de inversión y plantillas insuficientes '
       'y se resuelven derivando actividad a contratos privados.',
  negrita_prefijo='Más Madrid. ')
p(doc, '«las listas de espera en la Comunidad de Madrid no son un problema para la consejería, son un objetivo. '
       'Sin listas de espera, no tienen desvío de pacientes al grupo Quirón» '
       '(Marta Carmona Osorio, Diario 513, 19-05-2025, p. 23392).', 'PB Cita literal')
p(doc, '«se genera un gradiente de clase en los resultados y en el desarrollo» '
       '(Marta Carmona Osorio, sobre Atención Temprana, Diario 725, 16-03-2026, p. 33055).', 'PB Cita literal')
p(doc, 'El Socialista concentra el bloque reproductivo —IVE, anticoncepción, matronas— y el de financiación: '
       'su causa raíz es la infrafinanciación por rebaja fiscal y un modelo de libre elección inclinado a la gestión '
       'privada, con medición incompleta de la espera real.',
  negrita_prefijo='Socialista. ')
p(doc, '«¡no es austeridad!, ¡es infrafinanciación crónica del sistema!, porque ustedes no quieren perdonar ni un '
       'impuesto a las rentas más pudientes de Madrid» (Carlos Moreno Vinués, Diario 124, 05-02-2024, p. 5739).',
  'PB Cita literal')
p(doc, '«han diseñado, señorías del PP, un terreno de juego muy inclinado en favor de gestión privada» '
       '(Carlos Moreno Vinués, Diario 765, 04-05-2026, p. 34971).', 'PB Cita literal')
p(doc, 'Vox firma sobre todo Atención Primaria territorial —consultorios y zonas básicas, 28 iniciativas— y la '
       'objeción de conciencia y la ayuda para morir (5 de 7), y desplaza el debate de capacidad a demanda: '
       'crecimiento de población y ampliación de cobertura sin financiación equivalente, con la prioridad nacional '
       'como criterio de acceso.',
  negrita_prefijo='Vox. ')
p(doc, '«Proponemos que la Comunidad de Madrid aplique el concepto de prioridad nacional en la Atención Primaria» '
       '(Ana María Cuartero Lorenzo, Diario 561, 15-09-2025, p. 28572).', 'PB Cita literal')
p(doc, '«no se pueden fabricar médicos por decreto; ningún sistema sanitario tiene una capacidad infinita» '
       '(Raquel Barrero Alba, Diario 861, 19-10-2026, p. 39723).', 'PB Cita literal')
p(doc, 'El Popular apenas propone: pone en valor resultados y entidades. El Gobierno responde con demora media, '
       'gestión en red y uso subsidiario de medios ajenos, y presenta la colaboración público-privada como '
       'eficiencia medida en tiempo de acceso, no en titularidad.',
  negrita_prefijo='Popular y Gobierno. ')
p(doc, '«La eficiencia no se mide por dónde se realiza una prueba sino por cuánto tarda el paciente en acceder a ella» '
       '(Almudena Quintana Morgado, directora general Asistencial, Diario 691, 16-02-2026, p. 31730).',
  'PB Cita literal')
p(doc, '«presenta los mejores resultados en lista de espera del conjunto del Sistema Nacional de Salud, '
       'no es un relato, son datos» (Almudena Quintana Morgado, Diario 757, 20-04-2026, p. 34538).',
  'PB Cita literal')
p(doc, '«La objeción de conciencia es la expresión más íntima y sagrada de la libertad ideológica y religiosa» '
       '(María Inmaculada Pérez Bordejé, Grupo Popular, Diario 842, 05-10-2026, p. 38925).', 'PB Cita literal')

p(doc, '3. Cuánto se habla y quién responde', 'PB Encabezado 1')
orden_actor = ['Compareciente/Gobierno','Más Madrid','Socialista','Vox','Popular','Presidencia','Entidad externa']
filas = [[f"**{a}**", num(turnos[a]), num(palabras[a])] for a in orden_actor if turnos[a]]
tabla(doc, 'Tabla 3. Turnos y palabras por actor, legislatura', ['Actor','Turnos','Palabras'],
      filas, [7.0, 5.0, 5.0],
      'Palabras sobre el texto literal de los turnos TEI. Compareciente/Gobierno: cargos que responden; '
      'entidad externa: comparecencias del artículo 211.')
filas = [[f"**{n}**", str(c)] for n, c in comparecientes.most_common(6)]
tabla(doc, 'Tabla 4. Comparecientes que más responden (iniciativas)', ['Compareciente','Iniciativas'],
      filas, [12.0, 5.0], 'Conteo por iniciativa en la que la persona interviene como compareciente.')

p(doc, '4. Listas de espera: la causa raíz en disputa (2026)', 'PB Encabezado 1')
p(doc, 'El análisis detallado de 2026 (14 iniciativas núcleo: Más Madrid 6, Socialista 5, Vox 3, Popular ninguna) '
       'muestra que no chocan solo magnitudes, chocan denominadores. La oposición cuenta personas esperando —'
       'incluidas las sin cita y las reclasificadas como «solicitudes»—; el Gobierno cuenta la demora media de '
       'quienes ya están en el circuito, comparada con España; Vox desplaza el denominador a la demanda entrante. '
       'Por eso las tres series pueden ser ciertas a la vez y no refutarse.')
p(doc, '«la situación de las listas de espera de pruebas diagnósticas y terapéuticas de la Comunidad de Madrid '
       'ni se niega ni se maquilla, se gestiona con responsabilidad» '
       '(Almudena Quintana Morgado, Diario 513, 19-05-2025, p. 23392).', 'PB Cita literal')
p(doc, 'Detalle completo en informe-listas-espera-sanidad-2026.pdf, con expedientes y cifras atribuidas.')

p(doc, '5. Valores que invoca cada grupo (2026)', 'PB Encabezado 1')
p(doc, 'Con la escala de seis fundamentos —cuidado/daño, equidad/engaño, libertad/opresión, lealtad/traición, '
       'autoridad/subversión y santidad/degradación— codificada frase a frase en 2026, Más Madrid es el grupo que '
       'más denuncia daño y engaño; el Socialista invoca cuidado y libertad, en buena parte por el debate de '
       'objeción de conciencia; Vox presenta el perfil más moralizante, con santidad y libertad en cabeza; el '
       'Popular afirma valores con denuncia mínima; y el PP/Gobierno se presenta como cuidado y cumplimiento, casi '
       'sin reconocer daño ni engaño. Detalle y CSV auditable en informe-valores-grupo-sanidad-2026.pdf.')

p(doc, '6. Interpretación política', 'PB Encabezado 1')
vinetas(doc, [
    ('Control sin legislación. ', 'La comisión es casi solo preguntas y comparecencias: la oposición pone la agenda '
     'y el Gobierno pone el denominador. Quien define qué se cuenta —personas, demora media o demanda— gana el '
     'titular sin refutar al otro.'),
    ('Dos oposiciones de sistema y una de demanda. ', 'Más Madrid y el Socialista discuten capacidad, financiación '
     'y titularidad; Vox discute quién entra. El Popular no necesita agenda propia: le basta responder y exhibir '
     'entidades.'),
    ('La externalización como eje transversal. ', 'Aparece como tema propio y como explicación de listas, '
     'radiología y libre elección: es el punto donde la causa raíz de Más Madrid y del Socialista converge y donde '
     'el Gobierno responde con eficiencia de acceso.'),
    ('Lo reproductivo como identidad. ', 'IVE, objeción y ayuda para morir ocupan una fracción desproporcionada '
     'del tiempo frente a su peso asistencial: ordenan valores e identidad de cada grupo más que capacidad del sistema.'),
])

p(doc, '7. Metodología y límites', 'PB Encabezado 1')
vinetas(doc, [
    f'Corpus: {sesiones} de 50 sesiones de la Comisión de Sanidad de la XIII Legislatura codificadas en TEI válido '
    'contra ParlaMint-TEI.rng, con registro de personas en la raíz teiCorpus. Fuera, declarado: Diario 672 '
    '(02-02-2026), adjunto de mediateca 404; sin sesión de Sanidad en diciembre de 2026.',
    'Cada iniciativa es un debateSection; grupo proponente = primer grupo citado en el encabezado (si no consta, '
    'primer orador regular). Tema por reglas ordenadas de palabras clave sobre el objeto literal, primera '
    f"coincidencia gana; {por_tema['Otros']} iniciativas quedan en «Otros». CSV completo: "
    'tematicas-legislatura-iniciativas.csv.',
    'Alcance declarado: temáticas, agenda y volumen cubren la legislatura; listas de espera y valores reutilizan '
    'los análisis de 2026 sin extenderlos, porque su codificación fina aún no se ha aplicado a 2023-2025.',
    'Citas literales del texto TEI, con página impresa verificada en el PDF oficial del Diario. Cifras citadas '
    'atribuidas a quien las pronunció, sin verificación externa en este informe.',
    'Datos ParlaMint por defecto; temas, causa raíz y valores son capa de análisis propia, no del corpus. '
    'Skill analisis_intervencion_parlamentaria intacta. Script: metodologia/scripts/analisis_legislatura_sanidad.py.',
])
doc.save(f'{BASE}/informe-comision-sanidad-legislatura.docx')
print('docx ok')
