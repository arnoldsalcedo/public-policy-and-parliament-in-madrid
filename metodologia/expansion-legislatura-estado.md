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

## Tanda 2 e interrupción (2026-12-29 15:17 CET, revisión programada)

El bucle de descarga/procesamiento murió sin terminar sobre las
13:16 CET (descarga en 190/1.056 fichas, procesamiento en la sesión
20 de la primera lista, Diario 909 a medias). Relanzado de forma
reanudable a las 15:18 CET: la descarga conserva los ficheros ya
válidos sin redescargarlos y escribe el manifiesto cada 25 fichas;
el procesamiento salta las sesiones completas.

Integrada la tanda 2: 12 sesiones (Diarios 897–908), solo ligero
(TEI, -en, -meta, .registry; derivados pesados .ana/.conllu/.vert
quedan en local para release por órgano). Raíz reconstruida y
validada RNG: **68 sesiones** (49 Sanidad + 19 resto), 6.540 turnos,
291 personas, 0 @who sin registro. Base de datos partida regenerada:
12 particiones órgano/año.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda 8;
Estudio «ley de Nietos» 3; Digitalización 2; Turismo y Deporte 2;
Pleno 1; Presidencia/Justicia/Administración Local 1; Educación,
Ciencia y Universidades 1; Medio Ambiente, Agricultura e Interior 1.
Pendiente: resto del denominador (1.056 fichas; descarga en curso,
190/1.056 al morir el bucle). Bloqueo: ninguno; Diario 672 de
Sanidad sigue declarado no descargable.

## Tanda 3 y segunda interrupción (2026-12-29 15:57 CET, revisión programada)

El bucle relanzado a las 15:18 CET murió de nuevo sobre las 15:21 CET,
tras completar los Diarios 758–760 y dejar el 761 a medias (descarga
con 191 ficheros en `transcripciones/`, enumeración en la página 20).
Relanzado de forma reanudable a las 15:58 CET (descarga y procesamiento
vivos; las sesiones completas se saltan, verificado en el log).

Integrada la tanda 3: 3 sesiones (Diarios 758 Presidencia/Justicia/
Administración Local, 759 Educación/Ciencia/Universidades, 760
Digitalización), solo ligero; derivados pesados en local para release.
Raíz reconstruida y validada RNG: **71 sesiones** (49 Sanidad + 22
resto), 6.733 turnos, 294 personas, 0 @who sin registro. Base de datos
partida regenerada: 71 sesiones, 12 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda 8;
Digitalización 3; Estudio «ley de Nietos» 3; Educación, Ciencia y
Universidades 2; Presidencia/Justicia/Administración Local 2; Turismo
y Deporte 2; Pleno 1; Medio Ambiente, Agricultura e Interior 1.
Pendiente: resto del denominador (1.056 fichas; descarga en curso,
191 ficheros al relanzar; 144 sesiones con Diario en la lista local de
procesamiento). Bloqueo: ninguno; Diario 672 sigue declarado no
descargable.

## Tanda 4 y tercera interrupción (2026-12-29 16:42 CET, revisión programada)

El bucle relanzado a las 15:58 CET murió de nuevo sobre las 15:59 CET
(reemplazo de VM), tras completar el Diario 761 y dejar el 762 a medias
(descarga con 191 ficheros en `transcripciones/`, enumeración en la
página 24; 23 sesiones completas en `salida/`). Relanzado de forma
reanudable a las 16:42 CET (descarga y procesamiento vivos; las
sesiones completas se saltan, verificado en el log).

Integrada la tanda 4: 1 sesión (Diario 761 Medio Ambiente,
Agricultura e Interior), solo ligero; derivados pesados en local para
release. Raíz reconstruida y validada RNG: **72 sesiones** (49 Sanidad
+ 23 resto), 6.865 turnos, 297 personas, 0 @who sin registro. Base de
datos partida regenerada: 72 sesiones, 12 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda 8;
Digitalización 3; Estudio «ley de Nietos» 3; Educación, Ciencia y
Universidades 2; Medio Ambiente, Agricultura e Interior 2;
Presidencia/Justicia/Administración Local 2; Turismo y Deporte 2;
Pleno 1. Pendiente: resto del denominador (1.056 fichas; descarga en
curso, 191 ficheros al relanzar; 144 sesiones con Diario en la lista
local de procesamiento). Bloqueo: ninguno; Diario 672 sigue declarado
no descargable.

## Traducción al inglés al final (decisión de Rojo, 2026-12-29 17:07 CET)

La traducción al inglés se deja para el final, después de tener todo
descargado y etiquetado. Desde esta decisión las sesiones nuevas se
procesan sin traducción (`procesar_lote.py --sin-traduccion`: TEI +
`.ana` + derivados + `-meta.tsv` + `.registry`, 6 archivos; sin
`-en.xml`), de forma reanudable. Las sesiones ya traducidas (72
integradas, commit `987a232`, y las completas en local) quedan como
están. Al cerrar descarga y etiquetado se lanzará la pasada de
traducción sobre las sesiones sin `-en.xml` y se integrarán los
`-en.xml` resultantes. Estimación sin traducción: la traducción era
~76 % del proceso (benchmark 448 palabras/s con ella), así que el
etiquetado restante es ~3-4 h de proceso puro, más interrupciones;
la traducción final añadirá después su propio tiempo (~11 h puras
para el volumen estimado total).

## Tanda 5 y cuarta interrupción (2026-12-29 ~17:30 CET, revisión programada)

El bucle relanzado a las 16:42 CET murió de nuevo sobre las 17:13 CET
(timeout de lectura en la enumeración de la mediateca, página 20;
procesamiento parado en la sesión 21/144 de la lista local, Diario
781 completo y 782 a medias; descarga con 191 ficheros en
`transcripciones/`). Relanzado de forma reanudable a las 17:28 CET,
sin traducción (decisión de Rojo de las 17:07 CET): descarga y
procesamiento vivos, las sesiones completas se saltan (verificado en
el log).

Integrada la tanda 5: 17 sesiones (Diarios 762, 764, 766–772 y
774–781; 762 con `-en.xml` ya existente, el resto sin traducción, al
final), solo ligero (TEI, -en si existe, -meta regenerado tras la
raíz, .registry; derivados pesados .ana/.conllu/.vert quedan en local
para release por órgano). Por órgano: Presupuestos y Hacienda 2,
Turismo y Deporte 2, y 1 en cada una de Familia y Asuntos Sociales,
Presidencia/Justicia/Administración Local, Educación/Ciencia/
Universidades, Digitalización, Medio Ambiente/Agricultura/Interior,
Mujer, Vivienda/Transportes/Infraestructuras, Economía y Empleo,
Cultura, Vigilancia de las Contrataciones, Juventud, Radio Televisión
Madrid y Políticas Integrales de la Discapacidad. Raíz reconstruida y
validada RNG: **89 sesiones** (49 Sanidad + 40 resto), 8.152 turnos,
328 personas, 0 @who sin registro. Base de datos partida regenerada:
89 sesiones, 21 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda 10;
Digitalización 4; Turismo y Deporte 4; Educación, Ciencia y
Universidades 3; Estudio «ley de Nietos» 3; Medio Ambiente,
Agricultura e Interior 3; Presidencia/Justicia/Administración Local
3; Cultura 1; Economía y Empleo 1; Familia y Asuntos Sociales 1;
Juventud 1; Mujer 1; Pleno 1; Radio Televisión Madrid 1; Vigilancia
de las Contrataciones 1; Vivienda, Transportes e Infraestructuras 1;
Políticas Integrales de la Discapacidad 1. Pendiente: resto del
denominador (1.056 fichas; descarga en curso, 191 ficheros al
relanzar; 144 sesiones con Diario en la lista local de
procesamiento). Bloqueo: ninguno; Diario 672 sigue declarado no
descargable.

## Tanda 6 y quinta interrupción (2026-12-29 ~18:57 CET, revisión programada)

El bucle relanzado a las 17:28 CET murió de nuevo: el procesamiento se
paró sobre las 17:38 CET en el Diario 849 (solo TEI/txt, a medias) y la
descarga sobre las 18:30 CET en la ficha 71/1.056, todavía
re-comprobando fichas ya descargadas (191 ficheros en
`transcripciones/`, sin ficheros nuevos en esta pasada). Causa
estructural: cada relanzamiento re-enumeraba las 71 páginas y
re-descargaba la ficha de cada sesión ya conservada antes de llegar a
las nuevas, y un timeout de lectura mataba el proceso. Parche de
reanudación aplicado al script de descarga (sincronizado en
`metodologia/scripts/descargar_diarios_legislatura.py`): caché de la
enumeración (`enumeracion.json`), salto sin red de las fichas cuyo
fichero ya existe y verifica, y reintentos ante errores transitorios
(403/429 sigue parando sin rodear el bloqueo). Relanzado a las
18:58 CET, sin traducción: descarga y procesamiento vivos, las
sesiones completas se saltan (verificado en el log). Un segundo proceso
de descarga lanzado en el mismo segundo fue detenido para evitar
carreras sobre manifiesto y ficheros; queda uno solo.

Integrada la tanda 6: 59 sesiones (Diarios 782–848 con Diario, sin
traducción, más el Diario 909 pleno, completo en local desde la
primera pasada y aún sin integrar), solo ligero (TEI, -meta, .registry;
derivados pesados .ana/.conllu/.vert quedan en local para release por
órgano). Por órgano: Pleno 6; Familia y Asuntos Sociales,
Presidencia/Justicia/Administración Local, Educación/Ciencia/
Universidades, Digitalización, Medio Ambiente/Agricultura/Interior y
Presupuestos y Hacienda 5 cada una; Turismo y Deporte 4; Vivienda/
Transportes/Infraestructuras y Cultura 3; Economía y Empleo,
Vigilancia de las Contrataciones, Juventud, Radio Televisión Madrid,
Políticas Integrales de la Discapacidad y Mujer 2; Participación 1.
Raíz reconstruida con `--incluir-organos` (añade a listOrg los órganos
que faltaban de tandas anteriores) y validada RNG: **148 sesiones**
(49 Sanidad + 99 resto), 13.101 turnos, 389 personas, 0 @who sin
registro. Base de datos partida regenerada: 148 sesiones, 22
particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda 15;
Digitalización 9; Presidencia/Justicia/Administración Local 8;
Educación, Ciencia y Universidades 8; Medio Ambiente, Agricultura e
Interior 8; Turismo y Deporte 8; Pleno 7; Familia y Asuntos Sociales
6; Vivienda, Transportes e Infraestructuras 4; Cultura 4; Mujer 3;
Economía y Empleo 3; Vigilancia de las Contrataciones 3; Juventud 3;
Radio Televisión Madrid 3; Políticas Integrales de la Discapacidad 3;
Estudio «ley de Nietos» 3; Participación 1. Pendiente: resto del
denominador (1.056 fichas; descarga en curso, 191 ficheros al
relanzar; 144 sesiones con Diario en la lista local de procesamiento,
99 completas en `salida/` e integradas). Bloqueo: ninguno; Diario 672
sigue declarado no descargable. Traducción al inglés: al final, tras
descarga y etiquetado completos (decisión de Rojo de las 17:07 CET).

## Tanda 7 y sexta interrupción (2026-12-29 ~19:42 CET, revisión programada)

El bucle relanzado a las 18:58 CET murió de nuevo sobre las 19:08 CET:
descarga en la ficha 222/1.056 y procesamiento en la sesión 125/144
de la lista local, sin procesos vivos al revisar. Relanzado a las
19:43 CET de forma reanudable y sin traducción: la descarga conserva
sin red lo ya válido (avanzó a la ficha 223 en el primer minuto) y el
procesamiento salta las sesiones completas; lista local reconstruida
con 171 sesiones con Diario.

Integrada la tanda 7: 36 sesiones (Diarios 849–888 con Diario, sin
traducción), solo ligero (TEI, -meta, .registry; derivados pesados
.ana/.conllu/.vert quedan en local para release por órgano). Por
órgano en la tanda: Pleno, Vivienda/Transportes/Infraestructuras,
Economía y Empleo, Cultura y Presupuestos y Hacienda 3 cada uno;
Radio Televisión Madrid, Políticas Integrales de la Discapacidad,
Juventud, Participación, Mujer, Familia y Asuntos Sociales,
Educación/Ciencia/Universidades, Medio Ambiente/Agricultura/Interior
y Turismo y Deporte 2; Vigilancia de las Contrataciones,
Presidencia/Justicia/Administración Local y Digitalización 1. Raíz
reconstruida con `--incluir-organos` y validada RNG: **184 sesiones**
(49 Sanidad + 135 resto), 15.893 turnos, 413 personas, 0 @who sin
registro. Base de datos partida regenerada: 184 sesiones, 22
particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda
18; Educación/Ciencia/Universidades, Digitalización, Medio
Ambiente/Agricultura/Interior, Turismo y Deporte y Pleno 10 cada
uno; Presidencia/Justicia/Administración Local 9; Familia y Asuntos
Sociales 8; Vivienda/Transportes/Infraestructuras y Cultura 7;
Economía y Empleo 6; Mujer, Juventud, Radio Televisión Madrid y
Políticas Integrales de la Discapacidad 5; Vigilancia de las
Contrataciones 4; Participación y Estudio «ley de Nietos» 3.
Pendiente: resto del denominador (1.056 fichas; descarga en curso en
222/1.056 al relanzar; 171 sesiones con Diario en la lista local de
procesamiento, 135 completas en `salida/` e integradas). Bloqueo:
ninguno; Diario 672 sigue declarado no descargable. Traducción al
inglés: al final, tras descarga y etiquetado completos (decisión de
Rojo de las 17:07 CET).

