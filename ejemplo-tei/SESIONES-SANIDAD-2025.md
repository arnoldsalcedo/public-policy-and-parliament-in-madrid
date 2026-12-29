# Sesiones de la Comisión de Sanidad en 2025 — enumeración y codificación ParlaMint

Enumeración realizada el 2026-12-28 contra el buscador oficial de sesiones
de la XIII Comisión de Sanidad (Asamblea de Madrid), páginas 2 y 3 leídas
ese día (rastreo: 2026-12-28 20:48 y 20:59 UTC; «mostrando 21-40 de 101»
y «41-60 de 101 resultados»). El listado es descendente y contiguo: tras la
sesión del 02-02-2026 y la Mesa y Portavoces del 26-01-2026 pasa a la del
01-12-2025, y tras la Mesa y Portavoces del 28-01-2025 pasa a la sesión del
02-12-2024. Excluidas las reuniones de Mesa y Portavoces (28-01, 10-02,
24-02, 10-03, 31-03, 11-04, 28-04, 12-05, 26-05, 09-06, 08-09, 29-09,
13-10, 27-10 y 24-11-2025; no son sesiones de la Comisión), el denominador
completo de 2025 es **15 sesiones**, todas en lunes. No consta ninguna
extraordinaria: el buscador marca ORDINARIA en las sesiones de septiembre
a diciembre; en las de febrero a junio el listado leído no muestra el campo
tipo (ni en la del 16-06-2025), sin que conste marca de extraordinaria en
ninguna. En enero no hubo sesión (solo Mesa el 28-01) y entre el 16-06 y
el 15-09 consta el receso de verano (Mesa el 08-09).

## Tabla de sesiones 2025

Turnos y palabras habladas en `seg` (sin encabezados, pie editorial ni
acotaciones convertidas en eventos). Tipo de turno:
intervención/réplica/dúplica. Relaciones: `@corresp` de respuesta.

| Diario | Fecha | Diario de Sesiones | Secciones | Turnos | Palabras | Interv./répl./dúpl. | Relaciones | Estado |
|---:|---|---|---:|---:|---:|---|---:|---|
| 396 | 03-02-2025 (lunes) | DD.SS. 396 | 9 | 98 | 21.480 | 79/10/9 | 25 | Codificada |
| 417 | 17-02-2025 (lunes) | DD.SS. 417 | 9 | 126 | 21.519 | 103/17/6 | 22 | Codificada |
| 429 | 03-03-2025 (lunes) | DD.SS. 429 | 10 | 126 | 31.056 | 102/12/12 | 30 | Codificada |
| 449 | 17-03-2025 (lunes) | DD.SS. 449 | 8 | 134 | 23.943 | 85/37/12 | 55 | Codificada |
| 470 | 07-04-2025 (lunes) | DD.SS. 470 | 9 | 86 | 18.841 | 69/11/6 | 23 | Codificada |
| 480 | 21-04-2025 (lunes) | DD.SS. 480 | 10 | 107 | 19.154 | 85/14/8 | 29 | Codificada |
| 492 | 05-05-2025 (lunes) | DD.SS. 492 | 9 | 85 | 12.612 | 60/17/8 | 30 | Codificada |
| 513 | 19-05-2025 (lunes) | DD.SS. 513 | 10 | 108 | 26.959 | 88/12/8 | 26 | Codificada |
| 525 | 02-06-2025 (lunes) | DD.SS. 525 | 10 | 90 | 14.268 | 65/13/12 | 32 | Codificada |
| 547 | 16-06-2025 (lunes) | DD.SS. 547 | 12 | 113 | 22.970 | 87/12/14 | 34 | Codificada |
| 561 | 15-09-2025 (lunes) | DD.SS. 561 | 7 | 94 | 24.472 | 84/5/5 | 13 | Codificada |
| 583 | 06-10-2025 (lunes) | DD.SS. 583 | 11 | 101 | 15.921 | 73/14/14 | 37 | Codificada |
| 603 | 20-10-2025 (lunes) | DD.SS. 603 | 9 | 134 | 33.567 | 88/28/18 | 49 | Codificada |
| 615 | 03-11-2025 (lunes) | DD.SS. 615 | 9 | 118 | 22.404 | 85/27/6 | 29 | Codificada |
| 646 | 01-12-2025 (lunes) | DD.SS. 646 | 6 | 78 | 16.266 | 67/6/5 | 14 | Codificada |

Resultado: **15 de 15 codificadas; ninguna faltante.** Las 15 tienen número
de Diario asignado en el buscador oficial y PDF oficial descargado; no hay
sesiones sin Diario que declarar en 2025.

Totales 2025: **1.598 turnos** (1.220 intervención, 235 réplica, 143
dúplica), **325.432 palabras habladas**, 448 relaciones `@corresp`, 134
acotaciones como eventos (`incident`/`vocal`/`gap`, incluidas
apertura/cierre), 138 secciones (15 apertura, 94 PCOC, 11 comparecencias
C-, 3 PNL y 15 ruegos y preguntas, por los `head`) y 42
oradores distintos (`@who`).

