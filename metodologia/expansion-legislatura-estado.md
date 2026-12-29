# Expansión TEI a toda la XIII Legislatura — estado

Inicio: 2026-12-29. Objetivo: mismo proceso ParlaMint por defecto de la
Comisión de Sanidad (49/50 sesiones) para todos los plenos y comisiones
con Diario de Sesiones desde el 13-06-2023. Solo ParlaMint por defecto;
la skill `analisis_intervencion_parlamentaria` no se toca.

## Denominador (enumeración mediateca, 2026-12-29)

Búsqueda mediateca `legs_id=355` (XIII Legislatura) sin filtro de órgano:
**1.056 fichas en 71 páginas**. Incluye sesiones sin Diario aún
(diciembre 2026: pleno 17/18-12 y comisiones 15/16-12, solo subtítulos
WebVTT; no se codifican desde crónica/subtítulos), ruedas de prensa y
Mesa/Portavoces si las hubiera. Diario más alto localizado al enumerar:
XIII-DS-919 (15-12-2026, Digitalización). El denominador de sesiones
con Diario y el desglose por órgano se cierran al completar la descarga
y cruzar con el manifiesto; Sanidad ya codificada: 49/50 (Diario 672
no descargable, declarado).

Descarga: `scripts/descargar_diarios_legislatura.py`, secuencial con
pausa de 1 s, manifiesto con SHA-256; ante 403/429 se detiene sin
rodear el bloqueo. Ritmo observado ≈8 fichas/min: la descarga completa
lleva del orden de 2 h.

## Pipeline generalizado (commit cea1394)

- `ejemplo-tei/convertir_diario_tei.py`: normaliza encabezados de pleno
  («desde los escaños» duplicaba oradores: DS-857 pasa de 77 a 50),
  roles de Gobierno (`#guest`: consejeros, Presidencia de la Comunidad)
  y Mesa (`#chair`: vicepresidencias/secretarías), secciones I-/M-,
  enmiendas a la totalidad y tomas en consideración, e identificadores
  genéricos de Mesa con sufijo de órgano fuera de Sanidad
  (`#presidente-pleno`) para que no colisionen entre órganos.
  Regresión Sanidad DS-737 intacta: 88 turnos, 65/13/10.
- `scripts/procesar_lote.py`: lote reanudable por CSV de sesiones,
  TEI válido → .ana válido → derivados → traducción EN beam 1 válida,
  estado por sesión, un fallo no detiene el lote.
- `scripts/construir_raiz_general.py`: raíz teiCorpus desde cualquier
  conjunto de sesiones, registro de personas ampliado solo con
  evidencia (sexo `U` sin evidencia), auditoría de `@who` sin registro,
  validación RNG antes de escribir. Reproduce la raíz de Sanidad:
  49 sesiones, 198 personas, 5.014 turnos, válida e idempotente.
  Orden correcto: convertir → raíz → derivados → base de datos
  (el `-meta.tsv` se genera desde la raíz).

## Benchmark y estimación honesta

448 palabras/s secuencial (MT 76 %, spaCy 18 %). La VM tiene cuota
efectiva ~1,5 CPU: 4 workers fueron más lentos que 1. Volumen estimado
≈23 M palabras (≈760 comisiones + ≈110 plenos): **14–15 h de proceso**
en esta máquina, más la descarga. Por eso la expansión corre por
tandas reanudables con commits por lote; este documento se actualiza
con conteos hecho/pendiente/bloqueo por órgano en cada tanda.

## Pendiente al abrir la expansión

1. Completar descarga y denominador por órgano (con/sin Diario).
2. Procesar todas las sesiones nuevas por tandas y copiarlas a
   `ejemplo-tei/` con commits por lote.
3. Raíz actualizada con todas las sesiones y registro ampliado;
   regenerar derivados `-meta.tsv` tras la raíz.
4. Base de datos etiquetada regenerada con campo órgano y claves
   compuestas sesión/turno (temática solo donde aplica: Sanidad).
5. Sesiones sin Diario o no descargables: declaradas, sin codificar.

## Criterio de integración (decisión de Rojo, 29-12-2026)

Repo público ligero y consultable por otro agente: base de turnos partida por órgano/año en git con índice maestro, TEI/traducción/metadatos/scripts/informes en git, derivados pesados (.ana/.conllu/.vert) como assets de release por órgano (primera: derivados-v1). Sanidad conserva derivados en git para no romper enlaces.
