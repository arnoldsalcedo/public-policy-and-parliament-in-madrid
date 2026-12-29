# Sesiones de la Comisión de Sanidad en 2023 — enumeración y codificación

Tramo: 13-06-2023 (constitución de la XIII Legislatura) a 31-12-2023.
Enumeración realizada el 2026-12-28 contra el buscador oficial de sesiones
de la XIII Comisión de Sanidad (Asamblea de Madrid), páginas 5 y 6 leídas
ese día (resultados 81-101 de 101; el listado es descendente y contiguo:
tras la sesión del 04-12-2023 y la Mesa y Portavoces del 23-11-2023 baja
hasta la sesión del 11-07-2023, último resultado, y la siguiente sesión
es la del 05-02-2024). Excluidas las reuniones de Mesa y Portavoces
(12-09, 21-09, 05-10, 03-11 y 23-11-2023; no son sesiones de la
Comisión), el denominador completo de 2023 es **6 sesiones**. Ninguna
consta como extraordinaria en el buscador (las entradas de sesión de
2023 no llevan campo «Tipo»; las de Mesa y Portavoces figuran ORDINARIA).
La mediateca (búsqueda Comisión de Sanidad, XIII Legislatura, descargada
el 2026-12-21: 50 sesiones) recoge las mismas 6 sesiones de 2023, sin
ninguna más: denominador reconciliado entre buscador oficial y mediateca.

## Tabla de sesiones 2023

| N.º | Fecha | Diario de Sesiones | Turnos (`u`) | Palabras habladas | Estado |
|---:|---|---|---:|---:|---|
| 1 | 11-07-2023 (martes, constitutiva) | DD.SS. 9 | 12 | 1.928 | Codificada |
| 2 | 18-09-2023 (lunes) | DD.SS. 24 | 44 | 15.225 | Codificada |
| 3 | 02-10-2023 (lunes) | DD.SS. 36 | 83 | 18.689 | Codificada |
| 4 | 16-10-2023 (lunes) | DD.SS. 53 | 96 | 16.449 | Codificada |
| 5 | 13-11-2023 (lunes) | DD.SS. 75 | 125 | 31.997 | Codificada |
| 6 | 04-12-2023 (lunes) | DD.SS. 98 | 70 | 10.603 | Codificada |

Resultado: **6 de 6 codificadas; ninguna sesión sin Diario** (las 6
tienen número de Diario asignado en el buscador oficial y PDF oficial
descargado y verificado en la mediateca). Totales: **430 turnos**
(344 intervención, 52 réplica, 34 dúplica), **94.891 palabras habladas**
en los `seg`, 41 `debateSection`, 25 oradores distintos, 96 relaciones
`@corresp` de respuesta y 55 acotaciones como eventos
(`incident`/`vocal`/`gap`, más apertura/cierre de cada sesión).

Por sesión, en esta carpeta (staging, misma convención que 2026):
`diario-<num>-<fecha>-comision-sanidad.xml` (TEI), `.ana.xml`
(anotación lingüística), `-en.xml` (traducción automática al inglés),
`.conllu`, `.vert`, `-meta.tsv` y `.registry` (derivados desde `.ana`).
Fuentes PDF/TXT en `fuentes/` y scripts de lote en `scripts/`.

## Método (el de 2026, con adaptaciones 2023 declaradas)

1. PDF oficial del Diario (adjunto de la mediateca, manifiesto local de
   2026-12-21) y texto con `pdftotext -layout`.
2. `scripts/convertir_diario_tei.py`: copia en staging del conversor del
   repo con tres adaptaciones mínimas para el formato de 2023, sin tocar
   el texto literal: expediente con legislatura y guion inicial
   («─ PCOC-103(XIII)/2023 RGEP.6731.»), puntos sin expediente con guion
   inicial («─ Elección de la Mesa…») y páginas impresas de 3-4 cifras
   (`pb`). Roles: presidencia también para vicepresidente y secretario
   cuando ordenan la sesión (Diarios 9 y 75); `#guest` para consejera,
   direcciones generales, letrada y comparecientes externos
   («PRESIDENTA DEL GRUPO…» es compareciente, no presidencia).
