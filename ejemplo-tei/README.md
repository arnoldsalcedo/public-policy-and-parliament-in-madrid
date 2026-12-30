# Primer ejemplo TEI Parla-CLARIN

## Estructura de la carpeta (desde 2026-12-30)

Los ficheros de sesión viven en `ejemplo-tei/<organo>/<año>/`, con el
mismo slug de órgano que la base de datos particionada
(`comision-sanidad`, `pleno`, `comision-de-presupuestos-y-hacienda`…):
p. ej. `comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad.xml`
y sus hermanos `-en.xml`, `.ana.xml`, `.conllu`, `.vert`, `-meta.tsv` y
`.registry` en la misma subcarpeta. Motivo: GitHub trunca la lista web
a 1.000 ficheros por carpeta (había 2.139 en plano y omitía 1.139).
En la raíz de `ejemplo-tei/` quedan solo los ficheros no-sesión: raíz
`ParlaMint-ES-MAD.xml` (XInclude relativos `<organo>/<año>/…`),
esquemas RNG, scripts, informes, CSV de codificación y documentos de
sesiones de Sanidad. Las tandas nuevas se integran ya en esta
estructura con `metodologia/scripts/integrar_tanda.py`.

## Sesión

Enlace de mediateca pedido el 2026-12-28:
<https://mediateca.asambleamadrid.es/watch?id=OGViMWU0MzItZjU1YS00M2E0LWFlMzctOTg4YTY4ZDkwNTQ0&start=4885>

- **Identificación:** «Sesión de la Comisión de Sanidad, 6 de Abril de 2026»
  (título de la mediateca, registrado en el manifiesto local de descargas de
  sesiones anteriores, con su documento adjunto).
- **Diario:** Diario de Sesiones núm. 737, XIII Legislatura, Comisión de
  Sanidad, sesión del lunes 6 de abril de 2026, presidencia de Susana Pérez
  Quislant. PDF ya descargado en local en trabajos anteriores
  (`enlace2_XIII-DS-737.pdf`); la página de la mediateca no se pudo leer de
  nuevo con la lectura de texto disponible, y no hizo falta: el documento
  constaba descargado y verificado.
- **Resultado:** `comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad.xml` — componente
  TEI de sesión con 88 turnos (`u`), 14 oradores, 10 `debateSection`
  (apertura + 8 preguntas PCOC + ruegos y preguntas) y 15.334 palabras habladas
  en los `seg` (sin encabezados de orador, pie editorial ni
  acotaciones, que van como eventos; ver «Método»). Cada
  turno lleva tipo según la secuencia PCOC: **65 intervención, 13
  réplica y 10 dúplica** (ver «Método»). **Válido contra el esquema
  estricto `ParlaMint-TEI.rng`** (ver «Validación»).
- **Informe de sesión:** [`informe-sesion-diario-737.md`](informe-sesion-diario-737.md)
  extrae del XML estructura, orden del día, oradores, grupos, turnos,
  palabras, réplicas y dúplicas codificadas, incidentes y límites del
  corpus.
- **Raíz del corpus:** `ParlaMint-ES-MAD.xml` (`teiCorpus`) con `listOrg`
  (15 organizaciones: Asamblea, cuatro grupos parlamentarios, Gobierno y
  nueve organizaciones de comparecientes) y `listPerson` (166 registros:
  las 136 personas de la mediateca XIII Legislatura más comparecientes y
  variantes de encabezado de las sesiones codificadas de Sanidad 2026,
  cada variante identificada con su persona canónica en nota), taxonomías
  de roles, de reunión y de tipo de turno, `respStmt`/`funder` y XInclude
  de los componentes. **Válida contra `ParlaMint-teiCorpus.rng`**; ningún
  `@who` de las 13 sesiones codificadas (1.322 turnos, 44 oradores) queda
  sin registro. Nombre, sexo (84 F / 82 M, sin U), cargo (`occupation`),
  grupo/organización, mandato XIII Legislatura y 7 sustituciones
  comunicadas al abrir sesión constan como metadatos.
  `identificar_personas.py` aplica la identificación de forma idempotente
  y audita el registro (`--check`); al codificar sesiones de 2023-2025 se
  amplía con sus comparecientes y sustituciones.

## Corpus Comisión de Sanidad 2026

