#!/usr/bin/env python3
"""Análisis de temáticas según grupo parlamentario, Comisión de Sanidad 2026.
Fuente: corpus TEI ParlaMint en ejemplo-tei/ (13 sesiones; Diario 672 fuera).
Clasificación temática por reglas de palabras clave sobre el objeto literal de
cada iniciativa en el encabezado (head) de su debateSection; reglas ordenadas,
primera coincidencia gana. Genera CSV de iniciativas y JSON de conteos."""
import glob, json, re, csv, collections, unicodedata
from lxml import etree
NS={'t':'http://www.tei-c.org/ns/1.0'}
BASE='/home/hatch/workspace/repos/public-policy-and-parliament-in-madrid/ejemplo-tei'
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
# (tema, palabras clave sobre objeto normalizado) — orden = prioridad
TEMAS=[
 ("IVE, anticoncepción y salud reproductiva", ["interrupcion voluntaria del embarazo","interrupciones voluntarias del embarazo","ive","anticoncepcion","reproduccion asistida","matronas","post-aborto","clinicas acreditadas"]),
 ("Objeción de conciencia y ayuda para morir", ["objecion","objetores","ayuda para morir","eutanasia"]),
 ("Personal sanitario y condiciones laborales", ["recursos humanos","profesionales de la salud","hora de guardia","horas de guardia","guardias medicas","formacion mir","desiertos medicos","matronas","categoria profesional","tecnicos en emergencia","tecnicas en cuidados","plantillas","condiciones labores","comite de medicos en huelga","sobrecarg","confidencialidad para el perso","esterilizacion"]),
 ("Externalización, conciertos y contratación", ["externaliz","concierto","contratos menores","concesion","quiron","oximesa","contratacion de servicios","licitador","ecografias externalizadas","laboratorio","servicios no clinicos","servicios clinicos"]),
 ("Prevención y salud pública", ["prevencion","transmision vectorial","deteccion precoz","cancer","obesidad","impacto sobre la salud","salud publica"]),
 ("Enfermedades y colectivos específicos", ["enfermedades raras","sindrome","cardiopatias","diabetes","geriatrica","pediatrica","pobreza","exclusion social","coordinacion socio-sanitaria","personas que viven"]),
 ("Atención Primaria e infraestructuras", ["atencion primaria","centro de salud","centros de salud","infraestructuras","longitudinalidad","punto de atencion continuada","obras","ampliacion de infraestructuras"]),
 ("Acceso, listas de espera, pruebas y urgencias", ["listas de espera","pruebas de imagen","urgencias","summa","tiempos de respuesta","consulta telefonica","acceso a","medicamentos extranjeros","reintegro de gastos","reclamaciones","libre eleccion"]),
 ("Salud mental y cuidados paliativos", ["salud mental","cuidados paliativos","paliativ","trastornos mentales"]),
 ("Financiación, gestión y sostenibilidad", ["financiacion","sostenibilidad","facturacion","modificacion de credito","poblacion creciente","crecimiento de la poblacion","rd 180/2026","tasas mas elevad","precios de concierto","juridic","derecho sanitario","sexo de los pacientes","nueva regulacion","atencion sanitaria durante","adecuado la utilizacion","hospitalizacion"]),
]
GRUPOS={'Grupo Parlamentario Popular':'Popular','Grupo Parlamentario Más Madrid':'Más Madrid','Grupo Parlamentario Socialista':'Socialista','Grupo Parlamentario Vox en Madrid':'Vox'}
def tema_de(objeto):
    o=norm(objeto)
    for tema,claves in TEMAS:
        if any(c in o for c in claves): return tema
    return "Otros / gestión general"
# registro personas
root=etree.parse(f'{BASE}/ParlaMint-ES-MAD.xml').getroot()
orgs={o.get('{http://www.w3.org/XML/1998/namespace}id'):o.findtext('t:orgName',namespaces=NS) for o in root.findall('.//t:listOrg/t:org',NS)}
personas={}
for p in root.findall('.//t:listPerson/t:person',NS):
    pid=p.get('{http://www.w3.org/XML/1998/namespace}id')
    nombre=' '.join(' '.join(p.find('t:persName',NS).itertext()).split()) if p.find('t:persName',NS) is not None else pid
    grupo=None
    for a in p.findall('t:affiliation',NS):
        ref=(a.get('ref') or '').lstrip('#')
        if ref.startswith('grupo-'): grupo=GRUPOS.get(orgs.get(ref,''),orgs.get(ref))
    personas[pid]={'nombre':nombre,'grupo':grupo,'cargo':p.findtext('t:occupation',default='',namespaces=NS)}
