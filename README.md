# Public Policy and Parliament in Madrid

Proyecto sobre la metodología aplicada al análisis de intervenciones parlamentarias y de políticas públicas, y su fundamentación en la literatura académica (papers y journals).

## Formulación académica

No existe un término académico único que nombre toda la metodología; se descompone en tradiciones que conviene citar por separado y luego articular. La formulación de conjunto más defendible es:

> **«Análisis discursivo y de verificación de intervenciones parlamentarias basado en corpus, con triangulación documental-presupuestaria y estudio de recepción mediática»**

En inglés: *“corpus-based parliamentary discourse and fact-checking analysis, with documentary/budgetary triangulation and media-reception analysis”*. Es una composición propuesta a partir de los términos atestiguados en el glosario, no una etiqueta consagrada única.

Componentes y tradiciones:

1. **Ciencia política legislativa:** *legislative speech / parliamentary debate, position-taking, legislative speechmaking*.
2. **Lingüística de corpus parlamentario:** *parliamentary corpora / proceedings, speaker metadata, utterance/turn segmentation, verbatim transcript (Hansard / Diario de Sesiones)*.
3. **Estudios de verificación:** *political fact-checking, claim detection, check-worthiness, claim verification, verdict / truth scale*.
4. **Análisis de políticas públicas y finanzas públicas:** *document analysis, triangulation, budget credibility, fiscal/budget transparency, expenditure outturn, accountability*.
5. **Análisis crítico del discurso / pragmática:** *critical discourse studies, discourse-historical approach, presupposition, implicature, framing, topoi, legitimation, ideological square, strategic ambiguity*.
6. **Comunicación política y recepción:** *reception analysis, encoding/decoding, intermedia agenda-setting, mediatization, recontextualization, correction effects / continued influence*.
7. **Síntesis y tono:** *thematic/narrative synthesis, qualitative content analysis, appraisal, sentiment polarity vs. stance/position-taking, valence*.

## Relación con otros proyectos