Denominador verificado el 28-12-2026 en el buscador oficial de sesiones
de la XIII Comisión de Sanidad: **14 sesiones en 2026, 13 codificadas**
(16-02 D691, 02-03 D704, 16-03 D725, 06-04 D737, 20-04 D757, 04-05
D765, 18-05 D784, 01-06 D795, 15-06 D814, 21-09 D833, 05-10 D842,
19-10 D861, 16-11 D889). La única faltante es la del **02-02-2026,
Diario 672, no descargable** (adjunto de mediateca 404 el 27-12-2026;
PDF oficial 403 a lectura de texto el 28-12-2026: exige navegador en
vivo, el 403 no prueba ausencia). **En diciembre no hubo sesión de
Sanidad** (14-12 Presupuestos y Hacienda, 17-12 Pleno), así que no hay
Diario de diciembre que descargar. Detalle y fuentes en
[`SESIONES-SANIDAD-2026.md`](SESIONES-SANIDAD-2026.md).

Cada sesión codificada tiene, solo con condiciones ParlaMint por
defecto: componente TEI válido contra `ParlaMint-TEI.rng`, anotación
lingüística `.ana` válida contra `ParlaMint-TEI.ana.rng`, derivados
CoNLL-U/vertical/`-meta.tsv`/`.registry` regenerados desde el `.ana`
(columnas lingüísticas pobladas; raíz UD con HEAD 0) y traducción
automática al inglés `-en.xml` válida contra `ParlaMint-TEI.rng`. La
raíz `ParlaMint-ES-MAD.xml` incluye las 13 sesiones por XInclude y es
válida contra `ParlaMint-teiCorpus.rng`, sin `@who`/`@ana` sin
registro. Totales: **1.322 turnos, 9.976 frases, 306.481 tokens**
(270.592 palabras `w`).

## Método

1. Texto del Diario con `pdftotext -layout`.
2. `convertir_diario_tei.py` codifica un componente de sesión ParlaMint
   (personalización TEI de CLARIN para corpus parlamentarios):
   - `TEI` con `xml:id`, `xml:lang="es"` y `@ana="#parla.sitting"`.
   - `teiHeader` completo: `titleStmt` con títulos `main`/`sub` y
     `meeting` de sesión y legislatura, `editionStmt`, `extent`
     (intervenciones y palabras contadas), `publicationStmt` con licencia
     CC BY fija, `sourceDesc/bibl` estructurado con la URL de la mediateca,
     `encodingDesc` con `projectDesc` y `tagsDecl` con recuento real de
     elementos, `profileDesc/settingDesc` (órgano y fecha) y
     `revisionDesc`.
   - `div type="debateSection"` por punto del orden del día, con su
     expediente (PCOC-… RGEP.…) en el `head`.
   - `u who="#orador" ana="#chair|#guest|#regular #turno.…"` por turno
     en orden cronológico, con `seg` por párrafo, `pb n` con la página
     impresa. Roles:
     `#chair` presidencia (45 turnos), `#guest` comparecientes del
     Gobierno (18), `#regular` resto (25). Los encabezados de
     compareciente con cargo largo se reconocen aunque el nombre entre
     paréntesis se parta entre líneas («(Nieves / González):»), ruegos
     y preguntas va en sección propia y el pie editorial del Diario
     queda fuera del texto.
   - Tipo de turno (segundo token de `@ana`, taxonomía `parla-turnos` de
     la raíz), según la secuencia de pregunta oral: en cada PCOC el
     primer turno de cada bando es `#turno.intervencion` (formulación de
     quien pregunta, respuesta de quien comparece), los posteriores de
     quien pregunta son `#turno.replica` y los posteriores de quien
     comparece, `#turno.duplica`, incluidas rondas extra por tiempo
     restante y continuaciones tras aviso de la presidencia (`u56`,
     `u66`). Presidencia y apertura: intervención. Se clasifica por
     bando, no por nombre, porque el encabezado del compareciente
     incluye el cargo y puede variar o traer erratas entre turnos
     («Director Geneal…»/«Director General…», misma persona: `u20`/`u24`).
     Conteos del Diario 737: **65 intervención** (45 presidencia + 12
     diputadas/os: 4 de apertura y 8 formulaciones + 8 respuestas),
     **13 réplica** y **10 dúplica**; en palabras, 9.374 / 3.214 /
     2.761 de 15.334 palabras habladas.
   - Relaciones e incidentes (`aplicar_capa_minima.py`, idempotente,
     tras el conversor): cada turno sustantivo de pregunta oral lleva
     `@corresp` al turno al que responde (31 relaciones; respuesta ->
     formulación, réplica -> último turno compareciente, dúplica ->
     último turno de quien pregunta; continuaciones `u56`/`u66`
     también a su réplica anterior; presidencia sin `@corresp`).
     Acotaciones como eventos dentro del `seg`: `(Pausa.)` ->
     `incident type="pause"` (3), `(Rumores.)` ->
     `vocal type="murmuring"`, palabras no percibidas ->
     `gap reason="inaudible"`, apertura/cierre ->
     `incident type="entering"/"leaving"`, con `desc` literal.
   - Las listas de personas y organizaciones no van en el componente: en
     ParlaMint viven en la cabecera de la raíz `teiCorpus`
     (`ParlaMint-ES-MAD.xml`, construida por `construir_raiz_corpus.py`).