3. `scripts/aplicar_capa_minima_sesion.py`: capa mínima de sesión
   genérica (la del repo está fijada al Diario 737 y a la raíz):
   `@corresp` de respuesta en preguntas orales y acotaciones como
   eventos, incluido `(Risas.)` -> `vocal type="laughter"`.
4. Anotación `.ana` con `anotar_linguistico_ana.py` del repo (spaCy
   `es_core_news_sm`): 3.138 frases, 94.881 palabras (`w`), 11.583
   signos (`pc`), 3.974 entidades y 106.464 dependencias UD.
   Corrección declarada: un lema de spaCy con espacio final
   («dar- », Diario 98, `u62.p4.s7.w20`) impedía validar contra
   `ParlaMint-TEI.ana.rng`; se recortó el espacio final del lema, sin
   tocar el texto.
5. Derivados CoNLL-U/vertical/TSV/registry desde `.ana` con
   `convertir_tei_derivados.py` del repo y la raíz actual como
   `--raiz` (solo lectura): 430 turnos, 3.138 frases, 106.464 tokens.
6. Traducción automática al inglés con `traducir_diario_tei_en.py` del
   repo (OPUS-MT es-en, modelo local verificado por SHA-256 por el
   propio script), con los límites declarados en 2026.

## Validación

- TEI de sesión: **6/6 VÁLIDOS** contra `ParlaMint-TEI.rng`.
- `.ana`: **6/6 VÁLIDOS** contra `ParlaMint-TEI.ana.rng` (tras la
  corrección del lema declarada arriba).
- `-en`: **6/6 VÁLIDOS** contra `ParlaMint-TEI.rng` (ver nota de cierre).

## Personas nuevas no registradas en la raíz actual

Comprobado el 2026-12-28 contra `ParlaMint-ES-MAD.xml` del repo
(166 personas en `listPerson` en ese momento; otros agentes estaban
cerrando 2026, así que la lista puede cambiar al integrar). De los 25
oradores de 2023, 16 ya constan y **9 no constan**:

| `xml:id` usado | Orador (según el Diario) | Turnos |
|---|---|---:|
| `vicepresidente` | Vicepresidente de la Comisión (Diego Figuera Álvarez, elegido en el Diario 9; preside el Diario 75) | 60 |
| `figuera-alvarez` | Figuera Álvarez (Diego Figuera Álvarez, Más Madrid) | 6 |
| `padilla-bernaldez` | Padilla Bernáldez (Javier Padilla Bernáldez, Más Madrid) | 11 |
| `secretario` | Secretario de la Comisión (José Virgilio Menéndez Medrano, elegido en el Diario 9; ordena turnos en el Diario 75) | 6 |
| `vicepresidente-tercero` | Vicepresidente tercero de la Asamblea (preside la sesión constitutiva, Diario 9) | 6 |
| `consejera-de-sanidad-matute-teresa` | Consejera de Sanidad (Fátima Matute Teresa) | 3 |
| `letrada` | Letrada (Diario 9) | 3 |
| `presidenta-del-grupo-espanol-de-pacientes-con-cancer-barragan-garcia` | Presidenta del Grupo Español de Pacientes con Cáncer (Barragán García), compareciente C-913 | 3 |
| `representante-de-medicos-y-facultativos-no-fijos-de-madrid-calin-lorca` | Representante de Médicos y Facultativos no Fijos de Madrid (Ana Isabel Calín Lorca), compareciente C-559 | 2 |

Notas para el registro: `presidenta` (Alma Lucía Ezcurra Almansa,
presidencia de la Comisión en 2023) ya consta en la raíz; el único
turno `presidente` del Diario 75 es el vicepresidente presidiendo con
ese encabezado en el Diario, y ese `xml:id` ya consta en la raíz por
otro compareciente de 2026, así que al integrar conviene decidir si se
unifica con `vicepresidente`. `vicepresidente` y `figuera-alvarez` son
la misma persona con dos encabezados, como `secretario` y el secretario
electo nombrado en el Diario 9.