- Skill que implementa la metodología: [`analisis_intervencion_parlamentaria`](https://github.com/arnoldsalcedo/Skills/tree/main/skills/analisis_intervencion_parlamentaria) (en el repositorio privado `arnoldsalcedo/Skills`).
- Proyecto de aplicación: [`analisis-intervenciones-parlamentarias`](https://github.com/arnoldsalcedo/analisis-intervenciones-parlamentarias) — análisis de María Pastor, Emilio Delgado y Marta Carmona (Asamblea de Madrid).

## Corpus de literatura y matriz de variables

20 estudios verificados sobre discurso parlamentario y políticas públicas sanitarias (18 por deep research en PubMed, OpenAlex, Crossref, Dialnet y SciELO; 2 más localizados en Google Scholar en vivo), reunidos el 2026-12-28:

- [`articulos/`](articulos/README.md): índice de los 20 estudios, con 9 PDF de versión abierta legítima descargados.
- [`fichas/`](fichas/): ficha con DOI y enlace de los 11 estudios sin PDF descargable.
- [`matriz-variables-estudios-discurso-parlamentario-salud.xlsx`](matriz-variables-estudios-discurso-parlamentario-salud.xlsx): matriz de variables de análisis —columnas = estudios, filas = 23 variables en tres bloques: entradas (E1-E9), metodología de análisis (M1-M8) y salidas (S1-S6)—, con resumen visual, hoja de estudios y acceso, y leyenda y método.

Hueco que deja la matriz frente a esta metodología: ningún estudio de los 20 combina censo completo de sesiones y turnos literales, fact checking afirmación a afirmación, triangulación presupuestaria y recepción en medios.

## Ejemplo TEI Parla-CLARIN

Primer ejemplo de codificación TEI según Parla-CLARIN/ParlaMint en
[`ejemplo-tei/`](ejemplo-tei/README.md): Comisión de Sanidad del
06-04-2026 (Diario 737), 88 turnos en 10 `debateSection` con tipo de
turno según la secuencia PCOC (65 intervención, 13 réplica, 10 dúplica),
**válido contra el esquema estricto `ParlaMint-TEI.rng`**, con raíz
`teiCorpus` (`ParlaMint-ES-MAD.xml`: `listOrg`/`listPerson` enlazando los
`@who`, taxonomías de roles y de tipo de turno, **válida contra
`ParlaMint-teiCorpus.rng`**) y la
anotación lingüística .ana válida contra `ParlaMint-TEI.ana.rng` (508 frases, 15.319 palabras, 600 entidades, 17.331 dependencias UD, con spaCy), la traducción automática al inglés con OPUS-MT a nivel de frase (544 frases, válida contra `ParlaMint-TEI.rng`, alineada por `xml:id` de turno) y la puerta de validación reproducible en la propia carpeta (`validar_tei.py`
+ esquemas oficiales CC BY 4.0). Es la capa de datos propuesta bajo la metodología: la skill
`analisis_intervencion_parlamentaria` no se altera por este proyecto
paralelo.

## Corpus TEI de la XIII Legislatura

Corpus Parla-CLARIN/ParlaMint de la Asamblea de Madrid desde el
13-06-2023, en [`ejemplo-tei/`](ejemplo-tei/README.md): **904 sesiones**
integradas, **87.824 turnos**, 19.073.956 palabras y **996 personas**
en el registro, raíz
[`ejemplo-tei/ParlaMint-ES-MAD.xml`](ejemplo-tei/ParlaMint-ES-MAD.xml)
válida contra `ParlaMint-teiCorpus.rng`, cada sesión válida contra
`ParlaMint-TEI.rng` y **0 `@who` sin registro**. Solo con las
condiciones por defecto de ParlaMint, sin capas propias nuevas en el
corpus; la escala de veredictos y demás capas de análisis son
metodología propia, no de CLARIN/ParlaMint.

### Cobertura por órgano

Denominador: sesiones con Diario de Sesiones publicado. Plenos
**101/102** y Comisión de Sanidad **50/50** (2023: 6/6; 2024: 15/15;
2025: 15/15; 2026: 14/14); el resto de comisiones, todas las sesiones
con Diario localizadas en la enumeración de mediateca. Sesiones y
turnos integrados por órgano:

| Órgano | Sesiones | Turnos |
|---|---:|---:|
| Pleno | 101 | 27.077 |
| Comisión de Presupuestos y Hacienda | 90 | 7.084 |
| Comisión de Familia y Asuntos Sociales | 54 | 4.091 |
| Comisión de Medio Ambiente, Agricultura e Interior | 53 | 4.678 |
| Comisión de Turismo y Deporte | 53 | 2.143 |
| Comisión de Cultura | 52 | 4.162 |
| Comisión de Educación, Ciencia y Universidades | 52 | 3.448 |
| Comisión de Digitalización | 52 | 2.687 |
| Comisión de Presidencia, Justicia y Administración Local | 51 | 3.030 |
| Comisión de Sanidad | 50 | 5.123 |
| Comisión de Vivienda, Transportes e Infraestructuras | 48 | 4.013 |
| Comisión de Economía y Empleo | 45 | 3.348 |
| Comisión para las Políticas Integrales de la Discapacidad | 29 | 1.414 |
| Comisión de Radio Televisión Madrid | 28 | 2.255 |
| Comisión de Juventud | 28 | 1.986 |
| Comisión de Vigilancia de las Contrataciones | 28 | 1.833 |
| Comisión de Mujer | 26 | 2.242 |
| Comisión de Participación | 20 | 216 |
| Comisiones de estudio e investigación (5) | 41 | 6.970 |
| Comisión de Estatuto de Autonomía, Reglamento y Estatuto del Diputado | 3 | 24 |
| **Total** | **904** | **87.824** |

Los 23 plenos que faltaban en el denominador inicial de mediateca se
incorporaron el 2026-12-31 (PR #1 y
[`CORRECCION-24-PLENOS-FALTANTES.md`](CORRECCION-24-PLENOS-FALTANTES.md)):
sus PDF ya estaban descargados con nombre `*_1-mib.pdf` y el
constructor del CSV los descartaba. La sesión de Sanidad del
02-02-2026 (Diario 672), no descargable por la vía automática (404 en
el adjunto de mediateca y 403 en el PDF oficial), se recuperó el
2026-12-31 con navegador en vivo.

### Cómo consultar el corpus

- **Base de datos particionada** (vía recomendada para agentes y
  consultas): [`base-datos/`](base-datos/README.md), un registro por
  turno partido por órgano y año en
  `base-datos/<organo>/turnos-<año>.tsv`, con índice maestro
  [`base-datos/indice.tsv`](base-datos/indice.tsv) y una fila por
  sesión en [`base-datos/sesiones.tsv`](base-datos/sesiones.tsv),
  cuyas columnas `tei`/`tei_en` apuntan al XML de cada sesión. Lee
  primero el índice y abre solo las particiones necesarias.
- **TEI por sesión**: `ejemplo-tei/<organo>/<año>/diario-<N>-<fecha>-<organo>.xml`
  (mismo slug que la base particionada), con `-meta.tsv` y `.registry`
  junto a cada sesión; raíz, esquemas, scripts e informes en la raíz
  de `ejemplo-tei/`.
- **Derivados lingüísticos pesados** (`.ana.xml`, `.conllu`, `.vert`):
  assets de release por órgano en
  https://github.com/arnoldsalcedo/public-policy-and-parliament-in-madrid/releases/tag/derivados-v1
  (los de Sanidad se conservan también en git). La anotación `.ana`
  es válida contra `ParlaMint-TEI.ana.rng`.
- **Traducción al inglés**: automática con OPUS-MT a nivel de frase,
  válida contra `ParlaMint-TEI.rng`; solo **73 sesiones** tienen
  `-en.xml` y **831 están pendientes** (traducción diferida al final
  del etiquetado, aún sin lanzar).

### Método, límites y pendientes

Método y estado por tanda en
[`metodologia/expansion-legislatura-estado.md`](metodologia/expansion-legislatura-estado.md);
trazabilidad, scripts y logs en [`metodologia/`](metodologia/README.md).
Denominador y límites de Sanidad por año en
[`ejemplo-tei/SESIONES-SANIDAD-LEGISLATURA.md`](ejemplo-tei/SESIONES-SANIDAD-LEGISLATURA.md).

Límites declarados:

- **Pendiente el pleno del 17-18-12-2026**: sin Diario publicado aún
  (último listado el 2026-12-31: Diario 919, 15-12-2026). Es la
  única sesión con Diario esperado que falta (plenos 101/102).
- Las sesiones sin Diario/transcripción en mediateca no se codifican
  desde crónica ni subtítulos; quedan declaradas en el estado.
- **Aviso abierto**: `@vicepresidente-tercero` genérico usado en 8
  órganos, casi seguro personas distintas; pendiente renombrarlo en
  el conversor antes de dar por bueno ese registro.
- El sexo de parte de las personas del registro se asignó por nombre
  de pila desde la mediateca, pendiente de verificación oficial.
- La traducción al inglés es automática y parcial (73/904); no usarla
  como texto oficial.

Informes derivados del corpus de Sanidad, en `ejemplo-tei/` (PDF y
DOCX editable, con CSV de codificación auditable cuando aplica):

- `informe-tematicas-grupo-sanidad-2026.pdf` — temáticas por grupo, 2026.
- `informe-listas-espera-sanidad-2026.pdf` — listas de espera y causa raíz según grupo, 2026.
- `informe-valores-grupo-sanidad-2026.pdf` — valores por grupo (seis fundamentos, dos polos), 2026.
- `informe-comision-sanidad-legislatura.pdf` — temáticas por grupo en la legislatura, con radar temático.
- `informe-origen-posicionamientos-legislatura.pdf` — nacionalidad/origen como causa raíz y posicionamientos sobre aborto, eutanasia y financiación pública, legislatura.
- `informe-prioridad-nacional-legislatura.pdf` — «prioridad nacional» en la legislatura.

La skill `analisis_intervencion_parlamentaria` no se altera por este
proyecto paralelo.

## Procedencia

Glosario extraído de una búsqueda profunda en papers y journals relacionados con políticas públicas, con fuentes leídas el 2026-12-28 (confianza `index`: búsqueda y lectura de resúmenes/textos indexados; sin verificación en vivo de mediatecas ni de paywalls). Las referencias son verificables por autor, revista/editorial, año y URL/DOI cuando la fuente indexada lo daba.

---

## Glosario de términos clave por componente

### 1. Análisis de intervenciones parlamentarias con ficha por diputado y periodo

| Español | English | Qué nombra en esta metodología | Literatura |
|---|---|---|---|
| discurso / debate parlamentario | **parliamentary discourse / parliamentary debate** | Género institucional deliberativo; subgéneros: discurso, pregunta oral, interpelación, comparecencia, *question time* | Ilie, C. (2003) “Discourse and metadiscourse in parliamentary debates”, *Journal of Language and Politics* 2(1):269–291; Ilie (2015) “Parliamentary Discourse”, *International Encyclopedia of Language and Social Interaction* |
| intervención / discurso legislativo; toma de palabra | **legislative speech; floor speech; speechmaking** | Unidad de actividad del diputado; quién habla, cuánto y para posicionarse | Proksch, S.-O. & Slapin, J. B. (2012) “Institutional Foundations of Legislative Speech”, *American Journal of Political Science* 56(3):520–537; Slapin & Proksch (2010) “Look who’s talking”, *European Union Politics* 11(3):333–357 |
| posicionamiento / toma de posición | **position-taking** | Posición política inferida del discurso, distinta del voto | Proksch & Slapin (2010) “Position Taking in European Parliament Speeches”, *British Journal of Political Science* 40:587–611 |
| metadatos del orador; ficha/perfil del diputado | **speaker metadata; MP profile / member biography** | Nombre, grupo, circunscripción, cargo, legislatura/periodo, sexo/edad cuando constan; clave de enlace entre intervenciones | Erjavec, T. et al. (2023 [2022 online]) “The ParlaMint corpora of parliamentary proceedings”, *Language Resources and Evaluation* 57(1):415–448 — metadatos ricos de ~11.000 oradores; Rauh, C. & Schwalbach, J. (2020) *ParlSpeech V2*, Harvard Dataverse — fecha, orador, partido, punto del orden del día |
| prosopografía parlamentaria | **parliamentary prosopography** | Ficha colectiva/longitudinal de parlamentarios enlazada a sus discursos; útil si la ficha acumula trayectoria, no solo datos de una sesión | Leskinen, P. et al. (2021) “Members of Parliament in Finland Knowledge Graph”, en *Knowledge Graphs…* (IOS Press) — grafo prosopográfico enlazado a >900.000 discursos plenarios |
| trayectoria / carrera legislativa; diseño longitudinal por legislatura | **legislative career; longitudinal / panel design by legislative term** | Comparación del mismo diputado entre periodos/legislaturas | Uso en ParlSpeech V2 (21–32 años por cámara, incl. Congreso de los Diputados) y ParlaMint; en España, Novo-Arbona, A. et al., “¿Quién toma la palabra?”, *Revista Española de Ciencia Política* — 48 debates y 434 intervenciones codificadas por sexo, grupo, rol y circunscripción |
| análisis del discurso parlamentario (tradición española) | **parliamentary discourse analysis** | Argumentación, (des)cortesía, insulto, imagen/endogrupo-exogrupo en Diarios de Sesiones | Fuentes Rodríguez, C. (2013) “Argumentación, (des)cortesía y género en el discurso parlamentario”, *Tonos Digital* 25; Fuentes Rodríguez & Brenes Peña (2022) “La formulación del insulto”, *Revista Signos* 55(108):61–90 |

**Advertencia terminológica:** «ficha por diputado» no es término consagrado; en un paper se describiría como **speaker/MP metadata profile** y, si hay trayectoria, **prosopographical / longitudinal MP profile**.

### 2. Inventario completo de sesiones y turnos literales desde mediateca y Diarios de Sesiones

| Español | English | Qué nombra | Literatura |
|---|---|---|---|
| corpus parlamentario; actas/procedimientos parlamentarios | **parliamentary corpus; parliamentary proceedings** | Conjunto exhaustivo o muestreado de sesiones transcrito y anotado | Erjavec et al. (2023), *Language Resources and Evaluation* — transcripciones de 17 parlamentos europeos, codificación uniforme TEI, anotación lingüística |
| corpus de texto completo | **full-text corpus / full-text vectors** | Inventario completo frente a muestra de citas | Rauh & Schwalbach (2020) ParlSpeech V2: 6,3 millones de discursos en 9 democracias, incl. España |
| marco muestral exhaustivo / censo del corpus; cobertura | **sampling frame; corpus census / exhaustive coverage; corpus compilation** | Lista de sesiones incluidas/excluidas y criterio de completitud; imprescindible para afirmar «inventario completo» | Terminología de diseño de corpus en ParlaMint y ParlSpeech V2 (fuente, conversión, cobertura por cámara/periodo) |
| Diario de Sesiones; transcripción oficial literal/íntegra | **official verbatim report/transcript; Hansard** (equivalente británico) | Fuente primaria palabra por palabra; en España reproduce íntegramente intervenciones y acuerdos de sesiones no secretas | Canencia Marcos, M.ª G. (2018) “El Diario de Sesiones entre 1978 y 2018”, *Revista de las Cortes Generales* 105:187–217 |
| turno de palabra; enunciado/intervención segmentada | **speaking turn; utterance; utterance segmentation** | Corte del debate en turnos atribuibles a un orador | ParlaMint (segmentación y anotación); literatura de *stance* en Hansard: cada turno = *utterance*, concatenación por orador = *speech* |
| toma de turnos; interrupciones; acotaciones/incidentes | **turn-taking; interruptions; stage directions / incidents** | Orden, cesión de palabra, interrupciones y reacciones registradas | Análisis conversacional aplicado a parlamentos; Ilie sobre interrupciones y lenguaje no parlamentario |
| archivo audiovisual parlamentario (mediateca); corpus multimodal / hablado | **parliamentary audiovisual archive; spoken / multimodal corpus; audio–text alignment** | Vídeo/audio de la sesión alineado con transcripción; permite verificar literalidad, prosodia y contexto | ParlaMintCAT (2023), *Procesamiento del Lenguaje Natural* 71:125–136 — transcripciones plenarias 2015–2022, metadatos y anotación; línea ParlaSpeech de corpus hablados alineados con transcripciones oficiales |
| anotación lingüística; codificación TEI | **linguistic annotation; TEI encoding** | Etiquetado de orador, partido, fecha, tema, entidades | Erjavec et al. (2023) |
| estudios del discurso asistidos por corpus | **corpus-assisted discourse studies (CADS)** | Combinar frecuencias/colocaciones/concordancias con lectura cualitativa para revelar «significado no obvio» | Baker, P. (2006) *Using Corpora in Discourse Analysis*; Baker et al. (2008) “A useful methodological synergy?”, *Discourse & Society* 19(3):273–306; Gillings, Mautner & Baker (2023) *Corpus-Assisted Discourse Studies*, Cambridge UP |

**Matiz crítico:** «literal» debe matizarse: Hansard/Diario es transcripción oficial editada según normas de la cámara, no necesariamente transcripción fonética; la literatura compara registro oral y registro oficial escrito y detecta diferencias de edición.

### 3. Fact-checking afirmación a afirmación con escala de veredictos

| Español | English | Qué nombra | Literatura |
|---|---|---|---|
| verificación política de hechos/datos | **political fact-checking** (distinto de la verificación interna previa a publicar) | Examinar afirmaciones públicas ya formuladas y publicar veredicto razonado | Graves, L. (2016) *Deciding What’s True: The Rise of Political Fact-Checking in American Journalism*, Columbia UP |
| afirmación verificable; afirmación atómica/descompuesta | **checkable / factual claim; atomic claim; claim decomposition** | Separar una intervención en afirmaciones singulares comprobables; excluir opinión/predicción/valoración | Zeng, X., Abumansour, A. S. & Zubiaga, A. (2021) “Automated fact-checking: A survey”, *Language and Linguistics Compass* e12438 |
| detección de afirmaciones; relevancia para verificar | **claim detection / claim spotting; check-worthiness** | Priorizar qué afirmaciones merecen verificación | Hassan, N. et al. (2017) “Toward automated fact-checking: Detecting check-worthy factual claims by ClaimBuster”, *Proc. ACM SIGKDD KDD ’17*:1803–1812; Arslan, F. et al. (2020), *Proc. ICWSM* 14(1):821–829 |
| verificación/validación de la afirmación; recuperación de evidencia | **claim verification / validation; evidence retrieval** | Contrastar cada afirmación con evidencia | Zeng et al. (2021): pipeline *claim detection + claim validation* |
| veredicto; escala de veracidad/evaluación | **verdict / rating; truth scale / rating scale** | Etiqueta graduada (verdadero…falso, engañoso, sin pruebas, no verificable) | Walter, N. et al. (2020) “Fact-Checking: A Meta-Analysis of What Works and for Whom”, *Political Communication* 37(3):350–375 — estudia efectos de las *truth scales*; García Vivero, G. & López García, X. (2021) “La verificación de datos en Europa”, *adComunica* 21:235–264 — escalas de Newtral (verdadero, verdad a medias, engañoso, falso), Maldita.es, Pagella Politica, Les Décodeurs, BBC Reality Check |
| selección de afirmaciones; sesgo de selección | **claim selection; selection bias / gatekeeping** | Qué se verifica y a quién; riesgo de desequilibrio ideológico | Hidalgo-Cobo, P., Ventura-Salom, B. & López-Marcos, C. (2024) “Fact-checking de los debates electorales”, *Zer* 29(56):131–151 — 66 verificaciones sobre 27 afirmaciones; Ventura-Salom, B. & Gelado Marcos, R. (2025) “Vigilando al vigilante”, *Comunicación y Sociedad* e8900 |
| desmentido / corrección | **debunking / correction** | Publicación que refuta o matiza | Walter & Tukachinsky, R. (2020) “Continued Influence of Misinformation…”, *Communication Research* 47(2):155–177 |

### 4. Contraste con fuentes oficiales y presupuestos

| Español | English | Qué nombra | Literatura |
|---|---|---|---|
| análisis documental | **document analysis** | Revisión sistemática de documentos oficiales/institucionales como datos | Bowen, G. A. (2009) “Document Analysis as a Qualitative Research Method”, *Qualitative Research Journal* 9(2):27–40 |
| triangulación (de fuentes/métodos) | **triangulation** | Contrastar discurso con documentos, estadística oficial y presupuesto para corroborar o refutar | Bowen (2009); uso metodológico estándar en verificación española (Ventura-Salom & Gelado Marcos, 2025: triangulación metodológica) |
| fuente primaria / oficial; estadística oficial | **primary source; official statistics** | BOE, presupuestos, INE/IGAE/Tribunal de Cuentas como evidencia preferente frente a citas secundarias | Práctica descrita en Graves (2016) y en la literatura de verificación: evidencia primaria y definiciones/notas, no solo cifra titular |
| credibilidad presupuestaria | **budget credibility** | Distancia entre presupuesto aprobado y ejecución real (ingreso/gasto) | Guillamón, M.-D., Ríos, A.-M. & Prijaković, S. (2024) “The Impact of Budget Transparency on Budget Credibility”, *South East European Journal of Economics and Business* 19(2):119–135 |
| transparencia presupuestaria/fiscal | **budget / fiscal transparency** | Publicación y accesibilidad de documentos presupuestarios clave | Prijaković, S. (2022) “Impacts of Budget Transparency…”, *HKJU-CCPA* 22(4):633–665; marcos PEFA/OECD/IMF citados en esa literatura |
| presupuesto aprobado vs. ejecutado; desviación | **enacted/approved budget vs. outturn/execution; budget deviation / forecast error** | Comparar anuncio parlamentario con crédito inicial, modificado y obligación reconocida/pago | Literatura PEFA de *credibility of the budget* y *predictability and control in budget execution* |
| rendición de cuentas; fiscalización/control externo | **accountability; external scrutiny / audit** | Función democrática del contraste | Marcos PEFA; literatura de políticas públicas |
| política basada en evidencia; evaluación de políticas | **evidence-based policymaking; policy evaluation** | Juzgar afirmaciones por resultados e indicadores, no solo actividad/gasto | Tradición de análisis de políticas públicas; distinguir *inputs–outputs–outcomes/impact* |
| discurso de políticas; coalición discursiva; línea argumental | **policy discourse; discourse coalition; storyline** | Cómo una afirmación presupuestaria se inserta en una narrativa de política pública compartida | Hajer, M. A. (1995) *The Politics of Environmental Discourse*, Oxford UP; Leifeld, P. & Haunss, S. (2012) “Political Discourse Networks…”, *European Journal of Political Research* 51(3):382–409 |
| institucionalismo discursivo; discurso coordinativo/comunicativo | **discursive institutionalism; coordinative vs. communicative discourse** | Ideas construidas entre actores de política vs. comunicadas al público/parlamento | Schmidt, V. A. (2008) “Discursive Institutionalism”, *Annual Review of Political Science* 11:303–326 (citado en literatura indexada) |

**Precisión presupuestaria recomendada:** no basta «contrastar con el presupuesto»; especificar **fase** (proyecto, aprobado, crédito definitivo, ejecución/obligaciones, pagos), **año/vintage**, **unidad** (programa, capítulo, ente) y si la cifra es nominal, real, per cápita o % PIB.

### 5. Análisis del discurso implícito

| Español | English | Qué nombra | Literatura |
|---|---|---|---|
| análisis crítico del discurso/estudios críticos del discurso | **critical discourse analysis / critical discourse studies (CDA/CDS)** | Ideología, poder y desigualdad en texto y habla en contexto | van Dijk, T. A. (2006) “Ideology and discourse analysis”, *Journal of Political Ideologies* 11(2):115–140; Fairclough, N. (1992) *Discourse and Social Change* |
| enfoque histórico-discursivo | **discourse-historical approach (DHA)** | Estrategias discursivas + contexto histórico/político + intertextualidad | Wodak, R. y Reisigl, M.; Wodak (2003) “Populist discourses”, *Document Design* 4(2):132–148 — ambivalencia calculada, implicación, insinuación |
| presuposición (pragmática); terreno común; acomodación | **presupposition; common ground; accommodation** | Lo dado por sentado («volver a…», «dejar de…», descripciones definidas, factivos) | Stalnaker, R. (1974/1978/2002) presuposición como actitud/terreno común; Levinson, S. (1983) *Pragmatics* |
| implicatura conversacional; lo dicho vs. lo implicado | **conversational implicature; what is said vs. implicated** | Sentido inferido sin afirmación explícita; cancelable y con negabilidad | Grice, H. P. (1975) “Logic and Conversation” |
| encuadre/marco | **framing / frame** | Selección y saliencia: definición del problema, causa, evaluación moral, remedio | Entman, R. M. (1993) “Framing: Toward Clarification of a Fractured Paradigm”, *Journal of Communication* 43(4):51–58 |
| topos (pl. topoi); esquema argumentativo | **topos / topoi; argumentation scheme** | Premisa implícita recurrente (p. ej. topos de la carga, de la amenaza, de la utilidad) | Reisigl & Wodak en DHA |
| legitimación / deslegitimación | **legitimation / delegitimation** | Autorización, moralización, racionalización, mitopoesis | van Leeuwen, T. (2007); van Leeuwen & Wodak (1999), recogidos en literatura DHA |
| cuadrado ideológico; autopresentación positiva / presentación negativa del otro | **ideological square; positive self-presentation / negative other-presentation** | Enfatizar lo bueno propio y lo malo ajeno; atenuar lo contrario | van Dijk (1998, 2006) |
| juego de números; vaguedad; eufemismo; hipérbole; metáfora | **number game; vagueness; euphemism; hyperbole; metaphor** | Categorías de van Dijk para análisis ideológico fino, muy pertinentes en cifras presupuestarias | van Dijk (2006), lista de 27 categorías (incl. *presupposition, implication, evidentiality, number game, vagueness*) |
| nominalización; ocultación/atenuación de la agencia | **nominalization; backgrounding / mitigation of agency** | «Se produjo un ajuste» sin agente responsable | Fairclough (1992) |
| ambigüedad estratégica; polisemia | **strategic ambiguity; polysemy** | Mensaje con varias lecturas razonables para audiencias distintas, con ventaja para el emisor | Bach, P. et al. (2025) “Let me be perfectly unclear: strategic ambiguity in political communication”, *Communication Theory* 35(2):96–… |
| mensaje codificado; negabilidad plausible | **dogwhistle / coded speech; plausible deniability** | Señal para un subpúblico con lectura inocente para el resto | Saul, J. (2018) sobre *overt code / covert effect dogwhistles*, recogido en *Topoi* (Springer) y literatura de filosofía del lenguaje |
| actitud invocada (implícita) vs. inscrita (explícita) | **invoked vs. inscribed attitude** | Evaluación sugerida sin léxico evaluativo directo | Martin, J. R. & White, P. R. R. (2005) *The Language of Evaluation: Appraisal in English*, Palgrave |

### 6. Recepción en medios de las afirmaciones verificadas

| Español | English | Qué nombra | Literatura |
|---|---|---|---|
| análisis de recepción; codificación/decodificación; lectura preferente | **reception analysis; encoding/decoding; preferred reading** | Cómo medios/audiencias reinterpretan la afirmación y su veredicto: lectura dominante, negociada u oposicional | Hall, S. (1973/1980) “Encoding/decoding”, en *Culture, Media, Language* |
| establecimiento de agenda intermedia | **intermedia agenda-setting** | Si verificadores, medios partidistas y medios generalistas se fijan la agenda entre sí | Vargo, C. J., Guo, L. & Amazeen, M. A. (2018) “The agenda-setting power of fake news”, *New Media & Society* 20(5):2028–2049 — los verificadores fueron autónomos pero poco influyentes en la agenda mediática general |
| agenda en red; saliencia de temas/atributos | **network agenda-setting; issue/attribute salience** | Qué temas y atributos de la afirmación circulan | McCombs, M. & Shaw, D. (1972) tradición agenda-setting; Guo & McCombs (2016) |
| mediatización de la política; lógica mediática | **mediatization of politics; media logic** | Adaptación del discurso parlamentario a valores-noticia y formatos | Strömbäck, J. (2008) “Four Phases of Mediatization”, *The International Journal of Press/Politics* 13(3):228–246 |
| recontextualización; intertextualidad | **recontextualization; intertextuality** | Traslado de la cita parlamentaria a titular, corte de vídeo, red social, con cambio de sentido | Fairclough (1992); DHA/Wodak |
| efectos de la corrección; influencia continuada de la desinformación | **correction effects; continued influence effect** | La corrección reduce pero no elimina la creencia inicial | Walter & Tukachinsky (2020), *Communication Research* 47(2); Walter et al. (2020), *Political Communication* 37(3) |
| razonamiento motivado; actualización de creencias | **motivated reasoning; belief updating** | Aceptación selectiva según creencias/ideología previas | Walter et al. (2020); Nyhan, B. & Reifler, J. en literatura de fact-checking |
| difusión/circulación; amplificación | **diffusion / circulation; amplification** | Recorrido de la afirmación verificada entre medios y plataformas | Literatura de agenda intermedia y redes discursivas (Leifeld & Haunss, 2012) |

**Distinción necesaria:** «recepción en medios» puede ser (a) **cobertura/recontextualización mediática** (qué publican los medios) o (b) **recepción de audiencias** (qué creen los ciudadanos). La literatura los separa: intermedia agenda-setting para (a); encoding/decoding y correction effects para (b).

### 7. Síntesis y tono

| Español | English | Qué nombra | Literatura |
|---|---|---|---|
| síntesis narrativa / temática; síntesis cualitativa | **narrative synthesis; thematic synthesis; qualitative synthesis** | Integración interpretativa de hallazgos por diputado/periodo/tema sin metaanálisis | Tradición de síntesis de evidencia; en discurso, codificación temática |
| análisis de contenido cualitativo/cuantitativo; marco de codificación | **qualitative/quantitative content analysis; coding frame/scheme** | Categorías reproducibles para temas, veredictos, tono | Krippendorff/Mayring (tradición); aplicado en Novo-Arbona et al. e Hidalgo-Cobo et al. (2024) |
| teoría de la valoración: actitud, compromiso, graduación | **appraisal theory: attitude, engagement, graduation** | Tono fino: afecto, juicio, apreciación; apertura/cierre dialógico; intensidad | Martin & White (2005) |
| polaridad de sentimiento | **sentiment polarity** (positivo/negativo/neutro) | Tono general de la intervención | Abercrombie, G. & Batista-Navarro, R. (2020) “Sentiment and position-taking analysis of parliamentary debates: a systematic literature review”, *Journal of Computational Social Science* 3:245–270 (61 estudios) |
| detección de postura frente a una propuesta | **stance detection; policy-focused stance detection** | A favor/en contra de una moción/política concreta; **no** es lo mismo que sentimiento | Abercrombie & Batista-Navarro (2022) “Policy-focused Stance Detection in Parliamentary Debate Speeches”, *Northern European Journal of Language Technology* 8(1):81–96 |
| valencia y activación; emoción | **valence and arousal; emotion detection** | Tono como positividad + intensidad emocional | Revisión de Abercrombie & Batista-Navarro (2020); análisis multilingüe ParlaMint de sentimiento/emociones (Miok et al.) |
| incivilidad / descortesía parlamentaria | **incivility; (im)politeness; unparliamentary language** | Insulto, ataque, descortesía como dimensión de tono | Fuentes Rodríguez (2013); Fuentes Rodríguez & Brenes Peña (2022); Ilie (2001) “Unparliamentary language” |
| perfil discursivo / retrato de síntesis por diputado | **discursive profile; speaker profile synthesis** | Síntesis final por diputado-periodo: temas, posiciones, veredictos, tono, recepción | Composición propuesta: *speaker metadata + position-taking + appraisal/sentiment + verdict distribution* |

**Advertencia de Abercrombie & Batista-Navarro (2020):** mucha literatura confunde *sentiment analysis*, *stance detection* y *position-taking*. En la metodología conviene declarar el **blanco** del tono: ¿tono hacia el Gobierno, hacia la propuesta, hacia el adversario o tono general?

---

## Could not verify / límites

- No se verificó en vivo ninguna mediateca concreta ni la completitud real de un inventario; «completo» exige declarar cámara, legislatura, tipo de sesión (Pleno/comisión), fechas, sesiones secretas excluidas y fecha de publicación del Diario.
- «Ficha», «síntesis» y «tono» son términos genéricos en español; arriba se dan los equivalentes técnicos según el uso concreto. Sin saber si «tono» es editorial, emocional o de postura, no debe elegirse uno solo.
- Algunas referencias canónicas (Grice, Hall, Fairclough, Martin & White, Hajer, Graves) son libros/capítulos, no artículos de revista; se citan como tales.
- La literatura española de verificación es más reciente y descriptiva (adComunica 2021; Zer 2024; Comunicación y Sociedad 2025) que la anglosajona experimental (Political Communication, Communication Research).

## Sources (index, leídas 2026-12-28; URLs verbatim de resultados de búsqueda)

- ParlaMint: https://pmc.ncbi.nlm.nih.gov/articles/PMC8807381/
- ParlaMintCAT: http://journal.sepln.org/sepln/ojs/ojs/index.php/pln/article/download/6548/3948
- ParlSpeech V2: https://christian-rauh.eu/publications.html
- Proksch & Slapin AJPS 2012: https://ideas.repec.Org/a/wly/amposc/v56y2012i3p520-537.html
- Slapin & Proksch EU Politics 2010: https://econpapers.repec.org/article/saeeeupol/v_3a11_3ay_3a2010_3ai_3a3_3ap_3a333-357.htm
- Proksch & Slapin BJPS 2010: http://www.wordfish.org/uploads/1/2/9/8/12985397/bjps_2010_position_taking_in_ep_speeches.pdf
- Ilie parliamentary discourse: https://www.researchgate.net/publication/303459695_Parliamentary_Discourse
- Fuentes Rodríguez Tonos: https://www.um.es/tonosdigital/znum25/secciones/estudios-11c-catalina_fuentes,_(2013,_tonos_25).htm
- Fuentes Rodríguez & Brenes Peña Signos 2022: http://www.scielo.cl/pdf/signos/v55n108/0718-0934-signos-55-108-61.pdf
- Novo-Arbona RECP: https://recyt.fecyt.es/index.php/recp/article/view/115324
- Leskinen et al. prosopography: https://seco.cs.aalto.fi/publications/2021/leskinen-et-al-mps-2021.pdf
- Diario de Sesiones, Revista de las Cortes Generales: https://revista.cortesgenerales.es/rcg/article/download/84/148
- Graves 2016: https://www.poynter.org/fact-checking/2016/who-decides-whats-true-in-politics-a-history-of-the-rise-of-political-fact-checking/
- ClaimBuster / check-worthiness: https://pmc.ncbi.nlm.nih.gov/articles/PMC10280541/
- Zeng et al. automated fact-checking survey: https://www.researchgate.net/publication/355123726_Automated_fact-checking_A_survey
- García Vivero & López García adComunica 2021: https://www.e-revistes.uji.es/index.php/adcomunica/article/download/5506/6335?inline=1
- Hidalgo-Cobo et al. Zer 2024: https://ojs.ehu.eus/index.php/Zer/article/download/26104/24134
- Ventura-Salom & Gelado Marcos 2025: https://classic.scielo.org.mx/pdf/comso/v22/0188-252X-comso-22-e8900.pdf
- Walter et al. Political Communication 2020: https://www.tandfonline.com/doi/full/10.1080/10584609.2019.1668894?cookieSet=1
- Bowen 2009: https://lukecunningham.myblog.arts.ac.uk/files/2023/01/Bowen-2009-Document-Analysis-as-Qualitative-Method.pdf
- Budget credibility 2024: https://ideas.repec.org/a/vrs/seejeb/v19y2024i2p119-135n1008.html
- Budget transparency review 2022: https://ccpa-journal.eu/index.php/ccpa/article/download/296/142/
- Entman 1993: https://fbaum.unc.edu/teaching/articles/J-Communication-1993-Entman.pdf
- van Dijk 2006: https://www.scribd.com/document/736913936/Teun-a-Van-Dijk-2006-Ideology-and-Discourse-Analysis
- CADS Baker et al.: https://en.wikipedia.org/wiki/Corpus-assisted_discourse_studies
- Hajer / discourse coalitions / Leifeld & Haunss: http://eprints.gla.ac.uk/121163/7/121163.pdf
- Hall encoding/decoding: https://www.researchgate.net/publication/373241197_EncodingDecoding
- Vargo, Guo & Amazeen 2018: https://journals.sagepub.com/doi/10.1177/1461444817712086?cookieSet=1
- Strömbäck 2008: https://www.academia.edu/35071183/Four_Phases_of_Mediatization_An_Analysis_of_the_Mediatization_of_Politics
- Abercrombie & Batista-Navarro 2020: https://www.researchgate.net/publication/338556956_Sentiment_and_position-taking_analysis_of_parliamentary_debates_a_systematic_literature_review
- Abercrombie & Batista-Navarro 2022 stance: https://researchportal.hw.ac.uk/en/publications/policy-focused-stance-detection-in-parliamentary-debate-speeches/
- Appraisal Martin & White: https://link.springer.com/article/10.1007/s10579-010-9135-7
- Strategic ambiguity 2025: https://academic.oup.com/ct/article/35/2/96/8024232
- Dogwhistles / plausible deniability: https://link.springer.com/article/10.1007/s11245-026-10405-6