## Tanda 8 y séptima interrupción (2026-12-29 ~20:28 CET, revisión programada)

El bucle relanzado a las 19:43 CET murió de nuevo sobre las 19:44 CET:
descarga en la ficha 233/1.056 y procesamiento tras completar el
Diario 731 (el 732 pleno quedó a medias, solo TEI/.ana/txt), sin
procesos vivos al revisar a las 20:27 CET. Relanzado a las 20:28 CET
de forma reanudable y sin traducción: descarga y procesamiento vivos
(descarga ya en la ficha 239/1.056 y lista local reconstruida con 179
sesiones con Diario en el primer minuto; las completas se saltan).

Integrada la tanda 8: 4 sesiones (Diarios 728 Digitalización, 729
Medio Ambiente/Agricultura/Interior, 730 Estudio de la Droga —órgano
nuevo en la raíz— y 731 Presupuestos y Hacienda, sin traducción), solo
ligero (TEI, -meta, .registry; derivados pesados .ana/.conllu/.vert
quedan en local para release por órgano). Raíz reconstruida con
`--incluir-organos` y validada RNG: **188 sesiones** (49 Sanidad +
139 resto), 16.191 turnos, 419 personas, 0 @who sin registro. Base de
datos partida regenerada: 188 sesiones, 23 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda 19;
Digitalización y Medio Ambiente/Agricultura/Interior 11; Educación/
Ciencia/Universidades, Turismo y Deporte y Pleno 10; Presidencia/
Justicia/Administración Local 9; Familia y Asuntos Sociales 8;
Vivienda/Transportes/Infraestructuras y Cultura 7; Economía y Empleo
6; Mujer, Juventud, Radio Televisión Madrid y Políticas Integrales de
la Discapacidad 5; Vigilancia de las Contrataciones 4; Participación
y Estudio «ley de Nietos» 3; Estudio de la Droga 1. Pendiente: resto
del denominador (1.056 fichas; descarga en curso en 239/1.056 al
integrar; 179 sesiones con Diario en la lista local de procesamiento,
139 completas en `salida/` e integradas fuera de Sanidad). Bloqueo:
ninguno; Diario 672 sigue declarado no descargable. Traducción al
inglés: al final, tras descarga y etiquetado completos (decisión de
Rojo de las 17:07 CET).

## Tanda 9 y octava interrupción (2026-12-29 ~21:13 CET, revisión programada)

El bucle relanzado a las 20:28 CET murió de nuevo sobre las 20:30 CET:
descarga en la ficha 243/1.056 y procesamiento tras completar el
Diario 732 pleno (el 733 quedó a medias), sin procesos vivos al
revisar a las 21:12 CET. Relanzado a las 21:13 CET de forma
reanudable y sin traducción: descarga y procesamiento vivos
(descarga en la ficha 250/1.056 y lista local reconstruida con 188
sesiones con Diario al integrar; las completas se saltan).

Integrada la tanda 9: 9 sesiones (Diarios 718 Estatuto de Autonomía
—órgano nuevo en la raíz—, 719 Políticas Integrales de la
Discapacidad, 720 Turismo y Deporte, 722 Participación, 723 Mujer,
724 Familia y Asuntos Sociales, 726 Presidencia/Justicia/
Administración Local, 727 Educación/Ciencia/Universidades y 732
Pleno, sin traducción), solo ligero (TEI, -meta, .registry;
derivados pesados .ana/.conllu/.vert quedan en local para release
por órgano). Raíz reconstruida con `--incluir-organos` y validada
RNG: **197 sesiones** (49 Sanidad + 148 resto), 16.878 turnos, 423
personas, 0 @who sin registro. Base de datos partida regenerada:
197 sesiones, 24 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda
19; Turismo y Deporte, Educación/Ciencia/Universidades,
Digitalización, Medio Ambiente/Agricultura/Interior y Pleno 11;
Presidencia/Justicia/Administración Local 10; Familia y Asuntos
Sociales 9; Vivienda/Transportes/Infraestructuras y Cultura 7;
Políticas Integrales de la Discapacidad, Mujer y Economía y Empleo
6; Juventud y Radio Televisión Madrid 5; Participación y Vigilancia
de las Contrataciones 4; Estudio «ley de Nietos» 3; Estatuto de
Autonomía y Estudio de la Droga 1. Pendiente: resto del denominador
(1.056 fichas; descarga en curso en 250/1.056 al integrar; 188
sesiones con Diario en la lista local de procesamiento, 148
completas en `salida/` e integradas fuera de Sanidad). Bloqueo:
ninguno; Diario 672 sigue declarado no descargable. Traducción al
inglés: al final, tras descarga y etiquetado completos (decisión de
Rojo de las 17:07 CET).

## Tanda 10 y novena interrupción (2026-12-29 ~22:43 CET, revisión programada)

El bucle relanzado a las 21:13 CET murió de nuevo: descarga en la
ficha 262/1.056 y procesamiento tras completar el Diario 712 (el 713
quedó a medias), sin procesos vivos al revisar a las 22:42 CET.
Relanzado a las 22:43 CET de forma reanudable y sin traducción:
descarga y procesamiento vivos (descarga en la ficha 277/1.056 y
lista local reconstruida con 205 sesiones con Diario al integrar;
las completas se saltan). Interrupciones acumuladas: 9.

Integrada la tanda 10: 4 sesiones (Diarios 709 Presupuestos y
Hacienda, 710 Turismo y Deporte, 711 Pleno y 712 Vivienda,
Transportes e Infraestructuras, sin traducción), solo ligero (TEI,
-meta regenerado tras la raíz, .registry; derivados pesados
.ana/.conllu/.vert quedan en local para release por órgano). Raíz
reconstruida con `--incluir-organos` y validada RNG: **201 sesiones**
(49 Sanidad + 152 resto), 17.361 turnos, 423 personas, 0 @who sin
registro. Base de datos partida regenerada: 201 sesiones, 24
particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda
20; Turismo y Deporte, Educación/Ciencia/Universidades,
Digitalización, Medio Ambiente/Agricultura/Interior y Pleno 12;
Presidencia/Justicia/Administración Local 10; Familia y Asuntos
Sociales 9; Vivienda/Transportes/Infraestructuras 8; Cultura 7;
Políticas Integrales de la Discapacidad, Mujer y Economía y Empleo
6; Juventud y Radio Televisión Madrid 5; Participación y Vigilancia
de las Contrataciones 4; Estudio «ley de Nietos» 3; Estatuto de
Autonomía y Estudio de la Droga 1. Pendiente: resto del denominador
(1.056 fichas; descarga en curso en 277/1.056 al integrar; 205
sesiones con Diario en la lista local de procesamiento, 152
completas en `salida/` e integradas fuera de Sanidad al cerrar la
tanda). Bloqueo: ninguno; Diario 672 sigue declarado no descargable.
Traducción al inglés: al final, tras descarga y etiquetado completos
(decisión de Rojo de las 17:07 CET).

## Tanda 11 y décima interrupción (2026-12-29 ~23:27 CET, revisión programada)

El bucle relanzado a las 22:43 CET murió de nuevo: descarga en la
ficha 281/1.056 y procesamiento tras completar el Diario 747, sin
procesos vivos al revisar a las 23:27 CET (fuera de la ventana de
resumen 06:30-21:30; no se envió resumen). Relanzado a las 23:28 CET
de forma reanudable y sin traducción: descarga y procesamiento vivos
(descarga en la ficha 296/1.056 y lista local reconstruida con 220
sesiones con Diario al integrar; las completas se saltan).
Interrupciones acumuladas: 10.

Integrada la tanda 11: 40 sesiones (Diarios 674-678, 690, 692-703,
705-708, 713-717 y 733-747 con Diario, sin traducción; órgano nuevo
en la raíz: Comisión de Estudio del «acuerdo Bilateral del Concierto
Singular de Cataluña»), solo ligero (TEI, -meta regenerado tras la
raíz, .registry; derivados pesados .ana/.conllu/.vert quedan en local
para release por órgano). Por órgano en la tanda: Educación/Ciencia/
Universidades, Digitalización, Medio Ambiente/Agricultura/Interior y
Economía y Empleo 4 cada una; Presupuestos y Hacienda, Familia y
Asuntos Sociales, Presidencia/Justicia/Administración Local,
Vivienda/Transportes/Infraestructuras y Cultura 3; Turismo y Deporte
y Estudio de la Droga 2; Estudio del Concierto Singular de Cataluña,
Pleno, Vigilancia de las Contrataciones, Juventud y Radio Televisión
Madrid 1. Raíz reconstruida con `--incluir-organos` y validada RNG:
**241 sesiones** (49 Sanidad + 192 resto), 20.335 turnos, 453
personas, 0 @who sin registro. Base de datos partida regenerada:
241 sesiones, 25 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda
23; Digitalización, Educación/Ciencia/Universidades y Medio
Ambiente/Agricultura/Interior 15; Turismo y Deporte 14; Pleno y
Presidencia/Justicia/Administración Local 13; Familia y Asuntos
Sociales 12; Vivienda/Transportes/Infraestructuras 11; Cultura y
Economía y Empleo 10; Mujer, Políticas Integrales de la
Discapacidad, Juventud y Radio Televisión Madrid 6; Vigilancia de
las Contrataciones 5; Participación 4; Estudio «ley de Nietos» y
Estudio de la Droga 3; Estatuto de Autonomía y Estudio del Concierto
Singular de Cataluña 1. Pendiente: resto del denominador (1.056
fichas; descarga en curso en 296/1.056 al integrar; 220 sesiones con
Diario en la lista local de procesamiento, 192 completas en
`salida/` e integradas fuera de Sanidad al cerrar la tanda).
Bloqueo: ninguno; Diario 672 sigue declarado no descargable.
Traducción al inglés: al final, tras descarga y etiquetado completos
(decisión de Rojo de las 17:07 CET).

## Tandas 12 y 13 y undécima interrupción (2026-12-30 ~00:55 CET)

El bucle relanzado a las 23:28 CET murió de nuevo: descarga en la
ficha 301/1.056 y procesamiento parado en la sesión 34/220 de la lista
local (Diarios 679-687 y 689 completos en `salida/`), sin procesos
vivos al revisar a las 00:12 CET (fuera de la ventana de resumen
06:30-21:30; no se envió resumen). Una comprobación de seguridad de
ejecución exigió autorización expresa de Rojo para seguir procesando
este contenido e integrar por git; Rojo la dio el 2026-12-30 a las
00:54 CET («Continuar»). Relanzado a las 00:55 CET de forma reanudable
y sin traducción: descarga y procesamiento vivos (descarga en la ficha
329/1.056 y lista local reconstruida con 230 sesiones con Diario al
cerrar la tanda 13; las completas se saltan). Interrupciones
acumuladas: 11.