## Archivos por sesión (staging, misma convención que 2026)

Por cada Diario, en esta carpeta: `diario-<num>-<fecha>-comision-sanidad.xml`
(TEI), `.ana.xml` (anotación lingüística), `-en.xml` (traducción automática
al inglés), `.conllu`, `.vert`, `-meta.tsv` y `.registry` (derivados desde
`.ana`, con `--raiz` la raíz actual del repo y `--registro`). Además:
`diarios/` (PDF oficiales), `txt/` (`pdftotext -layout`), `sesiones.tsv`
(número, fecha, URL de mediateca, URL del adjunto y SHA-256 del manifiesto)
y `scripts/` (pipeline por sesión, capa mínima genérica, arreglo de lemas,
logs por etapa y `estadisticas.tsv`). Nada se escribió en el repo: los
scripts y esquemas de `ejemplo-tei/` se usaron en solo lectura.

## Método (el de 2026, sin capas propias nuevas)

1. Enumeración en el buscador oficial (arriba), reconciliada con la
   mediateca: la descarga local de la mediateca
   (`descargas/mediateca-asamblea-madrid-gbody364-legs355/`, 2026-12-21,
   manifiesto con SHA-256) contiene exactamente las 15 sesiones de 2025
   enumeradas, con el mismo número de Diario; de ahí salen los PDF
   oficiales usados (`diarios/`). El PDF del buscador
   (`sanida-xiii.asambleamadrid.es/static/doc/publicaciones/XIII-DS-396.pdf`)
   devolvió HTTP 403 (cortafuegos Sucuri) a la descarga directa el
   2026-12-28; no hizo falta, porque el adjunto oficial de la mediateca ya
   constaba descargado y verificado por SHA-256.
2. `pdftotext -layout` y `convertir_diario_tei.py` con `--organo "Comisión
   de Sanidad"`, `--fuente-url` y `--mediateca-url` la ficha de la mediateca
   (sin horas ni tiempos por turno, como en la tanda 2026 salvo el 737).
3. Capa mínima de sesión (`scripts/capa_minima_sesion.py`, adaptación
   genérica de la parte de sesión de `aplicar_capa_minima.py`, que en el
   repo está fija al Diario 737 y a la raíz): apertura/cierre como
   `incident entering/leaving`, `(Pausa.)`/`(Rumores.)`/palabras no
   percibidas como `incident pause`/`vocal murmuring`/`gap inaudible`, y
   `@corresp` en secciones PCOC/PCOP (respuesta → formulación, réplica →
   último turno compareciente, dúplica → último turno de quien pregunta;
   continuación tras aviso de presidencia → también a su turno anterior;
   presidencia sin `@corresp`). La parte de raíz (cargo/mandato/
   sustituciones) no se aplicó: la raíz no se toca desde staging.
4. Validación de cada TEI contra `ParlaMint-TEI.rng`: **15/15 VÁLIDO**.
5. Anotación `.ana` con `anotar_linguistico_ana.py` (spaCy
   `es_core_news_sm`): 11.815 frases, 325.306 palabras, 39.799 signos,
   13.158 entidades y 365.105 dependencias UD en total. Validación contra
   `ParlaMint-TEI.ana.rng`: **15/15 VÁLIDO**, tras
   `scripts/fix_ana_lemmas.py` (4 lemas de spaCy con espacio final —
   «buscar- », «-es », «recordar- », «incluyo » en 417/429/492 — rompían el
   patrón `normalized-space.string`; solo se colapsan espacios).
6. Derivados CoNLL-U/vertical/TSV/registry desde `.ana` con
   `convertir_tei_derivados.py --registro`: 15/15 generados.
7. Traducción automática al inglés con `traducir_diario_tei_en.py`
   (OPUS-MT, `--beam 1`, como la tanda 2026 en curso): 12.422 frases
   traducidas (11.128 únicas), 315.208 palabras en `seg`. Validación
   contra `ParlaMint-TEI.rng`: **15/15 VÁLIDO**. Nota de ejecución: el
   script se invocó vía `scripts/traducir_en_lote.py`, que solo sube el
   tamaño de lote de inferencia (batch 32; 64 en el Diario 492) y baja
   `intra_threads` a 1 — mismo modelo, beam, segmentación y salida del
   script, que no expone `--batch`; con los valores por defecto
   (batch 16, intra 2) la inferencia se atascaba bajo la contención de
   CPU de las tandas en paralelo (>300 s de CPU sin terminar una sesión,
   frente a ~21 s de CPU con lote 64 en el Diario 492).

## Personas nuevas no registradas en la raíz actual

