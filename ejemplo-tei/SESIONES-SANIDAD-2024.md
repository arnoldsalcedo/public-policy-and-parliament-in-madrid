# Sesiones de la Comisión de Sanidad en 2024 — enumeración y corpus ParlaMint (staging)

Enumeración realizada el 2026-12-28 contra el buscador oficial de sesiones de
la XIII Comisión de Sanidad (Asamblea de Madrid), páginas 3, 4 y 5 leídas ese
día (rastreo: 2026-12-28 20:59–21:00 UTC; 101 resultados en total). El listado
es descendente y contiguo en el tramo: tras la sesión del 03-02-2025 y la Mesa
y Portavoces del 28-01-2025 viene la sesión del 02-12-2024, y tras la sesión
del 05-02-2024 y la Mesa y Portavoces del 30-01-2024 pasa a la sesión del
04-12-2023. Excluidas las reuniones de Mesa y Portavoces (22-11, 24-10, 14-10,
07-10, 10-09, 10-06, 23-05, 13-05, 06-05, 22-04, 08-04, 21-03, 11-03, 22-02,
12-02 y 30-01 de 2024), el denominador completo de 2024 es **15 sesiones**,
todas en lunes; no consta ninguna extraordinaria en el listado contiguo (el
campo Tipo no se extrae en la lectura de texto para las sesiones anteriores a
2026; las Mesa y Portavoces del tramo figuran como ORDINARIA).

Resultado: **15 de 15 codificadas; ninguna faltante.** Las 15 tienen número de
Diario asignado en el buscador oficial y PDF oficial descargado de la
mediateca (manifiesto local de descargas, con URL de ficha y de adjunto por
sesión al final). El enlace directo del buscador
(`https://sanida-xiii.asambleamadrid.es/static/doc/publicaciones/XIII-DS-<num>.pdf`)
devolvió HTTP 403 a la descarga automática el 2026-12-28 para los 15 números;
los PDF usados son los adjuntos oficiales de la mediateca ya descargados en
local, verificados por número de Diario y fecha en el propio documento.

## Tabla de sesiones 2024

| N.º | Fecha | Diario de Sesiones | Turnos | Palabras | Intervención/réplica/dúplica | Relaciones @corresp | Eventos | Estado |
|---:|---|---|---:|---:|---|---:|---:|---|
| 1 | 05-02-2024 (lunes) | DD.SS. 124 | 108 | 26.974 | 67/33/8 | 44 | 13 | Codificada |
| 2 | 19-02-2024 (lunes) | DD.SS. 145 | 119 | 21.989 | 84/21/14 | 43 | 7 | Codificada |
| 3 | 04-03-2024 (lunes) | DD.SS. 154 | 130 | 21.790 | 109/12/9 | 27 | 26 | Codificada |
| 4 | 18-03-2024 (lunes) | DD.SS. 175 | 112 | 29.973 | 90/15/7 | 25 | 12 | Codificada |
| 5 | 01-04-2024 (lunes) | DD.SS. 186 | 106 | 17.398 | 76/18/12 | 38 | 10 | Codificada |
| 6 | 15-04-2024 (lunes) | DD.SS. 207 | 100 | 12.515 | 73/16/11 | 33 | 9 | Codificada |
| 7 | 06-05-2024 (lunes) | DD.SS. 219 | 86 | 18.101 | 40/41/5 | 23 | 18 | Codificada |
| 8 | 20-05-2024 (lunes) | DD.SS. 238 | 115 | 25.806 | 41/65/9 | 55 | 11 | Codificada |
| 9 | 03-06-2024 (lunes) | DD.SS. 250 | 122 | 16.363 | 83/25/14 | 45 | 11 | Codificada |
| 10 | 17-06-2024 (lunes) | DD.SS. 270 | 112 | 30.141 | 95/7/10 | 23 | 25 | Codificada |
| 11 | 16-09-2024 (lunes) | DD.SS. 284 | 78 | 18.770 | 70/4/4 | 11 | 8 | Codificada |
| 12 | 14-10-2024 (lunes) | DD.SS. 315 | 130 | 32.124 | 103/18/9 | 25 | 9 | Codificada |
| 13 | 21-10-2024 (lunes) | DD.SS. 326 | 119 | 25.206 | 93/11/15 | 31 | 12 | Codificada |
| 14 | 04-11-2024 (lunes) | DD.SS. 330 | 100 | 15.475 | 71/15/14 | 35 | 10 | Codificada |
| 15 | 02-12-2024 (lunes) | DD.SS. 366 | 127 | 24.787 | 101/14/12 | 32 | 17 | Codificada |

Totales: **1664 turnos, 337.412 palabras habladas**
(1196 intervención, 315 réplica,
153 dúplica), 490 relaciones @corresp y 198
eventos (incident/vocal/gap). Palabras = texto hablado en los `seg`, sin
encabezados de orador, pie editorial ni acotaciones.

## Archivos por sesión (staging, misma convención que 2026)