3. El texto literal de los turnos no se toca: las correcciones del
   conversor solo separan turnos antes incrustados, mueven ruegos y
   preguntas a su sección y retiran el pie editorial.

## Validación

Puerta de validación reproducible desde esta carpeta (`validar_tei.py` +
esquemas oficiales `ParlaMint-TEI.rng`, `ParlaMint.rng` y
`ParlaMint-teiCorpus.rng`, de
<https://github.com/clarin-eric/ParlaMint/tree/main/Schema>, CC BY 4.0):

```bash
python3 validar_tei.py comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad.xml
# XML bien formado: comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad.xml (raíz <TEI>)
# Esquema: ParlaMint-TEI.rng -> VÁLIDO
python3 validar_tei.py ParlaMint-ES-MAD.xml ParlaMint-teiCorpus.rng
# XML bien formado: ParlaMint-ES-MAD.xml (raíz <teiCorpus>)
# Esquema: ParlaMint-teiCorpus.rng -> VÁLIDO
```

Sin VÁLIDO la sesión no entra al corpus ni se generan fichas desde ella.
El esquema general `parla-clarin.rng` no se usa como puerta: no compila
con lxml en esta máquina y el estricto ParlaMint es el que da
comparabilidad con los 29 corpus ParlaMint.

## Registro de oradores (para la raíz `teiCorpus`)

Grupo solo cuando consta verificado; el resto va por su denominación en
el Diario, sin afiliación inventada.

| `xml:id` | Orador | Grupo |
|---|---|---|
| `presidenta` | Presidenta | — |
| `barrero-alba` | Barrero Alba | — |
| `moreno-vinues` | Moreno Vinués | — |
| `carmona-osorio` | Carmona Osorio | Más Madrid |
| `marban-de-frutos` | Marbán de Frutos | Popular |
| `director-general-de-recursos-humanos-y-relaciones-laborales-rodriguez-roiloa` | Director General de Recursos Humanos y Relaciones Laborales (Rodríguez Roiloa) | — |
| `director-geneal-de-recursos-humanos-y-relaciones-laborales-rodriguez-roiloa` | Director Geneal de Recursos Humanos y Relaciones Laborales (Rodríguez Roiloa) | — |
| `morales-porro` | Morales Porro | — |
| `directora-general-asistencial-quintana-morgado` | Directora General Asistencial (Quintana Morgado) | — |
| `bonmati-garcia` | Bonmati García | — |
| `gonzalez-moreno` | González Moreno | — |
| `directora-general-de-salud-publica-andradas-aragones` | Directora General de Salud Pública (Andradas Aragonés) | — |
| `director-general-de-gestion-economico-financiera-nieves-gonzalez` | Director General de Gestión Económico-Financiera (Nieves González) | — |
| `directora-general-de-inspeccion-y-ordenacion-sanitaria-jimeno-alcalde` | Directora General de Inspección y Ordenación Sanitaria (Jimeno Alcalde) | — |

## Alineación temporal y capas propias

- **Grabación:** `sourceDesc/recordingStmt` del componente enlaza la
  página de visionado de la mediateca (`media`, sin flujo directo
  inventado) con apertura 16:01 y levantamiento 17:28 según el Diario.
- **Tiempos por turno:** [`tiempos-diario-737.json`](tiempos-diario-737.json)
  recoge las anclas conocidas. El enlace pedido traía `start=4885`
  (1 h 21 min 25 s), pero sin turno asignado: no consta que la grabación
  empiece en la apertura y la página devuelve HTTP 400 a la lectura de
  texto disponible, así que no hay marcas por intervención verificadas
  y ningún `u` lleva tiempo estimado. Cuando consten, se rellenan en el
  JSON y el conversor (`--tiempos-turnos`) pone en cada turno su
  `@source` con la URL de visionado y `start=`; mecanismo probado y
  válido contra `ParlaMint-TEI.rng`.
- **Afirmación/veredicto/evidencia/recepción:**
  [`anotaciones-diario-737.xml`](anotaciones-diario-737.xml) es la capa
  stand-off enlazada por `xml:id` de turno (`target="…xml#u10"`), fuera
  del componente porque el esquema estricto ParlaMint no admite
  `standOff` en él. Taxonomía con la escala cerrada (✓ Confirmada,
  ◐ Parcial, ✕ No confirmada, ? No verificable, ⚠ Engañosa en
  contexto), plantilla de anotación y reglas en el propio archivo.
  Estado: **150 afirmaciones anotadas: 56 ✓ Confirmada, 68 ◐ Parcial, 1 ✕ No confirmada, 19 ? No verificable, 6 ⚠ Engañosa en contexto; recepción sin eco directo verificable localizado**. Puerta: `python3 verificar_anotaciones.py` (target
  existente, veredicto en escala, evidencia con URI, recepción con
  medio y fecha).

## Formatos derivados (CoNLL-U y vertical)

Etapa ParlaMint por defecto, generada con `convertir_tei_derivados.py`:

```bash
python3 convertir_tei_derivados.py \
  comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad.xml \
  --raiz ParlaMint-ES-MAD.xml --registro
```

- [`comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad.conllu`](comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad.conllu):
  CoNLL-U con comentarios por frase (`sent_id`, `text`, documento,
  sección, turno, orador, grupo, rol, tipo de turno y `@corresp`).
- [`comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad.vert`](comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad.vert):
  vertical CWB/noSketch Engine con estructuras `text`/`speech`/`s`/
  `incident` y columnas forma, lema, UPOS, MSD, rasgos y entidad (IOB).
- [`comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad-meta.tsv`](comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad-meta.tsv):
  metadatos por turno (88 filas): sección y su `head`, orador, sexo,
  grupo, rol, tipo de turno, `@corresp`, frases, tokens, palabras e
  incidentes.
- [`comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad.registry`](comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad.registry):
  registro CWB/noSketch con atributos y estructuras; ajustar
  `HOME`/`INFO` a la ruta de indexación antes de compilar.

Resultado sobre el TEI actual: **88 turnos, 491 frases y 17.444 tokens**.
**Límite declarado:** aún no existe la versión `.ana`, así que la
tokenización y la segmentación en frases son básicas (reglas sobre el
texto de los `seg`, sin tocarlo) y las columnas lingüísticas van vacías
(`_` en CoNLL-U, `-` en vertical): los derivados sirven ya en
concordancistas por forma y metadatos de turno, pero no sustituyen la
anotación lingüística. El conversor ya lee `.ana` cuando exista
(`s`/`w`/`pc` con `lemma`/`ana`/`msd`, enlaces `UD-SYN` a
HEAD/DEPREL y `name` a NE en IOB; probado con una muestra sintética):
basta regenerar los derivados desde el TEI anotado. Las acotaciones
(`incident`/`vocal`/`gap`) no se tokenizan como habla: constan como
comentario en la primera frase del turno, etiqueta estructural en
vertical y columna `incidents` del TSV, sin posición exacta dentro
del turno.

## Límites declarados

- Registro de personas: las 136 personas del índice de la mediateca
  (XIII Legislatura, 4 páginas, enumeradas en navegador en vivo el
  28-12-2026) con grupo parlamentario, más los comparecientes de las
  sesiones codificadas de Sanidad 2026; 166 registros en `listPerson`
  (incluidas variantes por errata de encabezado, identificadas en nota),
  raíz válida contra `ParlaMint-teiCorpus.rng`. El sexo de las 136
  personas de la mediateca se asignó por nombre de pila y queda pendiente
  de verificación contra fichas oficiales; el de comparecientes y
  variantes consta del encabezado del Diario. Comparecientes de
  2023-2025: pendientes de las sesiones aún por codificar.
- Dos `xml:id` para Rodríguez Roiloa por una errata del Diario
  («Director Geneal…» en un encabezado): se conserva tal cual y se
  unificará en el registro de personas, sin tocar el texto.
- `pb` recoge la última página impresa vista antes del turno; el número va
  al pie de cada página del Diario, así que puede ir una página por detrás
  del inicio real del turno. Precisión de página exacta: pendiente.
- Quedan 4 `(Pausa.)` dentro del `head` de sección, absorbidos con
  la presentación de presidencia: pendientes de segmentación, no
  duplicados como `incident`. El cargo de consejeras/os del registro
  general consta solo como diputada/o y el mandato se declara por
  legislatura, sin fechas de inicio/fin.
- Sin tiempos por turno: solo anclas de sesión y el `start=4885` del
  enlace, sin asignar (ver «Alineación temporal y capas propias»).
- Capa de afirmación/veredicto/evidencia anotada (150 afirmaciones anotadas: 56 ✓ Confirmada, 68 ◐ Parcial, 1 ✕ No confirmada, 19 ? No verificable, 6 ⚠ Engañosa en contexto; recepción sin eco directo verificable localizado).
- Anotación lingüística .ana hecha (ver «Anotación lingüística»):
  508 frases, 15.319 palabras, 2.012 signos, 600 entidades y 17.331
  dependencias UD, válida contra `ParlaMint-TEI.ana.rng`.
- Traducción automática al inglés hecha (ver «Traducción automática
  al inglés»): OPUS-MT a nivel de frase, 544 frases, válida contra
  `ParlaMint-TEI.rng`; errores típicos de NMT y sin postproceso de
  nombres propios, la versión española es la de referencia.

## Anotación lingüística (.ana)

Etapa ParlaMint por defecto, generada con `anotar_linguistico_ana.py`
(spaCy `es_core_news_sm`, herramienta abierta): tokenización,
segmentación en frases, lematización, categorías gramaticales, rasgos
morfológicos UD, sintaxis Universal Dependencies (`linkGrp` UD-SYN) y
entidades nombradas (`name` PER/LOC/ORG/MISC), codificados como en los
corpus ParlaMint publicados (`seg > s > w/pc` con `@lemma @pos @msd`).
Salida: `comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad.ana.xml`, **válida
contra `ParlaMint-TEI.ana.rng`** (esquema oficial CC BY 4.0 en la
carpeta). Sin capas propias nuevas.

## Traducción automática al inglés

Etapa ParlaMint por defecto (ParlaMint-en), generada con
`traducir_diario_tei_en.py`: traducción automática a nivel de frase
con OPUS-MT (`Helsinki-NLP/opus-mt-es-en`, University of Helsinki), en
su conversión abierta a CTranslate2 int8
(`sankity/opus-mt-es-en-ct2-int8`, unos 82 MB, verificada por SHA-256
contra la ficha del modelo; sin PyTorch, solo `ctranslate2` +
`sentencepiece`). Incluye discursos, encabezados de sección y notas
del transcriptor (`desc` de incidentes), como en ParlaMint-en.

```bash
pip install ctranslate2 sentencepiece lxml
python3 traducir_diario_tei_en.py \
  comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad.xml \
  comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad-en.xml --download
python3 validar_tei.py comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad-en.xml
```

Salida: `comision-sanidad/2026/diario-737-2026-04-06-comision-sanidad-en.xml` — 88 turnos,
544 frases traducidas (454 únicas), 15.096 palabras en `seg`,
**válida contra `ParlaMint-TEI.rng`**. Estructura y `xml:id` de turno
y sección se conservan: la versión inglesa queda alineada con la
española turno a turno. Cabecera en inglés (metadatos redactados,
como en ParlaMint-en); la fuente (`sourceDesc`) queda en español.

**Límites declarados:** la traducción automática contiene errores
típicos de la NMT, incluidos errores factuales con alta fluidez
(p. ej. «señorías» → «Your Honor»); no se aplica el postproceso de
nombres propios de ParlaMint (alineación con las entidades de la capa
.ana), así que los nombres pueden salir alterados. La segmentación en
frases es por reglas (abreviaturas y decimales protegidos), no la de
la capa .ana. La versión española es la de referencia. Atribución
del modelo: OPUS-MT by the University of Helsinki (CC BY 4.0 where
applicable; la ficha de Helsinki-NLP declara Apache-2.0, discrepancia
registrada en el script).

## Licencias

TEI: CC BY / BSD-2. Parla-CLARIN, corpus ParlaMint y esquemas `.rng` de
esta carpeta: CC BY 4.0 con atribución (CLARIN ERIC / consorcio
ParlaMint). El texto es el Diario oficial de la Asamblea de Madrid.
Modelo de traducción OPUS-MT: ver «Traducción automática al inglés».