Integrada la tanda 12: 11 sesiones (Diario 660 Participación,
completado por el bucle relanzado, y Diarios 679 Pleno, 680 Vivienda,
681 Economía y Empleo, 682 Cultura, 683 Vigilancia de las
Contrataciones, 684 Juventud, 685 Radio Televisión Madrid, 686
Políticas Integrales de la Discapacidad, 687 Turismo y Deporte y 689
Mujer, sin traducción), solo ligero (TEI, -meta regenerado tras la
raíz, .registry; derivados pesados .ana/.conllu/.vert quedan en local
para release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **252 sesiones** (49 Sanidad + 203 resto), 21.369
turnos, 461 personas, 0 @who sin registro. Base de datos partida
regenerada: 252 sesiones, 26 particiones.

Integrada la tanda 13: 9 sesiones completadas por el bucle relanzado
(Diarios 661 Mujer, 662-664 y 667-668 Presupuestos y Hacienda, 665
Presidencia/Justicia/Administración Local, 666 Educación/Ciencia/
Universidades y 669 Estudio de la Droga, sin traducción), solo ligero.
Raíz reconstruida con `--incluir-organos` y validada RNG: **261
sesiones** (49 Sanidad + 212 resto), 21.987 turnos, 467 personas,
0 @who sin registro. Base de datos partida regenerada: 261 sesiones,
31 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda
28; Educación/Ciencia/Universidades 16; Digitalización, Medio
Ambiente/Agricultura/Interior y Turismo y Deporte 15; Presidencia/
Justicia/Administración Local y Pleno 14; Vivienda/Transportes/
Infraestructuras y Familia y Asuntos Sociales 12; Economía y Empleo
y Cultura 11; Mujer 8; Juventud, Radio Televisión Madrid y Políticas
Integrales de la Discapacidad 7; Vigilancia de las Contrataciones 6;
Participación 5; Estudio de la Droga 4; Estudio «ley de Nietos» 3;
Estatuto de Autonomía y Estudio del Concierto Singular de Cataluña 1.
Pendiente: resto del denominador (1.056 fichas; descarga en curso en
329/1.056 al cerrar la tanda 13; 230 sesiones con Diario en la lista
local de procesamiento, 212 completas en `salida/` e integradas fuera
de Sanidad al cerrar la tanda). Bloqueo: ninguno tras la autorización
de Rojo de las 00:54 CET; Diario 672 sigue declarado no descargable.
Traducción al inglés: al final, tras descarga y etiquetado completos
(decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 14 y duodécima interrupción (2026-12-30 ~01:42 CET, revisión programada)

El bucle relanzado a las 00:55 CET murió de nuevo: descarga en la
ficha 333/1.056 (reintento transitorio en curso) y procesamiento tras
completar el Diario 756 (9 sesiones nuevas en `salida/`: Diarios
748-756), sin procesos vivos al revisar a las 01:42 CET (fuera de la
ventana de resumen 06:30-21:30; no se envió resumen). Relanzado de
forma reanudable y sin traducción: descarga y procesamiento vivos
(descarga en la ficha 336/1.056 y lista local reconstruida con 258
sesiones con Diario al cerrar la tanda; las completas se saltan).
Interrupciones acumuladas: 12.

Integrada la tanda 14: 9 sesiones (Diarios 748 Cultura, 749
Vigilancia de las Contrataciones, 750 Juventud, 751 Radio Televisión
Madrid, 752 Políticas Integrales de la Discapacidad, 753 Turismo y
Deporte, 754 Pleno, 755 Mujer y 756 Familia y Asuntos Sociales, sin
traducción), solo ligero (TEI, -meta regenerado tras la raíz,
.registry; derivados pesados .ana/.conllu/.vert quedan en local para
release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **270 sesiones** (49 Sanidad + 221 resto), 22.879
turnos, 480 personas, 0 @who sin registro. Base de datos partida
regenerada: 270 sesiones, 31 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda
28; Educación/Ciencia/Universidades y Turismo y Deporte 16;
Digitalización, Medio Ambiente/Agricultura/Interior y Pleno 15;
Presidencia/Justicia/Administración Local 14; Familia y Asuntos
Sociales 13; Vivienda/Transportes/Infraestructuras y Cultura 12;
Economía y Empleo 11; Mujer 9; Juventud, Radio Televisión Madrid y
Políticas Integrales de la Discapacidad 8; Vigilancia de las
Contrataciones 7; Participación 5; Estudio de la Droga 4; Estudio
«ley de Nietos» 3; Estatuto de Autonomía y Estudio del Concierto
Singular de Cataluña 1. Pendiente: resto del denominador (1.056
fichas; descarga en curso en 336/1.056 al cerrar la tanda; 258
sesiones con Diario en la lista local de procesamiento, 221
completas en `salida/` e integradas fuera de Sanidad al cerrar la
tanda). Bloqueo: ninguno; Diario 672 sigue declarado no descargable.
Traducción al inglés: al final, tras descarga y etiquetado completos
(decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 15 y decimotercera interrupción (2026-12-30 ~02:18 CET)

El bucle relanzado al cerrar la tanda 14 murió de nuevo: descarga en
la ficha 341/1.056 y 249 sesiones completas en `salida/` fuera de
Sanidad, sin procesos vivos al revisar. Con la autorización expresa
de Rojo de las 00:54 CET («Continuar»), relanzado de forma reanudable
y sin traducción: descarga y procesamiento vivos (descarga en la
ficha 346/1.056 y lista local reconstruida con 265 sesiones con
Diario al cerrar la tanda; las completas se saltan).
Interrupciones acumuladas: 13.

Integrada la tanda 15: 28 sesiones (Diarios 629 y 631-658 con Diario,
sin traducción; el 630 aún no estaba completo en `salida/` y el 646
es de Sanidad, ya integrada), solo ligero (TEI, -meta regenerado tras
la raíz, .registry; derivados pesados .ana/.conllu/.vert quedan en
local para release por órgano). Raíz reconstruida con
`--incluir-organos` y validada RNG: **298 sesiones** (49 Sanidad +
249 resto), 25.158 turnos, 511 personas, 0 @who sin registro. Base
de datos partida regenerada: 298 sesiones, 42 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda
36; Turismo y Deporte 19; Pleno 18; Educación/Ciencia/Universidades
17; Digitalización y Medio Ambiente/Agricultura/Interior 16;
Presidencia/Justicia/Administración Local y Familia y Asuntos
Sociales 15; Vivienda/Transportes/Infraestructuras y Cultura 13;
Economía y Empleo 11; Mujer 10; Juventud y Políticas Integrales de
la Discapacidad 9; Radio Televisión Madrid y Vigilancia de las
Contrataciones 8; Participación y Estudio de la Droga 5; Estudio
«ley de Nietos» 3; Estudio del Concierto Singular de Cataluña 2;
Estatuto de Autonomía 1. Pendiente: resto del denominador (1.056
fichas; descarga en curso en 346/1.056 al cerrar la tanda; 265
sesiones con Diario en la lista local de procesamiento, 249
completas en `salida/` e integradas fuera de Sanidad al cerrar la
tanda, con sesiones nuevas completándose para la siguiente).
Bloqueo: ninguno; Diario 672 sigue declarado no descargable.
Traducción al inglés: al final, tras descarga y etiquetado completos
(decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 16 y decimocuarta interrupción (2026-12-30 ~03:12 CET, revisión programada)

El bucle relanzado al cerrar la tanda 15 murió de nuevo (reemplazo de
VM sobre las 03:08 CET): descarga en la ficha 381/1.056 (error
transitorio IncompleteRead) y procesamiento con 265 sesiones completas
en `salida/` fuera de Sanidad, sin procesos vivos al revisar a las
03:12 CET (fuera de la ventana de resumen 06:30-21:30; no se envió
resumen). Relanzado de forma reanudable y sin traducción: descarga y
procesamiento vivos (descarga en la ficha 398/1.056 y lista local
reconstruida con 301 sesiones con Diario al cerrar la tanda; las
completas se saltan). Interrupciones acumuladas: 14.

Integrada la tanda 16: 22 sesiones (Diarios 585-590, 623-628, 630 y
910-912, 914-919 con Diario, sin traducción), solo ligero (TEI, -meta
regenerado tras la raíz, .registry; derivados pesados .ana/.conllu/
.vert quedan en local para release por órgano). Raíz reconstruida con
`--incluir-organos` y validada RNG: **320 sesiones** (49 Sanidad +
271 resto), 26.744 turnos, 523 personas, 0 @who sin registro. Base de
datos partida regenerada: 320 sesiones, 44 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda 42;
Turismo y Deporte 20; Educación/Ciencia/Universidades, Digitalización
y Pleno 18; Medio Ambiente/Agricultura/Interior 17; Vivienda/
Transportes/Infraestructuras, Cultura, Familia y Asuntos Sociales y
Presidencia/Justicia/Administración Local 15; Economía y Empleo 13;
Políticas Integrales de la Discapacidad y Mujer 10; Radio Televisión
Madrid, Vigilancia de las Contrataciones y Juventud 9; Participación
6; Estudio de la Droga 5; Estudio «ley de Nietos» y Estudio del
Concierto Singular de Cataluña 3; Estatuto de Autonomía 1. Pendiente:
resto del denominador (1.056 fichas; descarga en curso en 398/1.056 al
cerrar la tanda; 301 sesiones con Diario en la lista local de
procesamiento, 271 completas en `salida/` e integradas fuera de
Sanidad al cerrar la tanda, con sesiones nuevas completándose para la
siguiente). Bloqueo: ninguno; Diario 672 sigue declarado no
descargable. Traducción al inglés: al final, tras descarga y
etiquetado completos (decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 17 y decimoquinta interrupción (2026-12-30 ~04:05 CET, revisión programada)

El bucle relanzado al cerrar la tanda 16 murió de nuevo (reemplazo de
VM sobre las 03:47 CET): descarga en la ficha 405/1.056 y procesamiento
tras completar el Diario 598 (el 599 quedó a medias), sin procesos
vivos al revisar a las 03:57 CET (fuera de la ventana de resumen
06:30-21:30; no se envió resumen). Relanzado a las 03:58 CET de forma
reanudable y sin traducción: descarga y procesamiento vivos (descarga
en la ficha 420/1.056 y lista local reconstruida con 319 sesiones con
Diario al cerrar la tanda; las completas se saltan).
Interrupciones acumuladas: 15.

Integrada la tanda 17: 10 sesiones (Diarios 564, 566 y 591-598 con
Diario, sin traducción; 564 y 566 completadas por el bucle relanzado),
solo ligero (TEI, -meta regenerado tras la raíz, .registry; derivados
pesados .ana/.conllu/.vert quedan en local para release por órgano).
Raíz reconstruida con `--incluir-organos` y validada RNG: **330
sesiones** (49 Sanidad + 281 resto), 27.721 turnos, 532 personas,
0 @who sin registro. Base de datos partida regenerada: 330 sesiones,
44 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda 42;
Turismo y Deporte 20; Digitalización y Pleno 19;
Educación/Ciencia/Universidades 18; Medio Ambiente/Agricultura/
Interior 17; Vivienda/Transportes/Infraestructuras y Cultura 16;
Familia y Asuntos Sociales y Presidencia/Justicia/Administración
Local 15; Economía y Empleo 14; Políticas Integrales de la
Discapacidad 11; Vigilancia de las Contrataciones, Juventud, Radio
Televisión Madrid y Mujer 10; Estudio de la Droga y Participación 6;
Estudio «ley de Nietos» y Estudio del Concierto Singular de Cataluña
3; Estatuto de Autonomía 1. Pendiente: resto del denominador (1.056
fichas; descarga en curso en 420/1.056 al cerrar la tanda; 319
sesiones con Diario en la lista local de procesamiento, 281 completas
en `salida/` e integradas fuera de Sanidad al cerrar la tanda, con
sesiones nuevas completándose para la siguiente). Bloqueo: ninguno;
Diario 672 sigue declarado no descargable. Traducción al inglés: al
final, tras descarga y etiquetado completos (decisión de Rojo del
2026-12-29 17:07 CET).

## Tanda 18 y decimosexta interrupción (2026-12-30 ~04:50 CET, revisión programada)

El bucle relanzado al cerrar la tanda 17 murió de nuevo (reemplazo de
VM sobre las 04:01 CET): descarga en la ficha 425/1.056 y procesamiento
tras completar el Diario 578 (579 y 599 a medias), sin procesos vivos
al revisar a las 04:42 CET (fuera de la ventana de resumen
06:30-21:30; no se envió resumen). Relanzado de forma reanudable y sin
traducción: descarga y procesamiento vivos (descarga en la ficha
432/1.056 y lista local reconstruida con 332 sesiones con Diario al
cerrar la tanda; las completas se saltan). Interrupciones acumuladas:
16.

Integrada la tanda 18: 11 sesiones (Diarios 567, 568 y 570-578 con
Diario, sin traducción), solo ligero (TEI, -meta regenerado tras la
raíz, .registry; derivados pesados .ana/.conllu/.vert quedan en local
para release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **341 sesiones** (49 Sanidad + 292 resto), 28.444
turnos, 536 personas, 0 @who sin registro. Base de datos partida
regenerada: 341 sesiones, 44 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda 43;
Turismo y Deporte 22; Digitalización y Pleno 19;
Educación/Ciencia/Universidades 18; Vivienda/Transportes/
Infraestructuras, Cultura y Medio Ambiente/Agricultura/Interior 17;
Economía y Empleo, Familia y Asuntos Sociales y
Presidencia/Justicia/Administración Local 15; Políticas Integrales de
la Discapacidad 12; Vigilancia de las Contrataciones, Juventud y
Radio Televisión Madrid 11; Mujer 10; Estudio de la Droga 7;
Participación 6; Estudio «ley de Nietos» y Estudio del Concierto
Singular de Cataluña 3; Estatuto de Autonomía 1. Pendiente: resto del
denominador (1.056 fichas; descarga en curso en 432/1.056 al cerrar la
tanda; 332 sesiones con Diario en la lista local de procesamiento, 292
completas en `salida/` e integradas fuera de Sanidad al cerrar la
tanda, con sesiones nuevas completándose para la siguiente). Bloqueo:
ninguno; Diario 672 sigue declarado no descargable. Traducción al
inglés: al final, tras descarga y etiquetado completos (decisión de
Rojo del 2026-12-29 17:07 CET).

## Tanda 19 y decimoséptima interrupción (2026-12-30 ~05:35 CET, revisión programada)

El bucle relanzado al cerrar la tanda 18 murió de nuevo: descarga en la
ficha 440/1.056 y procesamiento tras completar el Diario 565 (13
sesiones nuevas completas en `salida/`), sin procesos vivos al revisar
a las 05:27 CET (fuera de la ventana de resumen 06:30-21:30; no se
envió resumen). Relanzado de forma reanudable y sin traducción:
descarga y procesamiento vivos (descarga en la ficha 456/1.056 y lista
local reconstruida con 347 sesiones con Diario al cerrar la tanda; las
completas se saltan). Interrupciones acumuladas: 17.

Integrada la tanda 19: 13 sesiones (Diarios 549, 551-554, 556-560,
562, 563 y 565 con Diario, sin traducción), solo ligero (TEI, -meta
regenerado tras la raíz, .registry; derivados pesados .ana/.conllu/
.vert quedan en local para release por órgano). Raíz reconstruida con
`--incluir-organos` y validada RNG: **354 sesiones** (49 Sanidad +
305 resto), 29.644 turnos, 555 personas, 0 @who sin registro. Base de
datos partida regenerada: 354 sesiones, 44 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda 44;
Turismo y Deporte 22; Educación/Ciencia/Universidades y Pleno 20;
Medio Ambiente/Agricultura/Interior y Digitalización 19; Cultura y
Vivienda/Transportes/Infraestructuras 18; Economía y Empleo, Familia
y Asuntos Sociales y Presidencia/Justicia/Administración Local 16;
Políticas Integrales de la Discapacidad 12; Vigilancia de las
Contrataciones, Juventud y Radio Televisión Madrid 11; Mujer 10;
Estudio de la Droga 8; Participación 6; Estudio del Concierto
Singular de Cataluña 4; Estudio «ley de Nietos» 3; Estatuto de
Autonomía 1. Pendiente: resto del denominador (1.056 fichas; descarga
en curso en 456/1.056 al cerrar la tanda; 347 sesiones con Diario en
la lista local de procesamiento, 305 integradas fuera de Sanidad al
cerrar la tanda, con sesiones nuevas completándose para la
siguiente). Bloqueo: ninguno; Diario 672 sigue declarado no
descargable. Traducción al inglés: al final, tras descarga y
etiquetado completos (decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 20 y decimoctava interrupción (2026-12-30 ~06:57 CET, revisión programada)

El bucle relanzado al cerrar la tanda 19 murió de nuevo: descarga en la
ficha 461/1.056 y procesamiento tras completar el Diario 550 (15
sesiones nuevas completas en `salida/`), sin procesos vivos al revisar
a las 06:57 CET. Relanzado de forma reanudable y sin traducción:
descarga y procesamiento vivos (descarga en la ficha 471/1.056 y lista
local reconstruida con 361 sesiones con Diario fuera de Sanidad al
cerrar la tanda; las completas se saltan). Interrupciones acumuladas:
18.

Integrada la tanda 20: 18 sesiones (Diarios 518-520, 533-542, 544-546,
548 y 550 con Diario, sin traducción; 518-520 completadas por el bucle
relanzado), solo ligero (TEI, -meta regenerado tras la raíz,
.registry; derivados pesados .ana/.conllu/.vert quedan en local para
release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **372 sesiones** (49 Sanidad + 323 resto), 31.118
turnos, 569 personas, 0 @who sin registro. Base de datos partida
regenerada: 372 sesiones, 44 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda 45;
Turismo y Deporte 23; Pleno 21; Cultura, Educación/Ciencia/
Universidades y Digitalización 20; Vivienda/Transportes/
Infraestructuras y Medio Ambiente/Agricultura/Interior 19; Economía y
Empleo, Familia y Asuntos Sociales y Presidencia/Justicia/
Administración Local 17; Políticas Integrales de la Discapacidad 13;
Vigilancia de las Contrataciones, Juventud y Radio Televisión Madrid
12; Mujer 11; Estudio de la Droga 9; Participación 7; Estudio del
Concierto Singular de Cataluña 5; Estudio «ley de Nietos» 3; Estatuto
de Autonomía 1. Pendiente: resto del denominador (1.056 fichas;
descarga en curso en 471/1.056 al cerrar la tanda; 361 sesiones con
Diario en la lista local de procesamiento fuera de Sanidad, 323
integradas fuera de Sanidad al cerrar la tanda, con sesiones nuevas
completándose para la siguiente). Bloqueo: ninguno; Diario 672 sigue
declarado no descargable. Traducción al inglés: al final, tras descarga
y etiquetado completos (decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 21 y decimonovena interrupción (2026-12-30 ~08:35 CET, revisión programada)

El bucle relanzado al cerrar la tanda 20 murió de nuevo (reemplazo de
VM sobre las 08:24 CET): descarga en la ficha 479/1.056 y procesamiento
tras completar el Diario 532 (11 sesiones nuevas completas en
`salida/`), sin procesos vivos al revisar a las 08:27 CET. Relanzado
de forma reanudable y sin traducción: descarga y procesamiento vivos
(descarga en la ficha 488/1.056 y lista local reconstruida con 376
sesiones con Diario fuera de Sanidad al cerrar la tanda; las completas
se saltan). Interrupciones acumuladas: 19.

Integrada la tanda 21: 14 sesiones (Diarios 501, 503, 504 y 521-524,
526-532 con Diario, sin traducción; 501, 503 y 504 completadas por el
bucle relanzado), solo ligero (TEI, -meta regenerado tras la raíz,
.registry; derivados pesados .ana/.conllu/.vert quedan en local para
release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **386 sesiones** (49 Sanidad + 337 resto), 32.251
turnos, 580 personas, 0 @who sin registro. Base de datos partida
regenerada: 386 sesiones, 44 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda 46;
Turismo y Deporte 24; Pleno 22; Vivienda/Transportes/Infraestructuras,
Cultura, Educación/Ciencia/Universidades y Digitalización 21; Medio
Ambiente/Agricultura/Interior 20; Economía y Empleo, Familia y Asuntos
Sociales y Presidencia/Justicia/Administración Local 18; Vigilancia de
las Contrataciones y Políticas Integrales de la Discapacidad 13;
Juventud y Radio Televisión Madrid 12; Mujer 11; Estudio de la Droga
9; Participación 7; Estudio del Concierto Singular de Cataluña 6;
Estudio «ley de Nietos» 3; Estatuto de Autonomía 1. Pendiente: resto
del denominador (1.056 fichas; descarga en curso en 488/1.056 al
cerrar la tanda; 376 sesiones con Diario en la lista local de
procesamiento fuera de Sanidad, 337 integradas fuera de Sanidad al
cerrar la tanda, con sesiones nuevas completándose para la
siguiente). Bloqueo: ninguno; Diario 672 sigue declarado no
descargable. Traducción al inglés: al final, tras descarga y
etiquetado completos (decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 22 y vigésima interrupción (2026-12-30 ~09:20 CET, revisión programada)

El bucle relanzado al cerrar la tanda 21 murió de nuevo: descarga en la
ficha 497/1.056 y procesamiento tras completar el Diario 516 (11
sesiones nuevas completas en `salida/`), sin procesos vivos al revisar
a las 09:12 CET. Relanzado de forma reanudable y sin traducción:
descarga y procesamiento vivos (descarga en la ficha 507/1.056 y lista
local reconstruida con 391 sesiones con Diario fuera de Sanidad al
cerrar la tanda; las completas se saltan). Interrupciones acumuladas:
20.

Integrada la tanda 22: 12 sesiones (Diarios 486 y 505-512, 514-516 con
Diario, sin traducción; el 486 completado por el bucle relanzado),
solo ligero (TEI, -meta, .registry; derivados pesados .ana/.conllu/
.vert quedan en local para release por órgano). Raíz reconstruida con
`--incluir-organos` y validada RNG: **398 sesiones** (49 Sanidad +
349 resto), 33.348 turnos, 589 personas, 0 @who sin registro. Base de
datos partida regenerada: 398 sesiones, 44 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda 46;
Turismo y Deporte 24; Pleno 23; Educación/Ciencia/Universidades y
Digitalización 22; Medio Ambiente/Agricultura/Interior, Vivienda/
Transportes/Infraestructuras y Cultura 21; Familia y Asuntos Sociales
y Presidencia/Justicia/Administración Local 19; Economía y Empleo 18;
Políticas Integrales de la Discapacidad 14; Vigilancia de las
Contrataciones, Juventud y Radio Televisión Madrid 13; Mujer 12;
Estudio de la Droga 10; Participación y Estudio del Concierto
Singular de Cataluña 7; Estudio «ley de Nietos» 3; Estatuto de
Autonomía 1. Pendiente: resto del denominador (1.056 fichas; descarga
en curso en 507/1.056 al cerrar la tanda; 391 sesiones con Diario en
la lista local de procesamiento fuera de Sanidad, 349 integradas
fuera de Sanidad al cerrar la tanda, con sesiones nuevas
completándose para la siguiente). Bloqueo: ninguno; Diario 672 sigue
declarado no descargable. Traducción al inglés: al final, tras
descarga y etiquetado completos (decisión de Rojo del 2026-12-29
17:07 CET).

## Tanda 23 y vigesimoprimera interrupción (2026-12-30 ~10:05 CET, revisión programada)

El bucle relanzado al cerrar la tanda 22 murió de nuevo: descarga en la
ficha 514/1.056 y procesamiento tras completar el Diario 498 (15
sesiones nuevas completas en `salida/`), sin procesos vivos al revisar
a las 09:57 CET. Relanzado de forma reanudable y sin traducción:
descarga y procesamiento vivos (descarga en la ficha 522/1.056 y lista
local reconstruida con 404 sesiones con Diario fuera de Sanidad al
cerrar la tanda; las completas se saltan). Interrupciones acumuladas:
21.

Integrada la tanda 23: 15 sesiones (Diarios 472-475 y 487-491,
493-498 con Diario, sin traducción), solo ligero (TEI, -meta,
.registry; derivados pesados .ana/.conllu/.vert quedan en local para
release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **413 sesiones** (49 Sanidad + 364 resto), 34.476
turnos, 605 personas, 0 @who sin registro. Base de datos partida
regenerada: 413 sesiones, 44 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda
48; Turismo y Deporte 25; Pleno 24; Educación/Ciencia/Universidades
y Digitalización 23; Medio Ambiente/Agricultura/Interior y Cultura
22; Vivienda/Transportes/Infraestructuras 21;
Presidencia/Justicia/Administración Local y Familia y Asuntos
Sociales 20; Economía y Empleo 18; Políticas Integrales de la
Discapacidad 15; Radio Televisión Madrid 14; Vigilancia de las
Contrataciones y Juventud 13; Mujer y Estudio de la Droga 12;
Estudio del Concierto Singular de Cataluña 8; Participación 7;
Estudio «ley de Nietos» 3; Estatuto de Autonomía 1. Pendiente: resto
del denominador (1.056 fichas; descarga en curso en 522/1.056 al
cerrar la tanda; 404 sesiones con Diario en la lista local de
procesamiento fuera de Sanidad, 364 integradas fuera de Sanidad al
cerrar la tanda, con sesiones nuevas completándose para la
siguiente). Bloqueo: ninguno; Diario 672 sigue declarado no
descargable. Traducción al inglés: al final, tras descarga y
etiquetado completos (decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 24 y vigesimosegunda interrupción (2026-12-30 ~11:00 CET)

Rojo autorizó expresamente el 2026-12-30 10:56 CET seguir ejecutando
los scripts y el git del repo como en las tandas anteriores. El bucle
había muerto de nuevo (descarga en la ficha 528/1.056, sin procesos
vivos); relanzado de forma reanudable y sin traducción: descarga y
procesamiento vivos (descarga en la ficha 558/1.056 y lista local con
416 sesiones con Diario fuera de Sanidad al cerrar la tanda; las
completas se saltan). Interrupciones acumuladas: 22.

Integrada la tanda 24: 23 sesiones (Diarios 459-469, 471, 476-479,
481-485, 499 y 500 con Diario, sin traducción), solo ligero (TEI,
-meta, .registry; derivados pesados .ana/.conllu/.vert quedan en local
para release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **436 sesiones** (49 Sanidad + 387 resto), 36.781
turnos, 628 personas, 0 @who sin registro. Base de datos partida
regenerada: 436 sesiones, 44 particiones.

Hecho por órgano (integrado): Sanidad 49; Presupuestos y Hacienda
49; Turismo y Deporte y Pleno 27; Educación/Ciencia/Universidades y
Digitalización 25; Medio Ambiente/Agricultura/Interior y Cultura 23;
Vivienda/Transportes/Infraestructuras, Familia y Asuntos Sociales y
Presidencia/Justicia/Administración Local 22; Economía y Empleo 19;
Políticas Integrales de la Discapacidad 15; Radio Televisión Madrid,
Vigilancia de las Contrataciones y Juventud 14; Mujer 13; Estudio de
la Droga 12; Estudio del Concierto Singular de Cataluña 9;
Participación 8; Estudio «ley de Nietos» 3; Estatuto de Autonomía 1.
Pendiente: resto del denominador (1.056 fichas; descarga en curso en
558/1.056 al cerrar la tanda; 416 sesiones con Diario en la lista
local de procesamiento fuera de Sanidad, 387 integradas fuera de
Sanidad al cerrar la tanda, con sesiones nuevas completándose para la
siguiente). Bloqueo: ninguno; Diario 672 sigue declarado no
descargable. Traducción al inglés: al final, tras descarga y
etiquetado completos (decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 25 y vigesimotercera y vigesimocuarta interrupción (2026-12-30 ~11:50 CET)

Rojo confirmó el 2026-12-30 11:45 CET seguir con los scripts y el git
del repo como en las tandas anteriores para cerrar la tanda 25, cuya
integración había quedado a medias (Diarios 502 y 517 copiados a
`ejemplo-tei/`, sin raíz ni commit). El bucle relanzado en la revisión
de las 11:27 CET (vigesimotercera interrupción) había muerto de nuevo
al comprobarlo: descarga parada en la ficha 564/1.056 y procesamiento
tras el Diario 439, sin procesos vivos; relanzado de forma reanudable
y sin traducción: descarga y procesamiento vivos (la descarga
reescanea las fichas ya conservadas sin red antes de seguir con las
nuevas; las sesiones completas se saltan). Interrupciones
acumuladas: 24.

Integrada la tanda 25: 12 sesiones (Diarios 430-439, 502 y 517 con
Diario, sin traducción), solo ligero (TEI, -meta regenerado tras la
raíz, .registry; derivados pesados .ana/.conllu/.vert quedan en local
para release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **448 sesiones** (49 Sanidad + 399 resto), 37.799
turnos, 636 personas, 0 @who sin registro. Base de datos partida
regenerada: 448 sesiones, 44 particiones.

Hecho por órgano (integrado): Presupuestos y Hacienda 50; Sanidad 49;
Turismo y Deporte y Pleno 28; Educación/Ciencia/Universidades y
Digitalización 26; Medio Ambiente/Agricultura/Interior 25; Cultura
24; Presidencia/Justicia/Administración Local y
Vivienda/Transportes/Infraestructuras 23; Familia y Asuntos Sociales
22; Economía y Empleo 21; Políticas Integrales de la Discapacidad 15;
Radio Televisión Madrid, Vigilancia de las Contrataciones y Juventud
14; Mujer 13; Estudio de la Droga 12; Estudio del Concierto Singular
de Cataluña 9; Participación 8; Estudio «ley de Nietos» 3; Estatuto
de Autonomía 1. Pendiente: resto del denominador (1.056 fichas;
descarga en curso, 564/1.056 recorridas antes de la última
interrupción; lista local de procesamiento con 446 sesiones con
Diario fuera de Sanidad, 399 integradas fuera de Sanidad al cerrar la
tanda, con sesiones nuevas completándose para la siguiente). El
Diario 422 (Comisión de Investigación cátedras UCM) falla al procesar
por nombre de fichero demasiado largo (`File name too long`); queda
pendiente de acortar el slug, no codificado. Bloqueo: ninguno; Diario
672 sigue declarado no descargable. Traducción al inglés: al final,
tras descarga y etiquetado completos (decisión de Rojo del 2026-12-29
17:07 CET).

## Tanda 26 y vigesimoquinta interrupción (2026-12-30 ~12:15 CET, revisión programada)

El bucle relanzado al cerrar la tanda 25 murió de nuevo: descarga
parada en la ficha 591/1.056 y procesamiento tras completar el Diario
458 (19 sesiones nuevas completas en `salida/`), sin procesos vivos al
revisar a las 12:12 CET. Relanzado de forma reanudable y sin
traducción: descarga y procesamiento vivos (la descarga reescanea las
fichas ya conservadas sin red antes de seguir con las nuevas; las
sesiones completas se saltan). Interrupciones acumuladas: 25.

Integrada la tanda 26: 21 sesiones (Diarios 403, 404, 428 y 440-448,
450-458 con Diario, sin traducción; 403 y 404 se completaron tras el
relanzamiento), solo ligero (TEI, -meta, .registry; derivados pesados
.ana/.conllu/.vert quedan en local para release por órgano). Raíz
reconstruida con `--incluir-organos` y validada RNG: **469 sesiones**
(49 Sanidad + 420 resto), 40.170 turnos, 649 personas, 0 @who sin
registro. Base de datos partida regenerada: 469 sesiones, 44
particiones.

Hecho por órgano (integrado): Presupuestos y Hacienda 51; Sanidad 49;
Pleno 31; Turismo y Deporte 29; Educación/Ciencia/Universidades y
Digitalización 27; Medio Ambiente/Agricultura/Interior 26;
Vivienda/Transportes/Infraestructuras y Cultura 25;
Presidencia/Justicia/Administración Local y Familia y Asuntos
Sociales 24; Economía y Empleo 22; Políticas Integrales de la
Discapacidad 16; Vigilancia de las Contrataciones, Radio Televisión
Madrid y Juventud 15; Mujer 14; Estudio de la Droga 12; Participación
y Estudio del Concierto Singular de Cataluña 9; Estudio «ley de
Nietos» 3; Estatuto de Autonomía 1. Pendiente: resto del denominador
(1.056 fichas; descarga en curso, 591/1.056 recorridas antes de la
última interrupción; lista local de procesamiento con 469 sesiones
con Diario fuera de Sanidad, 420 integradas fuera de Sanidad al cerrar
la tanda, con sesiones nuevas completándose para la siguiente). El
Diario 422 (Comisión de Investigación cátedras UCM) sigue pendiente de
acortar el slug, no codificado. Bloqueo: ninguno; Diario 672 sigue
declarado no descargable. Traducción al inglés: al final, tras
descarga y etiquetado completos (decisión de Rojo del 2026-12-29
17:07 CET).

## Tanda 27 y vigesimosexta interrupción (2026-12-30 ~12:50 CET)

Rojo preguntó cómo va el etiquetado a las 12:39 CET. El bucle
relanzado al cerrar la tanda 26 había muerto de nuevo: descarga
parada en la ficha 607/1.056 y procesamiento tras el Diario 617
(42 sesiones nuevas completas en `salida/`, Diario 618 a medias), sin
procesos vivos. Relanzado de forma reanudable y sin traducción, con
la autorización reiterada de Rojo (última, 11:45 CET): descarga y
procesamiento vivos (la descarga reescanea las fichas ya conservadas
antes de seguir con las nuevas; las sesiones completas se saltan; la
lista local de procesamiento creció a 480 sesiones con Diario fuera
de Sanidad). Interrupciones acumuladas: 26.

Integrada la tanda 27: 42 sesiones (Diarios 405-410, 412-416,
418-421, 423-427, 579-582, 584, 599-602, 604-614, 616 y 617 con
Diario, sin traducción), solo ligero (TEI, -meta regenerado tras la
raíz, .registry; derivados pesados .ana/.conllu/.vert quedan en local
para release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **511 sesiones** (49 Sanidad + 462 resto), 44.093
turnos, 674 personas, 0 @who sin registro. Base de datos partida
regenerada: 511 sesiones, 44 particiones.

Hecho por órgano (integrado): Presupuestos y Hacienda 53; Sanidad
49; Pleno 36; Turismo y Deporte y Educación/Ciencia/Universidades
30; Digitalización 29; Cultura, Familia y Asuntos Sociales,
Presidencia/Justicia/Administración Local y Medio
Ambiente/Agricultura/Interior 28; Vivienda/Transportes/
Infraestructuras 27; Economía y Empleo 25; Políticas Integrales de
la Discapacidad y Mujer 17; Vigilancia de las Contrataciones,
Juventud y Radio Televisión Madrid 16; Estudio de la Droga 13;
Participación 11; Estudio del Concierto Singular de Cataluña 10;
Estudio «ley de Nietos» 3; Estatuto de Autonomía 1. Pendiente: resto
del denominador (1.056 fichas; descarga en curso, 607/1.056
recorridas antes de la última interrupción; lista local de
procesamiento con 480 sesiones con Diario fuera de Sanidad, 462
integradas fuera de Sanidad al cerrar la tanda, con sesiones nuevas
completándose para la siguiente). Los Diarios 411 y 422 (Comisión de
Investigación cátedras UCM) siguen pendientes de acortar el slug, no
codificados. Bloqueo: ninguno; Diario 672 sigue declarado no
descargable. Traducción al inglés: al final, tras descarga y
etiquetado completos (decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 28 (2026-12-30 ~13:00 CET, revisión programada)

El bucle relanzado al cerrar la tanda 27 seguía vivo al revisar:
descarga en la ficha 610/1.056 y avanzando (619/1.056 al cerrar esta
tanda), procesamiento reescaneando la lista local de 480 sesiones con
Diario fuera de Sanidad saltando las completas, sin traducción.
Interrupciones acumuladas: 26 (sin nuevas en esta revisión).

Integrada la tanda 28: 10 sesiones (Diarios 391, 392, 394, 395,
397-402 con Diario, sin traducción; primera sesión de la Comisión de
Estudio de la Tecnología/Infancia), solo ligero (TEI, -meta regenerado
tras la raíz, .registry; derivados pesados .ana/.conllu/.vert quedan
en local para release por órgano). Raíz reconstruida con
`--incluir-organos` y validada RNG: **521 sesiones** (49 Sanidad +
472 resto), 44.800 turnos, 676 personas, 0 @who sin registro. Base de
datos partida regenerada: 521 sesiones, 47 particiones.

Hecho por órgano (integrado): Presupuestos y Hacienda 54; Sanidad
49; Pleno 37; Educación/Ciencia/Universidades y Turismo y Deporte
31; Digitalización 30; Cultura, Familia y Asuntos Sociales,
Presidencia/Justicia/Administración Local y Medio
Ambiente/Agricultura/Interior 29; Vivienda/Transportes/
Infraestructuras 27; Economía y Empleo 25; Políticas Integrales de
la Discapacidad y Mujer 17; Vigilancia de las Contrataciones,
Juventud y Radio Televisión Madrid 16; Estudio de la Droga 13;
Participación 11; Estudio del Concierto Singular de Cataluña 10;
Estudio «ley de Nietos» 3; Estudio de la Tecnología/Infancia y
Estatuto de Autonomía 1. Pendiente: resto del denominador (1.056
fichas; descarga en curso, 619/1.056 recorridas al cerrar la tanda;
lista local de procesamiento con 480 sesiones con Diario fuera de
Sanidad, 472 integradas fuera de Sanidad al cerrar la tanda, con
sesiones nuevas completándose para la siguiente). Los Diarios 411 y
422 (Comisión de Investigación cátedras UCM) siguen pendientes de
acortar el slug, no codificados. Bloqueo: ninguno; Diario 672 sigue
declarado no descargable. Traducción al inglés: al final, tras
descarga y etiquetado completos (decisión de Rojo del 2026-12-29
17:07 CET).

## Tanda 29 (2026-12-30 ~13:45 CET, revisión programada)

El bucle relanzado al cerrar la tanda 27 seguía vivo al revisar:
descarga en la ficha 901/1.056 y avanzando (935/1.056 al cerrar esta
tanda), procesamiento reescaneando la lista local de 552 sesiones con
Diario fuera de Sanidad saltando las completas, sin traducción.
Interrupciones acumuladas: 26 (sin nuevas en esta revisión).

Integrada la tanda 29: 73 sesiones (Diarios 309-389 con huecos y
618-622 con Diario, sin traducción), solo ligero (TEI, -meta
regenerado tras la raíz, .registry; derivados pesados .ana/.conllu/
.vert quedan en local para release por órgano). Raíz reconstruida con
`--incluir-organos` y validada RNG: **594 sesiones** (49 Sanidad +
545 resto), 51.333 turnos, 719 personas, 0 @who sin registro.
Aviso de la auditoría de raíz: @vicepresidente-tercero usado en dos
órganos (Estudio de la Droga y Sanidad), posible colisión de
identificador genérico de Mesa a resolver en el conversor. Base de
datos partida regenerada: 594 sesiones, 62 particiones.

Hecho por órgano (integrado): Presupuestos y Hacienda 64; Sanidad
49; Pleno 46; Turismo y Deporte 37; Familia y Asuntos Sociales,
Educación/Ciencia/Universidades y Medio Ambiente/Agricultura/
Interior 35; Digitalización 34; Presidencia/Justicia/Administración
Local y Cultura 33; Vivienda/Transportes/Infraestructuras 30;
Economía y Empleo 28; Políticas Integrales de la Discapacidad 20;
Mujer 19; Vigilancia de las Contrataciones, Juventud y Radio
Televisión Madrid 18; Participación y Estudio de la Droga 13;
Estudio del Concierto Singular de Cataluña 10; Estudio «ley de
Nietos» 3; Estudio de la Tecnología/Infancia 2; Estatuto de
Autonomía 1. Pendiente: resto del denominador (1.056 fichas;
descarga en curso, 935/1.056 recorridas al cerrar la tanda; lista
local de procesamiento con 552 sesiones con Diario fuera de Sanidad
y 545 integradas fuera de Sanidad al cerrar la tanda, con sesiones
nuevas ya descargadas para la siguiente lista). Los Diarios de la
Comisión de Investigación cátedras UCM con slug demasiado largo
(308, 390, 411, 422 y siguientes de esa comisión) siguen pendientes
de acortar el slug, no codificados. Bloqueo: ninguno; Diario 672
sigue declarado no descargable. Traducción al inglés: al final, tras
descarga y etiquetado completos (decisión de Rojo del 2026-12-29
17:07 CET).

## Tanda 30, descarga completa y vigesimoséptima interrupción (2026-12-30 ~14:30 CET, revisión programada)

La descarga terminó: **1.056/1.056 fichas recorridas, 974 PDF
descargados, 80 sin transcripción y 2 errores** (FIN en
`descarga.log`). Denominador cerrado de sesiones con Diario en la
lista local de procesamiento: **833 fuera de Sanidad + 49 de Sanidad
= 882**. No descargables declaradas: Diario 672 de Sanidad
(02-02-2026, timeout/404 ya conocido), Presidencia/Justicia/
Administración Local y Familia y Asuntos Sociales del 02-02-2026
(PDF adjunto 404 en el sitio) y Radio Televisión Madrid del
08-10-2024 (timeout de descarga, reintentable).

El bucle murió de nuevo por reemplazo de VM tras procesar los
Diarios 1-20 y dejar el 21 a medias (sin procesos vivos al revisar).
Relanzado de forma reanudable y sin traducción: salta las completas
(verificado en el log) y sigue con el resto de la lista de 833.
Interrupciones acumuladas: 27.

Integrada la tanda 30: 19 sesiones (Diarios 1-8 y 10-20, sin
traducción), solo ligero (TEI, -meta regenerado tras la raíz,
.registry; derivados pesados .ana/.conllu/.vert quedan en local para
release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **613 sesiones** (49 Sanidad + 564 resto), 51.624
turnos, 761 personas, 0 @who sin registro. Aviso de raíz:
@vicepresidente-tercero usado en 8 órganos, posible colisión de
identificador genérico de Mesa a resolver en el conversor. Base de
datos partida regenerada: 613 sesiones, 80 particiones.

Hecho por órgano (integrado): Presupuestos y Hacienda 65; Sanidad
49; Pleno 48; Turismo y Deporte 38; Familia y Asuntos Sociales,
Medio Ambiente/Agricultura/Interior y Educación/Ciencia/
Universidades 36; Digitalización 35; Cultura y Presidencia/Justicia/
Administración Local 34; Vivienda/Transportes/Infraestructuras 31;
Economía y Empleo 29; Políticas Integrales de la Discapacidad 21;
Mujer 20; Vigilancia de las Contrataciones, Juventud y Radio
Televisión Madrid 19; Participación 14; Estudio de la Droga 13;
Estudio del Concierto Singular de Cataluña 10; Estudio «ley de
Nietos» 3; Estudio de la Tecnología/Infancia y Estatuto de
Autonomía 2. Pendiente: 269 sesiones de la lista de 833 fuera de
Sanidad (882 en total con Sanidad; 613 integradas). Los Diarios de la
Comisión de Investigación cátedras UCM con slug demasiado largo
siguen pendientes de acortar el slug, no codificados. Bloqueo:
ninguno; sesiones no descargables declaradas arriba. Traducción al
inglés: al final, tras descarga y etiquetado completos (decisión de
Rojo del 2026-12-29 17:07 CET).

## Tanda 31 y vigesimoctava interrupción (2026-12-30 ~15:12 CET, revisión programada)

El bucle relanzado al cerrar la tanda 30 murió de nuevo por reemplazo
de VM tras completar los Diarios 21-29 (el 30 quedó a medias), sin
procesos vivos al revisar a las 15:12 CET. Relanzado de forma
reanudable y sin traducción: salta las completas (verificado en el
log) y completó el Diario 30 al poco de arrancar. Interrupciones
acumuladas: 28. Descarga ya completa: 1.056/1.056 fichas, 974 PDF,
80 sin transcripción, 2 errores declarados en la tanda 30.

Integrada la tanda 31: 8 sesiones (Diarios 21 y 22 Pleno, 23 Familia
y Asuntos Sociales, 25 Presidencia/Justicia/Administración Local,
26 Educación/Ciencia/Universidades, 27 Digitalización, 28 Medio
Ambiente/Agricultura/Interior y 29 Cultura, sin traducción), solo
ligero (TEI, -meta regenerado tras la raíz, .registry; derivados
pesados .ana/.conllu/.vert quedan en local para release por órgano).
Raíz reconstruida con `--incluir-organos` y validada RNG: **621
sesiones** (49 Sanidad + 572 resto), 52.128 turnos, 771 personas,
0 @who sin registro. Aviso de raíz: @vicepresidente-tercero usado en
8 órganos, posible colisión de identificador genérico de Mesa a
resolver en el conversor. Base de datos partida regenerada: 621
sesiones, 80 particiones.

Hecho por órgano (integrado): Presupuestos y Hacienda 65; Pleno 50;
Sanidad 49; Turismo y Deporte 38; Familia y Asuntos Sociales,
Medio Ambiente/Agricultura/Interior y Educación/Ciencia/
Universidades 37; Digitalización 36; Presidencia/Justicia/
Administración Local y Cultura 35; Vivienda/Transportes/
Infraestructuras 31; Economía y Empleo 29; Políticas Integrales de
la Discapacidad 21; Mujer 20; Vigilancia de las Contrataciones,
Radio Televisión Madrid y Juventud 19; Participación 14; Estudio de
la Droga 13; Estudio del Concierto Singular de Cataluña 10; Estudio
«ley de Nietos» 3; Estudio de la Tecnología/Infancia y Estatuto de
Autonomía 2. Pendiente: 261 sesiones del denominador cerrado de 882
con Diario (833 fuera de Sanidad + 49 de Sanidad; 621 integradas).
Los Diarios de la Comisión de Investigación cátedras UCM con slug
demasiado largo siguen pendientes de acortar el slug, no codificados.
Bloqueo: ninguno; sesiones no descargables declaradas en la tanda
30. Traducción al inglés: al final, tras descarga y etiquetado
completos (decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 32 y vigesimonovena interrupción (2026-12-30 ~15:57 CET, revisión programada)

El bucle relanzado al cerrar la tanda 31 murió de nuevo tras completar
los Diarios 30-33 (el 34 quedó a medias), sin procesos vivos al revisar
a las 15:57 CET. Relanzado de forma reanudable y sin traducción: salta
las completas (verificado en el log) y sigue con el resto de la lista
de 833. Interrupciones acumuladas: 29. Descarga ya completa:
1.056/1.056 fichas, 974 PDF, 80 sin transcripción, 2 errores
declarados en la tanda 30.

Integrada la tanda 32: 4 sesiones (Diarios 30 Presupuestos y Hacienda,
31 Turismo y Deporte, 32 Pleno y 33 Vivienda/Transportes/
Infraestructuras, sin traducción), solo ligero (TEI, -meta regenerado
tras la raíz, .registry; derivados pesados .ana/.conllu/.vert quedan en
local para release por órgano). Raíz reconstruida con
`--incluir-organos` y validada RNG: **625 sesiones** (49 Sanidad + 576
resto), 52.518 turnos, 773 personas, 0 @who sin registro. Aviso de
raíz: @vicepresidente-tercero usado en 8 órganos, posible colisión de
identificador genérico de Mesa a resolver en el conversor. Base de
datos partida regenerada: 625 sesiones, 80 particiones.

Hecho por órgano (integrado): Presupuestos y Hacienda 66; Pleno 51;
Sanidad 49; Turismo y Deporte 39; Familia y Asuntos Sociales, Medio
Ambiente/Agricultura/Interior y Educación/Ciencia/Universidades 37;
Digitalización 36; Presidencia/Justicia/Administración Local y Cultura
35; Vivienda/Transportes/Infraestructuras 32; Economía y Empleo 29;
Políticas Integrales de la Discapacidad 21; Mujer 20; Vigilancia de
las Contrataciones, Radio Televisión Madrid y Juventud 19;
Participación 14; Estudio de la Droga 13; Estudio del Concierto
Singular de Cataluña 10; Estudio «ley de Nietos» 3; Estudio de la
Tecnología/Infancia y Estatuto de Autonomía 2. Pendiente: 257 sesiones
del denominador cerrado de 882 con Diario (833 fuera de Sanidad + 49 de
Sanidad; 625 integradas). Los Diarios de la Comisión de Investigación
cátedras UCM con slug demasiado largo siguen pendientes de acortar el
slug, no codificados. Bloqueo: ninguno; sesiones no descargables
declaradas en la tanda 30. Traducción al inglés: al final, tras
descarga y etiquetado completos (decisión de Rojo del 2026-12-29
17:07 CET).

## Tanda 33 y trigésima interrupción (2026-12-30 ~16:35 CET)

El bucle relanzado al cerrar la tanda 32 murió de nuevo tras completar
los Diarios 34, 35 y 37-42 (el 43 quedó a medias), sin procesos vivos
al revisar a las 16:35 CET. Relanzado de forma reanudable y sin
traducción: salta las completas y sigue con el resto de la lista de
833. Interrupciones acumuladas: 30. Descarga ya completa:
1.056/1.056 fichas, 974 PDF, 80 sin transcripción, 2 errores
declarados en la tanda 30.

Integrada la tanda 33: 8 sesiones (Diarios 34 Economía y Empleo,
35 Familia y Asuntos Sociales, 37 Presidencia/Justicia/
Administración Local, 38 Educación/Ciencia/Universidades,
39 Digitalización, 40 Medio Ambiente/Agricultura/Interior,
41 Cultura y 42 Presupuestos y Hacienda, sin traducción), solo
ligero (TEI, -meta regenerado tras la raíz, .registry; derivados
pesados .ana/.conllu/.vert quedan en local para release por órgano).
Raíz reconstruida con `--incluir-organos` y validada RNG:
**633 sesiones** (49 Sanidad + 584 resto), 53.077 turnos,
778 personas, 0 @who sin registro. Aviso de raíz:
@vicepresidente-tercero usado en 8 órganos, posible colisión de
identificador genérico de Mesa a resolver en el conversor. Base de
datos partida regenerada: 633 sesiones, 80 particiones.

Hecho por órgano (integrado): Presupuestos y Hacienda 67; Pleno 51;
Sanidad 49; Turismo y Deporte 39; Familia y Asuntos Sociales,
Medio Ambiente/Agricultura/Interior y Educación/Ciencia/
Universidades 38; Digitalización 37; Presidencia/Justicia/
Administración Local y Cultura 36; Vivienda/Transportes/
Infraestructuras 32; Economía y Empleo 30; Políticas Integrales de
la Discapacidad 21; Mujer 20; Vigilancia de las Contrataciones,
Radio Televisión Madrid y Juventud 19; Participación 14; Estudio de
la Droga 13; Estudio del Concierto Singular de Cataluña 10; Estudio
«ley de Nietos» 3; Estudio de la Tecnología/Infancia y Estatuto de
Autonomía 2. Pendiente: 249 sesiones del denominador cerrado de 882
con Diario (833 fuera de Sanidad + 49 de Sanidad; 633 integradas).
Los Diarios de la Comisión de Investigación cátedras UCM con slug
demasiado largo siguen pendientes de acortar el slug, no codificados.
Bloqueo: ninguno; sesiones no descargables declaradas en la tanda
30. Traducción al inglés: al final, tras descarga y etiquetado
completos (decisión de Rojo del 2026-12-29 17:07 CET).

## Reorganización ejemplo-tei por órgano y año (2026-12-30 ~16:38 CET)

Decisión de Rojo: GitHub truncaba la lista web de `ejemplo-tei/` a
1.000 ficheros (2.139 en plano, 1.139 omitidos de la lista). Los
ficheros de sesión se movieron con `git mv` a
`ejemplo-tei/<organo>/<año>/` (mismo slug de órgano que la base de
datos particionada; hermanos `-en`/`.ana`/`.conllu`/`.vert`/`-meta`/
`.registry` con su sesión, incluidos los derivados de Sanidad en git).
En la raíz de `ejemplo-tei/` quedan solo no-sesión: raíz
`ParlaMint-ES-MAD.xml`, RNG, scripts, informes y CSV. Sin cambio de
contenido: raíz reconstruida y validada RNG con 633 sesiones, 53.077
turnos, 778 personas, 0 @who sin registro; base particionada
regenerada (80 particiones, `sesiones.tsv` con rutas nuevas).

**Para la revisión programada y las próximas tandas:** integrar ya en
la estructura nueva, nunca en plano en `ejemplo-tei/`. Usar
`metodologia/scripts/integrar_tanda.py --salida <salida local>` (copia
ligeros a `<organo>/<año>/`, reconstruye raíz con `--incluir-organos`
y regenera particiones; el -meta de sesiones nuevas se sigue
regenerando desde la raíz como hasta ahora) o copiar a mano a
`ejemplo-tei/<slug_organo>/<año>/` y seguir el mismo orden
convertir → raíz → derivados/meta → base de datos. Los scripts de
análisis y `particionar_base_datos.py` ya buscan en
`<organo>/<año>/`. Traducción al inglés: al final, sin cambio.

## Tanda 34 (2026-12-30 ~16:43 CET)

Bucle vivo al revisar (sin traducción, relanzado en la tanda 33):
descarga ya completa, 1.056/1.056 fichas, 974 PDF, 80 sin
transcripción, 2 errores declarados en la tanda 30.
Interrupciones acumuladas: 30.

Integrada la tanda 34: 23 sesiones completas y validadas en la
salida local (Diarios 43-52, 54-66, sin traducción; el 67 estaba en
curso y queda para la siguiente), solo ligero en la estructura
nueva `ejemplo-tei/<organo>/<año>/` (TEI, -meta regenerado desde la
raíz, .registry; derivados pesados .ana/.conllu/.vert en local para
release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **656 sesiones** (49 Sanidad + 607 resto), 55.763
turnos, 788 personas, 0 @who sin registro. Aviso de raíz:
@vicepresidente-tercero usado en 8 órganos, posible colisión de
identificador genérico de Mesa a resolver en el conversor. Base de
datos partida regenerada: 656 sesiones, 80 particiones.

Hecho por órgano (integrado): Presupuestos y Hacienda 68; Pleno 55;
Sanidad 49; Turismo y Deporte 40; Familia y Asuntos Sociales,
Medio Ambiente/Agricultura/Interior y Educación/Ciencia/
Universidades 39; Digitalización 38; Presidencia/Justicia/
Administración Local y Cultura 37; Vivienda/Transportes/
Infraestructuras 35; Economía y Empleo 33; Políticas Integrales de
la Discapacidad 22; Vigilancia de las Contrataciones 21; Mujer,
Juventud y Radio Televisión Madrid 20; Participación 14; Estudio de
la Droga 13; Estudio del Concierto Singular de Cataluña 10; Estudio
«ley de Nietos» 3; Estatuto de Autonomía y Estudio de la
Tecnología/Infancia 2. Pendiente: 226 sesiones del denominador
cerrado de 882 con Diario (833 fuera de Sanidad + 49 de Sanidad;
656 integradas). Los Diarios de la Comisión de Investigación
cátedras UCM con slug demasiado largo siguen pendientes de acortar
el slug, no codificados. Bloqueo: ninguno; sesiones no descargables
declaradas en la tanda 30. Traducción al inglés: al final, tras
descarga y etiquetado completos (decisión de Rojo del 2026-12-29
17:07 CET).

## Tanda 35 y trigesimoprimera interrupción (2026-12-30 ~17:35 CET, revisión programada)

El bucle vivo en la tanda 34 murió de nuevo: descarga ya completa
(1.056/1.056 fichas, 974 PDF, 80 sin transcripción, 2 errores
declarados) y procesamiento parado tras el Diario 88 (el 89 quedó a
medias), sin procesos vivos al revisar a las 17:27 CET. Relanzado de
forma reanudable y sin traducción: bucle vivo, las completas se saltan
y el Diario 89 se completó en esta pasada. Interrupciones acumuladas:
31.

Integrada la tanda 35: 22 sesiones (Diarios 67-74, 76-89, sin
traducción), solo ligero en `ejemplo-tei/<organo>/<año>/` (TEI,
-meta, .registry; derivados pesados .ana/.conllu/.vert en local para
release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **678 sesiones** (49 Sanidad + 629 resto), 57.774
turnos, 809 personas, 0 @who sin registro. Base de datos partida
regenerada: 678 sesiones, 80 particiones.

Hecho por órgano (integrado): Presupuestos y Hacienda 74; Pleno 57;
Sanidad 49; Familia y Asuntos Sociales, Educación/Ciencia/
Universidades, Medio Ambiente/Agricultura/Interior y Turismo y
Deporte 40-41; Digitalización 39; Presidencia/Justicia/
Administración Local y Cultura 38; Vivienda/Transportes/
Infraestructuras 36; Economía y Empleo 33; Políticas Integrales de
la Discapacidad 23; Mujer, Juventud, Vigilancia de las Contrataciones
y Radio Televisión Madrid 21; Participación 15; Estudio de la Droga
13; Estudio del Concierto Singular de Cataluña 10; Estudio «ley de
Nietos» y Estatuto de Autonomía 3; Estudio de la Tecnología/Infancia
2. Pendiente: 204 sesiones del denominador cerrado de 882 con Diario.
Bloqueo: ninguno; sesiones no descargables declaradas en la tanda 30
y Diarios de la Comisión de Investigación cátedras UCM con slug
demasiado largo pendientes de acortar. Traducción al inglés: al final,
tras descarga y etiquetado completos (73 sesiones con `-en.xml` ya
existente; decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 36 y trigesimosegunda interrupción (2026-12-30 ~18:25 CET, revisión programada)

El bucle relanzado en la tanda 35 murió de nuevo tras completar el
Diario 92 (el 94 quedó a medias), sin procesos vivos al revisar a las
18:12 CET; descarga ya completa (1.056/1.056 fichas, 974 PDF, 80 sin
transcripción, 2 errores declarados). Relanzado de forma reanudable y
sin traducción a las 18:14 CET: bucle vivo, las completas se saltan
(564 saltadas en esta pasada) y procesa a ~10 s/sesión. Interrupciones
acumuladas: 32.

Integrada la tanda 36: 16 sesiones (Diarios 90-92, 94-97, 99-107, sin
traducción), solo ligero en `ejemplo-tei/<organo>/<año>/` (TEI,
-meta, .registry; derivados pesados .ana/.conllu/.vert en local para
release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **694 sesiones** (49 Sanidad + 645 resto), 59.156
turnos, 833 personas, 0 @who sin registro. Base de datos partida
regenerada: 694 sesiones, 80 particiones.

Hecho por órgano (integrado): Presupuestos y Hacienda 75; Pleno 59;
Sanidad 49; Turismo y Deporte y Familia y Asuntos Sociales 42;
Medio Ambiente/Agricultura/Interior, Educación/Ciencia/Universidades
y Digitalización 41; Presidencia/Justicia/Administración Local y
Cultura 39; Vivienda/Transportes/Infraestructuras 36; Economía y
Empleo 33; Políticas Integrales de la Discapacidad 24; Vigilancia de
las Contrataciones, Radio Televisión Madrid y Juventud 22; Mujer 21;
Participación 15; Estudio de la Droga 13; Estudio del Concierto
Singular de Cataluña 10; Estudio «ley de Nietos» y Estatuto de
Autonomía 3; Estudio de la Tecnología/Infancia 2. Pendiente: 188
sesiones del denominador cerrado de 882 con Diario (701 procesadas
contando Sanidad, 694 integradas). Bloqueo: ninguno; sesiones no
descargables declaradas en la tanda 30 y Diarios de la Comisión de
Investigación cátedras UCM con slug demasiado largo pendientes de
acortar. Traducción al inglés: al final, tras descarga y etiquetado
completos (73 sesiones con `-en.xml` ya existente; decisión de Rojo
del 2026-12-29 17:07 CET).

## Tanda 37 (2026-12-30 18:57 CET, revisión programada)

El bucle relanzado en la tanda 36 murió de nuevo tras completar el
Diario 123 (el 125 quedó a medias y se apartó para reprocesarlo), sin
procesos vivos al revisar a las 18:57 CET; descarga ya completa
(1.056/1.056 fichas, 974 PDF, 80 sin transcripción, 2 errores
declarados). Relanzado de forma reanudable y sin traducción a las
18:58 CET: bucle vivo, las completas se saltan. Interrupciones
acumuladas: 33.

Integrada la tanda 37: 11 sesiones (Diarios 109-123 con huecos, sin
traducción), solo ligero en `ejemplo-tei/<organo>/<año>/` (TEI,
-meta, .registry; derivados pesados .ana/.conllu/.vert en local para
release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **705 sesiones** (49 Sanidad + 656 resto), 60.341
turnos, 835 personas, 0 @who sin registro. Base de datos partida
regenerada: 705 sesiones, 80 particiones.

Pendiente: 177 sesiones del denominador cerrado de 882 con Diario
(705 procesadas e integradas contando Sanidad). Bloqueo: ninguno;
sesiones no descargables declaradas en la tanda 30 y Diarios de la
Comisión de Investigación cátedras UCM con slug demasiado largo
pendientes de acortar. Traducción al inglés: al final, tras descarga
y etiquetado completos (73 sesiones con `-en.xml` ya existente;
decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 38 (2026-12-30 19:46 CET, revisión programada)

El bucle relanzado en la tanda 37 murió de nuevo nada más arrancar
(solo llegó a saltar la primera sesión completa, Diario 1), sin
procesos vivos al revisar a las 19:42 CET; descarga ya completa
(1.056/1.056 fichas, 974 PDF, 80 sin transcripción, 2 errores
declarados). Relanzado de forma reanudable y sin traducción a las
19:43 CET (`setsid nohup`): bucle vivo, saltando las completas.
Interrupciones acumuladas: 34.

Sin sesiones nuevas que integrar en esta revisión (`integrar_tanda.py
--dry-run`: 0 nuevas): se mantiene lo integrado en la tanda 37,
**705 sesiones** (49 Sanidad + 656 resto), 60.341 turnos, 835
personas, raíz RNG válida de la tanda 37, base de datos partida de
705 sesiones / 80 particiones.

Pendiente: 177 sesiones del denominador cerrado de 882 con Diario
(705 procesadas e integradas contando Sanidad). Bloqueo: ninguno;
sesiones no descargables declaradas en la tanda 30 y Diarios de la
Comisión de Investigación cátedras UCM con slug demasiado largo
pendientes de acortar. Traducción al inglés: al final, tras descarga
y etiquetado completos (73 sesiones con `-en.xml` ya existente;
decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 39 (2026-12-30 20:27 CET, revisión programada)

El bucle relanzado en la tanda 38 murió de nuevo nada más arrancar
(solo llegó a saltar 90 sesiones completas, hasta el Diario 95;
`expansion.log` parado a las 19:47 CET), sin procesos vivos al
revisar a las 20:27 CET; descarga ya completa (1.056/1.056 fichas,
974 PDF, 80 sin transcripción, 2 errores declarados). Relanzado de
forma reanudable y sin traducción a las 20:28 CET (`setsid nohup`):
bucle vivo, reconstruyendo el CSV de sesiones. Interrupciones
acumuladas: 35.

Sin sesiones nuevas que integrar en esta revisión (`integrar_tanda.py
--dry-run`: 0 nuevas; 656 sesiones en `salida/` local): se mantiene
lo integrado en la tanda 37, **705 sesiones** (49 Sanidad + 656
resto), 60.341 turnos, 835 personas, raíz RNG válida de la tanda 37,
base de datos partida de 705 sesiones / 80 particiones.

Pendiente: 177 sesiones del denominador cerrado de 882 con Diario
(705 procesadas e integradas contando Sanidad). Ritmo observado en
el log: 13,3 s/sesión de media (654 sesiones «ok»), es decir
≈0,7 h puras de proceso para las 177 restantes, sin contar la
reconstrucción del CSV en cada relanzamiento ni nuevas
interrupciones. Bloqueo: ninguno; sesiones no descargables
declaradas en la tanda 30 y Diarios de la Comisión de Investigación
cátedras UCM con slug demasiado largo pendientes de acortar.
Traducción al inglés: al final, tras descarga y etiquetado
completos (73 sesiones con `-en.xml` ya existente; decisión de Rojo
del 2026-12-29 17:07 CET).

## Tanda 40 (2026-12-30 21:12 CET, revisión programada)

El bucle relanzado en la tanda 39 murió de nuevo nada más arrancar
(solo llegó a saltar 37 sesiones completas, hasta el Diario 39;
`expansion.log` parado a las 20:30 CET), sin procesos vivos al
revisar a las 21:12 CET; descarga ya completa (1.056/1.056 fichas,
974 PDF, 80 sin transcripción, 2 errores declarados). Relanzado de
forma reanudable y sin traducción a las 21:13 CET (`setsid nohup`):
bucle vivo, reconstruyendo el CSV de sesiones. Interrupciones
acumuladas: 36.

Sin sesiones nuevas que integrar en esta revisión (`integrar_tanda.py
--dry-run`: 0 nuevas; 656 sesiones en `salida/` local): se mantiene
lo integrado en la tanda 37, **705 sesiones** (49 Sanidad + 656
resto), 60.341 turnos, 835 personas, raíz RNG válida de la tanda 37,
base de datos partida de 705 sesiones / 80 particiones.

Pendiente: 177 sesiones del denominador cerrado de 882 con Diario
(705 procesadas e integradas contando Sanidad). Ritmo observado en
el log: 13,3 s/sesión de media (654 sesiones «ok»), es decir
≈0,7 h puras de proceso para las 177 restantes, sin contar la
reconstrucción del CSV en cada relanzamiento ni nuevas
interrupciones. Bloqueo: ninguno formal, pero el bucle muere pocos
minutos después de cada relanzamiento; sesiones no descargables
declaradas en la tanda 30 y Diarios de la Comisión de Investigación
cátedras UCM con slug demasiado largo pendientes de acortar.
Traducción al inglés: al final, tras descarga y etiquetado
completos (73 sesiones con `-en.xml` ya existente; decisión de Rojo
del 2026-12-29 17:07 CET).

## Tanda 41 (2026-12-31 09:57 CET, revisión programada)

El bucle murió de nuevo tras completar el Diario 165 (el 166 quedó a
medias y se apartó para reprocesarlo; `expansion.log` parado a las
08:16 CET en 151/833 de la pasada), sin procesos vivos al revisar;
descarga ya completa (1.056/1.056 fichas, 974 PDF, 80 sin
transcripción, 2 errores declarados). Relanzado de forma reanudable
y sin traducción a las 09:59 CET (`setsid nohup`): bucle vivo,
reconstruyendo el CSV de sesiones. Interrupciones acumuladas: 37.

Integrada la tanda 41: 39 sesiones (Diarios 125-165 con huecos, sin
traducción), solo ligero en `ejemplo-tei/<organo>/<año>/` (TEI,
-meta, .registry; derivados pesados .ana/.conllu/.vert en local para
release por órgano). Raíz reconstruida con `--incluir-organos` y
validada RNG: **744 sesiones** (49 Sanidad + 695 resto), 63.812
turnos, 857 personas, 0 @who sin registro. Base de datos partida
regenerada: 744 sesiones, 80 particiones.

Pendiente: 138 sesiones del denominador cerrado de 882 con Diario
(744 procesadas e integradas contando Sanidad). Ritmo observado:
13,3 s/sesión de media, es decir ≈0,5 h puras de proceso para las
138 restantes, sin contar reconstrucción del CSV en cada
relanzamiento ni nuevas interrupciones. Bloqueo: ninguno formal,
pero el bucle muere tras cada relanzamiento; sesiones no
descargables declaradas en la tanda 30 y Diarios de la Comisión de
Investigación cátedras UCM con slug demasiado largo pendientes de
acortar. Traducción al inglés: al final, tras descarga y etiquetado
completos (73 sesiones con `-en.xml` ya existente; decisión de Rojo
del 2026-12-29 17:07 CET).

## Tanda 42 (2026-12-31 10:42 CET, revisión programada)

El bucle relanzado en la tanda 41 murió de nuevo nada más arrancar
(solo llegó a saltar la primera sesión completa, Diario 1;
`expansion.log` parado a las 10:00 CET), sin procesos vivos al
revisar; descarga ya completa (1.056/1.056 fichas, 974 PDF, 80 sin
transcripción, 2 errores declarados). Relanzado de forma reanudable
y sin traducción a las 10:42 CET (`setsid nohup`): bucle vivo,
reconstruyendo el CSV de sesiones. Interrupciones acumuladas: 38.

Sin sesiones nuevas que integrar en esta revisión
(`integrar_tanda.py --dry-run`: 0 nuevas; 695 sesiones en `salida/`
local): se mantiene lo integrado en la tanda 41, **744 sesiones**
(49 Sanidad + 695 resto), 63.812 turnos, 857 personas, raíz RNG
válida de la tanda 41, base de datos partida de 744 sesiones / 80
particiones.

Pendiente: 138 sesiones del denominador cerrado de 882 con Diario
(744 procesadas e integradas contando Sanidad, 84,4 %). Ritmo
observado: 13,3 s/sesión de media, es decir ≈0,5 h puras de proceso
para las 138 restantes, sin contar reconstrucción del CSV en cada
relanzamiento ni nuevas interrupciones. Bloqueo: ninguno formal,
pero el bucle muere tras cada relanzamiento; sesiones no
descargables declaradas en la tanda 30 y Diarios de la Comisión de
Investigación cátedras UCM con slug demasiado largo pendientes de
acortar. Traducción al inglés: al final, tras descarga y etiquetado
completos (73 sesiones con `-en.xml` ya existente; decisión de Rojo
del 2026-12-29 17:07 CET).

## Tanda 43 (2026-12-31 11:59 CET, revisión adelantada a petición de Rojo)

El bucle relanzado en la tanda 42 murió con el reemplazo de la VM
(11:03 CET), sin procesos vivos al revisar; descarga ya completa
(1.056/1.056 fichas, 974 PDF, 80 sin transcripción, 2 errores
declarados). Relanzado de forma reanudable y sin traducción a las
11:15 CET (`setsid nohup`): bucle vivo durante toda la revisión,
saltando las sesiones completas y procesando las pendientes desde el
Diario 166. Interrupciones acumuladas: 39.

Integrada la tanda 43: 136 sesiones (Diarios 166-296 con huecos en
tres bloques, más las 7 de la Comisión de Investigación cátedras UCM
—Diarios 308, 345, 357, 378, 390, 411 y 422— procesadas con slug
corto `comision-de-investigacion-catedras-ucm` porque el slug completo
superaba el límite de nombre de fichero, Errno 36), solo ligero en
`ejemplo-tei/<organo>/<año>/` (TEI, -meta, .registry; derivados
pesados .ana/.conllu/.vert en local para release por órgano). Raíz
reconstruida con `--incluir-organos` y validada RNG: **880 sesiones**
(49 Sanidad + 831 resto), 79.770 turnos, 979 personas, 0 @who sin
registro. Base de datos partida regenerada: 880 sesiones, 82
particiones.

Denominador corregido: el CSV de sesiones tiene 833 filas pero 2
duplicadas (Diarios 23 y 253), así que las sesiones únicas con Diario
fuera de Sanidad son 831, y el total único es 880 (831 + 49 Sanidad),
no 882. Con esta tanda quedan procesadas e integradas las 880: el
etiquetado de la legislatura está completo salvo el Diario 672 de
Sanidad, declarado no descargable (49/50 en Sanidad). El bucle sigue
vivo terminando la pasada de verificación (saltando completas); al
llegar al final escribirá FIN en `expansion.log`. Aviso pendiente en
la raíz: `@vicepresidente-tercero` genérico usado en 8 órganos, casi
seguro personas distintas; renombrar en el conversor antes de dar por
bueno el registro. Traducción al inglés: fase final, tras descarga y
etiquetado completos (73 sesiones con `-en.xml` ya existente;
decisión de Rojo del 2026-12-29 17:07 CET).

## Tanda 44 (2026-12-31 12:01 CET, revisión programada)

El bucle de verificación de la tanda 43 murió en 518/833 sesiones
saltadas como completas, sin procesos vivos al revisar; descarga ya
completa (1.056/1.056 fichas, 974 PDF, 80 sin transcripción, 2
errores declarados). Relanzado de forma reanudable y sin traducción
a las 12:01 CET (`setsid nohup`): bucle vivo, reconstruyendo el CSV
de sesiones. Interrupciones acumuladas: 40.

Sin sesiones nuevas que integrar: se mantiene lo integrado en la
tanda 43, **880 sesiones** únicas con Diario (49 Sanidad + 831
resto), 79.770 turnos, 979 personas, raíz RNG válida, base de datos
partida regenerada de 880 sesiones / 82 particiones. Descarga y
etiquetado completos salvo el Diario 672 de Sanidad, declarado no
descargable (49/50 en Sanidad). Bloqueo: ninguno para el etiquetado;
aviso pendiente `@vicepresidente-tercero` genérico en 8 órganos.
Traducción al inglés: fase final pendiente (73 sesiones con
`-en.xml` ya existente, 807 sin traducir; decisión de Rojo del
2026-12-29 17:07 CET). Esta revisión sigue activa hasta que Rojo
confirme desactivarla o la traducción también esté completa.

## Tanda 45 (2026-12-31 12:12 CET, revisión programada)

El bucle de verificación relanzado en la tanda 44 murió de nuevo tras
reconstruir el CSV (833 filas, 831 únicas fuera de Sanidad) y saltar
la primera sesión completa, sin procesos vivos al revisar; descarga ya
completa (1.056/1.056 fichas, 974 PDF, 80 sin transcripción, 2
errores declarados). Relanzado de forma reanudable y sin traducción a
las 12:12 CET (`setsid nohup`): bucle vivo reconstruyendo el CSV.
Interrupciones acumuladas: 41.

Sin sesiones nuevas que integrar: se mantiene lo integrado en la
tanda 43, **880 sesiones** únicas con Diario (49 Sanidad + 831
resto), 79.770 turnos, 979 personas, raíz RNG válida, base de datos
partida de 880 sesiones / 82 particiones. Descarga y etiquetado
completos salvo el Diario 672 de Sanidad, declarado no descargable
(49/50 en Sanidad); sesiones sin Diario/no descargables declaradas
(80 sin transcripción y 2 errores de descarga). Bloqueo: ninguno
para el etiquetado; aviso pendiente `@vicepresidente-tercero`
genérico en 8 órganos. Traducción al inglés: fase final pendiente
(73 sesiones con `-en.xml` ya existente, 807 sin traducir; decisión
de Rojo del 2026-12-29 17:07 CET). Esta revisión sigue activa hasta
que Rojo confirme desactivarla o la traducción también esté completa.

## Tanda 46 (2026-12-31 17:03 CET, orden de Rojo: fusionar PR #1 y procesar los 23 plenos + Diario 672)

PR #1 fusionado (`0b696f6`, documento `CORRECCION-24-PLENOS-FALTANTES.md`):
23 plenos que el denominador de mediateca no contaba sí tienen Diario
descargable (en la web oficial el enlace se llama «DD.SS. N», sin la
palabra «diario»). Causa precisa en local: los 23 PDF ya estaban
descargados de la mediateca pero con nombre `*_1-mib.pdf`, sin el
patrón `_xiii-ds-<N>`, y `construir_csv_sesiones.py` los descartaba;
verificada la cabecera «Número N» de los 23/23 y procesados sin
traducción (Diarios 93, 108, 118, 292, 301, 393, 543, 555, 569, 659,
670, 688, 721, 745, 763, 773, 811, 820, 829, 840, 857, 877, 913).
La descarga automática de `asambleamadrid.es/static/...` sigue dando
403; no hizo falta.

Diario 672 (Comisión de Sanidad, 02-02-2026) recuperado con navegador
en vivo: la ficha de mediateca existe pero su adjunto da 404; PDF
oficial descargado desde el navegador (37 pp., 415 KB), cabecera
verificada, procesado sin traducción e integrado con sus derivados
pesados en git como el resto de Sanidad.

Denominador corregido: **904 sesiones** integradas (plenos 101/102,
Sanidad 50/50), **87.824 turnos**, **996 personas** en el registro,
raíz RNG válida, 0 `@who` sin registro, base de datos particionada
regenerada. Pendiente solo el pleno del 17-18-12-2026, sin Diario
publicado aún (último listado: 919, 15-12-2026). Traducción al inglés
sigue diferida: 73 sesiones con `-en.xml`, 831 sin traducir. Aviso
pendiente `@vicepresidente-tercero` genérico en 8 órganos.