Por cada sesión, en esta carpeta: `diario-<num>-<fecha>-comision-sanidad.xml`
(componente TEI), `.ana.xml` (anotación lingüística), `-en.xml` (traducción
automática al inglés), `.conllu`, `.vert`, `-meta.tsv` y `.registry`
(derivados desde la .ana). PDF y texto en `pdf/` y `txt/`; scripts del lote
en `scripts/`. Nada se ha escrito en el repo: pendiente de integración en
`ejemplo-tei/` y de registro de personas en la raíz `ParlaMint-ES-MAD.xml`.

## Método (el de 2026, sin capas propias nuevas)

1. Texto del Diario con `pdftotext -layout`.
2. `convertir_diario_tei.py` del repo (solo lectura): componente ParlaMint,
   `debateSection` por punto del orden del día, turno con rol
   (#chair/#guest/#regular) y tipo según la secuencia de pregunta oral
   (#turno.intervencion/#turno.replica/#turno.duplica), horas de apertura y
   levantamiento del Diario y URL de la mediateca en `recordingStmt`.
3. Capa mínima generalizada en `scripts/capa_minima_general.py` (la del repo,
   `aplicar_capa_minima.py`, está fijada al Diario 737 y a la raíz): @corresp
   en cada turno sustantivo de pregunta oral al turno al que responde y
   acotaciones como eventos (Pausa -> incident pause; Rumores -> vocal
   murmuring; Risas -> vocal laughter; Aplausos -> incident sound; palabras
   no percibidas -> gap inaudible; apertura/cierre/suspensión/reanudación ->
   incident entering/leaving/break), con recuento de palabras y tagsDecl.
4. Validación de cada sesión contra `ParlaMint-TEI.rng`: 15/15 VÁLIDO.
5. Anotación .ana con `anotar_linguistico_ana.py` (spaCy es_core_news_sm) y
   validación contra `ParlaMint-TEI.ana.rng` (ver nota de lemas).
6. Derivados CoNLL-U/vertical/meta/registry con
   `convertir_tei_derivados.py` desde la .ana, con `--raiz` la raíz actual.
7. Traducción al inglés con `traducir_diario_tei_en.py` (OPUS-MT,
   `--beam 1` por velocidad en lote, como en el cierre de 2026; el Diario 737
   se tradujo con el beam por defecto) y validación contra
   `ParlaMint-TEI.rng`.

## Límites declarados

- **Lemas con espacio final:** spaCy da en algunos tokens lemas como
  «buscar- », inválidos contra `ParlaMint-TEI.ana.rng`
  (normalized-space.string); `scripts/fijar_ana.py` los recorta tras anotar.
  Sin ese recorte fallaban las .ana de los Diarios 175, 250 y 284 (y habrían
  fallado 270 y 315).
- **Roles del conversor:** #guest solo para encabezados con «DIRECTOR»;
  comparecientes con otro cargo (viceconsejera, presidentes de asociaciones,
  representantes, investigadora, médico/profesor) quedan #regular, y
  vicepresidente/secretaria también #regular (solo PRESIDENT* es #chair).
  En consecuencia, en los Diarios 219 y 238 (presidencia del vicepresidente)
  los turnos de presidencia cuentan como bando #regular en la secuencia de
  pregunta oral y las réplicas salen infladas (41 y 65). Es el comportamiento
  del conversor de 2026 (también hay #vicepresidenta #regular en 2026); no se
  ha bifurcado el conversor en staging.
- **Comparecencias con expediente C-…(XIII)/2023** (Diario 124: C-1191(XIII)/2023
  y C-1026(XIII)/2023) no abren `debateSection` propia con la regex del
  conversor y quedan dentro de la sección anterior; las C-…/2024 sí abren
  sección. En los Diarios 124–207 el `head` de ruegos y preguntas arrastra el
  número de página impresa (p. ej. «Ruegos y preguntas 5760»).
- Las acotaciones dentro de `head` de sección (presentación de presidencia)
  quedan sin segmentar como eventos, como en el Diario 737.
- Sin tiempos por turno: solo apertura/levantamiento y la página de
  visionado de la mediateca, sin `start=` estimado.
- Traducción automática con errores típicos de NMT y sin postproceso de
  nombres propios; la versión española es la de referencia.

## Personas nuevas no registradas en la raíz actual

Oradores distintos en 2024: 42. La raíz actual
(`ParlaMint-ES-MAD.xml`, 166 personas al leerla el 2026-12-28;
otros agentes la están cerrando) no registra a estos 15 `xml:id`
(turnos en 2024 entre paréntesis en la tabla). Incluye cargos genéricos
(vicepresidente, secretaria y la errata «secretria» del Diario 315, conservada
tal cual) y comparecientes con cargo en el identificador, como en 2026.

| `xml:id` | Turnos 2024 |
|---|---:|
| `figuera-alvarez` | 25 |
| `investigadora-en-la-escuela-andaluza-de-salud-publica-pereira-iglesias` | 2 |
| `medico-y-profesor-de-psiquiatria-en-la-universidad-autonoma-de-madrid-poveda-de-agustin` | 5 |
| `perez-quislant` | 9 |
| `presidenta-de-alcer-madrid-martin-crespo-garcia` | 3 |
| `presidenta-de-la-plataforma-de-pacientes-de-la-fundacion-espanola-del-corazon-san-saturnino-pecina` | 3 |
| `presidente-de-honor-de-la-asociacion-juntos-venceremos-ela-esclerosis-lateral-amiotrofica-murillo-seral` | 2 |
| `presidente-de-la-asociacion-espanola-de-sindrome-de-rett-zurita-torres` | 3 |
| `presidente-de-la-federacion-espanola-de-asociaciones-de-pacientes-alergicos-y-con-enfermedades-respiratorias-pastor-sanz` | 5 |
| `presidente-de-la-sociedad-madrilena-de-medicina-de-familia-y-comunitaria-cotillas-rodero` | 3 |
| `representante-de-la-fundacion-lukiss-paramio-valtierra` | 4 |
| `secretaria` | 3 |
| `secretria` | 1 |
| `viceconsejera-de-sanidad-gutierrez-barreno` | 5 |
| `vicepresidente` | 107 |

## Fuentes (oficiales, leídas el 2026-12-28)

- Buscador de sesiones, XIII Comisión de Sanidad, página 3 (09-06-2025 a
  02-12-2024), página 4 (22-11-2024 a 08-04-2024) y página 5 (01-04-2024 a
  12-09-2023; incluye el salto de 05-02-2024 a 04-12-2023):
  <https://sanida-xiii.asambleamadrid.es/actividad/sesiones> (paginación con
  `paramSesionesNumeroDePagina=3|4|5` y legislatura 13, como en
  SESIONES-SANIDAD-2026.md).
- Fichas de la mediateca y adjuntos oficiales (Diario PDF) por sesión:
- 2024-02-05: <https://mediateca.asambleamadrid.es/watch?id=NzgxYTcyNDQtZmViNS00YjA3LWEwY2MtNTA4ZjU5ODBiMjg5> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11029.pdf>)
- 2024-02-19: <https://mediateca.asambleamadrid.es/watch?id=YWVhYTE1YmItNzA5Zi00NGE5LTkxY2YtMGU0NWRiYmIxOWQ5> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11080.pdf>)
- 2024-03-04: <https://mediateca.asambleamadrid.es/watch?id=OGExYjU2N2MtMDBmOS00MTFjLTlmMDctNWMwOGQ1Y2YyMGU4> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11121.pdf>)
- 2024-03-18: <https://mediateca.asambleamadrid.es/watch?id=NmY1ZjAwNWQtMTUxOS00MGY0LThjN2UtZGIxOTNjMDFlOTUy> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11216.pdf>)
- 2024-04-01: <https://mediateca.asambleamadrid.es/watch?id=NjMzMWVhZmYtMGQwOC00MWIzLThiZWYtZmMxNjM5N2M1OWU2> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11253.pdf>)
- 2024-04-15: <https://mediateca.asambleamadrid.es/watch?id=NDcwZDhhNDMtZWQ4Ni00MjBhLTg3MTAtOTg3YmRkZjA5NmNj> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11305.pdf>)
- 2024-05-06: <https://mediateca.asambleamadrid.es/watch?id=NDBkMGM2OGUtM2YxNy00MmM0LWIyYjYtNjQ1NWU0NGI2MDI2> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11362.pdf>)
- 2024-05-20: <https://mediateca.asambleamadrid.es/watch?id=ZjdjNTM0OGUtNWEzNC00ODE5LWJhNTMtZGUxYWI3MzdmMzY3> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11416.pdf>)
- 2024-06-03: <https://mediateca.asambleamadrid.es/watch?id=ZTM2MTM5ZTAtZTQxNy00YTkwLWEwNmQtMWQ2YTZiNmI5OTJm> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11482.pdf>)
- 2024-06-17: <https://mediateca.asambleamadrid.es/watch?id=ZTk5NGNjM2UtMzAyMS00NmNlLWJiNmQtMTZlMDM1OTM1ZDEz> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11523.pdf>)
- 2024-09-16: <https://mediateca.asambleamadrid.es/watch?id=YjdiM2U3NWQtYjQ1NC00NWM4LTkxZjMtMTNjYjEwNGFmZGYy> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11612.pdf>)
- 2024-10-14: <https://mediateca.asambleamadrid.es/watch?id=OWJjZTM4OGEtZDE1ZC00MTM2LWE4N2YtMzU1Y2UyZmI2N2Iz> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11747.pdf>)
- 2024-10-21: <https://mediateca.asambleamadrid.es/watch?id=YTgzMTAxZDUtMWFkMC00M2UyLWI5NDEtNDJhYjFiMjgzZTFh> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11782.pdf>)
- 2024-11-04: <https://mediateca.asambleamadrid.es/watch?id=MDc2MTlkOWItNDkwZS00MWU4LTgyNGQtNjU3M2NiOTg4Mzgz> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11814.pdf>)
- 2024-12-02: <https://mediateca.asambleamadrid.es/watch?id=NWY3MGEzYTAtZjk1MC00M2E4LWIwOTItNzJlMjRjZWQ2ZTAx> (Diario adjunto: <https://mediateca.asambleamadrid.es/f/attachments/11956.pdf>)