Contra la raíz `ParlaMint-ES-MAD.xml` leída el 2026-12-28 (166 personas en
`listPerson`; otros agentes la están cerrando, puede cambiar): de los 42
`@who` de 2025, 30 ya constan y **12 no constan** y habrá que registrarlas
al integrar 2025 (Diario entre paréntesis):

- `director-gerente-del-summa-112-munoz-sahagun` (417)
- `directora-general-de-salud-digital-ruiz-hombrebueno` (603)
- `expresidente-de-la-asociacion-espanola-de-cuidados-paliativos-del-hospital-universitario-fundacion-jimenez-diaz-gandara-del-castillo` (429)
- `figuera-alvarez` (396, 429, 449, 470, 480) — diputada/o, sin registro en la raíz
- `miembro-del-grupo-de-trabajo-sanitario-de-la-alianza-por-el-sueno-y-presidente-de-la-sociedad-espanola-de-patologia-dual-roncero-alonso` (603)
- `presidenta-de-la-asociacion-voz-postaborto-puente-moreno` (396) y
  `presidenta-de-la-asociacion-voz-postparto-puente-moreno` (396): misma
  compareciente, dos encabezados del Diario («POSTABORTO»/«POSTPARTO»); se
  conservan tal cual, como la errata de Rodríguez Roiloa en 737.
- `presidenta-de-la-confederacion-espanola-de-alzheimer-y-otras-demencias-almagro-cabrera` (513)
- `presidenta-de-la-plataforma-de-organizaciones-de-pacientes-escobar-manero` (547)
- `presidente-de-la-asociacion-espanola-contra-el-cancer-en-madrid-salaverri-aguilar` (429)
- `representante-de-la-asociacion-de-vecinos-y-consumidores-de-las-aguilas-valiente-perez` (646)
- `secretaria` (615): encabezado genérico de la Mesa, sin nombre en el Diario.

## Límites declarados

- Roles `@ana` tal como los asigna el conversor de 2026 sin tocar:
  presidencia `#chair` por prefijo «PRESIDENT» (también presidentas/es de
  asociaciones comparecientes), compareciente `#guest` solo si el
  encabezado contiene «DIRECTOR» (el resto de comparecientes y la
  vicepresidenta/secretaria quedan `#regular`). Tipo de turno
  réplica/dúplica solo en preguntas orales PCOC/PCOP; comparecencias y PNL
  quedan `intervencion`, como en 2026.
- Quedan 42 `(Pausa.)` dentro de `head` de sección, absorbidos con la
  presentación de presidencia (mismo límite declarado en 737), y
  `(Risas.)` (4) y `(Aplausos.)` (1) dentro del texto de los `seg`: la capa
  mínima de 2026 no los convierte y no se añadió capa nueva.
- `pb` recoge la última página impresa vista antes del turno (puede ir una
  página por detrás), como en 2026. Sin tiempos por turno ni horas de
  apertura/cierre en `recordingStmt`: solo el enlace de visionado.
- La traducción automática contiene errores típicos de NMT y sin
  postproceso de nombres propios; la versión española es la de referencia.

## Fuentes (oficiales, leídas el 2026-12-28)

- Buscador de sesiones, XIII Comisión de Sanidad, página 2 (16-03-2026 a
  16-06-2025): <https://sanida-xiii.asambleamadrid.es/actividad/sesiones?p_p_id=es_satec_liferay_asamblea_BuscadorSesionesPortlet_INSTANCE_KsXcDMcablYB&p_p_lifecycle=0&p_p_state=normal&p_p_mode=view&_es_satec_liferay_asamblea_BuscadorSesionesPortlet_INSTANCE_KsXcDMcablYB_paramSesionesNumeroDePagina=2&_es_satec_liferay_asamblea_BuscadorSesionesPortlet_INSTANCE_KsXcDMcablYB_paramSesionesFormValues=SSSSPPPPparamSesionesLegislaturaSSSSVVVVPPPP13SSSSPPPPparamSesionesFechaInicioSSSSVVVVPPPP11-07-2023>
- Buscador de sesiones, página 3 (09-06-2025 a 02-12-2024; incluye el salto
  28-01-2025 → 02-12-2024): misma URL con `paramSesionesNumeroDePagina=3`.
- Mediateca, descarga local verificada por SHA-256 (manifiesto en
  `descargas/mediateca-asamblea-madrid-gbody364-legs355/manifiesto.csv`):
  fichas y adjuntos PDF por sesión en `sesiones.tsv`.

## Estado de cierre

Cerrado el 2026-12-29: 15/15 sesiones con los 7 archivos por sesión
(105 archivos `diario-*`), TEI 15/15 válido contra `ParlaMint-TEI.rng`,
`.ana` 15/15 válido contra `ParlaMint-TEI.ana.rng`, derivados 15/15 desde
`.ana` y `-en.xml` 15/15 válido contra `ParlaMint-TEI.rng`. Pendiente solo
la integración en el repo (raíz: registrar las 12 personas nuevas y añadir
los componentes), fuera de este staging.