## Límites declarados

- Diario 75, PCOC-963 y PCOC-1115: las respuestas de la directora
  general Asistencial no llevan encabezado de oradora en el Diario y
  quedan incrustadas en los turnos del vicepresidente; por eso esas dos
  secciones no tienen turnos `#guest` ni dúplicas, y sus réplicas se
  clasifican por bando como en el resto. No se ha inventado segmentación.
- Diario 9 (constitutiva): el cuerpo no trae encabezados de punto del
  orden del día, así que los 12 turnos van en una sola sección
  «Apertura y orden del día».
- Diario 24: la comparecencia acumulada C-55/C-66 se tramita en el
  cuerpo bajo el encabezado C-89(XIII)/2023, que es el que consta como
  sección.
- Como en 2026: la presentación de la presidencia tras cada encabezado
  de punto queda absorbida en el `head` de la sección (incluidos
  `(Pausa.)`), y `pb` recoge la última página impresa vista antes del
  turno. Sin tiempos por turno verificados: solo apertura y
  levantamiento según el Diario en `recordingStmt`, con la URL de
  visionado de la mediateca.

## Fuentes (oficiales, leídas el 2026-12-28)

- Buscador de sesiones, XIII Comisión de Sanidad, página 5
  (01-04-2024 a 12-09-2023; incluye las sesiones de 04-12, 13-11,
  16-10, 02-10 y 18-09-2023 con sus DD.SS. 98, 75, 53, 36 y 24):
  <https://sanida-xiii.asambleamadrid.es/actividad/sesiones?p_p_id=es_satec_liferay_asamblea_BuscadorSesionesPortlet_INSTANCE_KsXcDMcablYB&p_p_lifecycle=0&p_p_state=normal&p_p_mode=view&_es_satec_liferay_asamblea_BuscadorSesionesPortlet_INSTANCE_KsXcDMcablYB_paramSesionesNumeroDePagina=5&_es_satec_liferay_asamblea_BuscadorSesionesPortlet_INSTANCE_KsXcDMcablYB_paramSesionesFormValues=SSSSPPPPparamSesionesLegislaturaSSSSVVVVPPPP13SSSSPPPPparamSesionesFechaInicioSSSSVVVVPPPP11-07-2023>
- Buscador de sesiones, página 6 (último resultado, 11-07-2023):
  misma URL con `paramSesionesNumeroDePagina=6`.
- Mediateca, búsqueda Comisión de Sanidad XIII Legislatura (50
  sesiones; las 6 de 2023 con su Diario PDF adjunto, descargadas el
  2026-12-21 y verificadas por SHA-256 en el manifiesto local):
  <https://mediateca.asambleamadrid.es/search?category_id=&channel_id=&date=&date_from=&date_to=&format=html&gbody_id=364&legs_id=355&search=&speaker_id=&tag_id=&text=&vt=list>
- Diarios PDF oficiales: adjuntos de la mediateca de cada sesión
  (URLs de visionado en el `sourceDesc` de cada componente TEI y en
  `scripts/sesiones.tsv`); copias en `fuentes/`.

## Nota de cierre

Traducción `-en` completa y validada el 2026-12-29: 430 turnos,
3.317 frases traducidas y 91.467 palabras en `seg` en total
(Diario 9: 151 frases/1.904 palabras; 24: 487/14.928; 36: 637/18.079;
53: 630/15.587; 75: 990/30.883; 98: 422/10.086). Declarado: el Diario 9
se tradujo con el beam por defecto (4) y las otras cinco sesiones con
`--beam 1` en paralelo, porque dos lotes secuenciales con beam 4
murieron por reinicio de la máquina sin escribir salida; mismo modelo
OPUS-MT y mismo script, solo cambia el ancho de haz. Inventario final
en staging: 6 sesiones × 7 archivos (`.xml`, `.ana.xml`, `-en.xml`,
`.conllu`, `.vert`, `-meta.tsv`, `.registry`) = 42 archivos, más este
documento, `fuentes/` y `scripts/`.