iniciativas=[]; palabras=collections.Counter(); turnos=collections.Counter()
pal_grupo_tema=collections.Counter(); comparecientes=collections.Counter()
for f in sorted(glob.glob(f'{BASE}/comision-sanidad/*/diario-*-comision-sanidad.xml')):
    if '-en' in f or '.ana' in f: continue
    m=re.search(r'diario-(\d+)-(\d{4})-(\d{2})-(\d{2})',f); diario,fecha=m.group(1),f"{m.group(2)}-{m.group(3)}-{m.group(4)}"
    r=etree.parse(f).getroot()
    for d in r.findall('.//t:div[@type="debateSection"]',NS):
        head=' '.join(d.findtext('t:head',default='',namespaces=NS).split())
        if head.startswith(('Apertura','Ruegos')): continue
        exp=re.match(r'([A-Z]+-\d+/\d+)',head)
        grupo=min(((head.find(k),v) for k,v in GRUPOS.items() if k in head),default=(0,None))[1]  # primer grupo citado = proponente
        mo=re.search(r'con el siguiente objeto:?\s*(.*?)(?:Comparece|Es la pregunta|Es la Pregunta|Pregunta de contestación|$)',head)
        objeto=(mo.group(1) if mo else head).strip()
        tema=tema_de(objeto)
        guests=[]
        for u in d.findall('t:u',NS):
            who=(u.get('who') or '').lstrip('#'); ana=u.get('ana') or ''
            texto=' '.join(''.join(s.itertext()) for s in u.findall('t:seg',NS))
            n=len(texto.split())
            per=personas.get(who,{})
            if '#chair' in ana: actor='Presidencia'
            elif '#guest' in ana:
                actor='Compareciente/Gobierno'
                if per.get('nombre') and per['nombre'] not in guests: guests.append(per['nombre'])
            else: actor=per.get('grupo') or 'Compareciente externo (sin grupo)'
            palabras[actor]+=n; turnos[actor]+=1
            if grupo: pal_grupo_tema[(grupo,tema,actor)]+=n
        for g in guests: comparecientes[g]+=1
        iniciativas.append({'fecha':fecha,'diario':diario,'expediente':exp.group(1) if exp else '','grupo':grupo,'tema':tema,'objeto':objeto[:220],'comparecientes':'; '.join(guests)})
with open('/tmp/tematicas-2026-iniciativas.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(iniciativas[0])); w.writeheader(); w.writerows(iniciativas)
resumen={'iniciativas':len(iniciativas),
 'por_grupo':dict(collections.Counter(i['grupo'] for i in iniciativas)),
 'por_tema':dict(collections.Counter(i['tema'] for i in iniciativas)),
 'grupo_tema':{f"{g}|{t}":n for (g,t),n in sorted(collections.Counter((i['grupo'],i['tema']) for i in iniciativas).items())},
 'mes_grupo':{f"{k[0]}|{k[1]}":n for k,n in sorted(collections.Counter((i['fecha'][:7],i['grupo']) for i in iniciativas).items())},
 'mes_tema':{f"{k[0]}|{k[1]}":n for k,n in sorted(collections.Counter((i['fecha'][:7],i['tema']) for i in iniciativas).items())},
 'palabras_actor':dict(palabras),'turnos_actor':dict(turnos),
 'palabras_grupo_tema_actor':{f"{g}|{t}|{a}":n for (g,t,a),n in sorted(pal_grupo_tema.items())},
 'comparecientes':dict(comparecientes.most_common())}
json.dump(resumen,open('/tmp/tematicas-2026.json','w'),ensure_ascii=False,indent=1)
print(json.dumps({k:resumen[k] for k in ('iniciativas','por_grupo','por_tema','palabras_actor','turnos_actor')},ensure_ascii=False,indent=1))
print('OTROS:',[ (i['expediente'],i['grupo'],i['objeto'][:120]) for i in iniciativas if i['tema'].startswith('Otros')])
