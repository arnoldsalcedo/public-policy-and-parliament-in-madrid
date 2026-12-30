# Base de datos etiquetada de intervenciones parlamentarias

Un registro por turno de la Comisión de Sanidad de la Asamblea de Madrid,
XIII Legislatura (desde el 13-06-2023), consolidado desde el corpus TEI
Parla-CLARIN/ParlaMint de [`../ejemplo-tei/`](../ejemplo-tei/) y cruzado con
las etiquetas ya codificadas en los análisis del proyecto.

- [`turnos.tsv`](turnos.tsv) y [`turnos.csv`](turnos.csv): mismo contenido,
  5.014 turnos, 1.028.666 palabras. Generados con
  [`../metodologia/scripts/construir_base_datos_etiquetada.py`](../metodologia/scripts/construir_base_datos_etiquetada.py).

## Cobertura

**49 de 50 sesiones** (2023: 6/6; 2024: 15/15; 2025: 15/15; 2026: 13/14).
La única sesión no incluida es la del 02-02-2026 (Diario 672), no
descargable por la vía automática (404 en mediateca y 403 en el PDF
oficial, declarados); en diciembre de 2026 no consta sesión de la
Comisión según el buscador oficial. Denominador y límites por año en
[`../ejemplo-tei/SESIONES-SANIDAD-LEGISLATURA.md`](../ejemplo-tei/SESIONES-SANIDAD-LEGISLATURA.md).

## Esquema

| Campo | Contenido |
|---|---|
| `fecha`, `diario`, `sesion` | Fecha, número de Diario de Sesiones y sesión |
| `seccion`, `expediente`, `iniciativa` | Sección de debate, expediente (PCOC/PCOP/PNL…) y encabezado literal del punto del orden del día |
| `tema_iniciativa`, `grupo_proponente` | Temática y grupo proponente de la iniciativa (análisis de temáticas de legislatura; vacío en apertura, ruegos y preguntas y secciones sin expediente) |
| `turno_id`, `orador_id`, `orador` | Identificador del turno en su sesión y persona del registro `listPerson` |
| `grupo_org`, `cargo`, `rol` | Grupo parlamentario u organización, cargo y rol ParlaMint (`chair`/`guest`/`regular`) |
| `tipo_turno`, `responde_a` | `intervencion`/`replica`/`duplica` y turno al que responde (`@corresp`), donde está codificado |
| `palabras`, `texto` | Número de palabras y texto literal del turno |
| `etiquetas_frase` | Etiquetas de frase ya codificadas presentes en el turno: valores por grupo 2026, origen/posicionamientos de legislatura y «prioridad nacional», unidas por coincidencia literal de la frase codificada |
| `afirmaciones_veredictos_737` | Solo Diario 737: códigos de afirmación y veredicto de la capa propia enlazada (150 afirmaciones en 30 turnos) |

Las etiquetas de valores, posicionamientos, temáticas y veredictos son
metodología propia del proyecto, no de CLARIN/ParlaMint; su codificación
auditable está en los CSV de `../ejemplo-tei/`. Texto oficial del Diario
de Sesiones de la Asamblea de Madrid; codificación CC BY 4.0 con
atribución.

## Consulta por agentes (repo ligero)

La base está partida por órgano y año en `base-datos/<organo>/turnos-<año>.tsv`, con índice maestro en `base-datos/indice.tsv` (órgano, año, ruta, sesiones, turnos, palabras) y una fila por sesión en `base-datos/sesiones.tsv`, cuyas columnas `tei`/`tei_en` apuntan a `ejemplo-tei/<organo>/<año>/diario-…xml` (estructura por órgano y año desde 2026-12-30). Clave compuesta de turno: `<diario>-<turno_id>`, con campo `organo`. Para contar o filtrar, lee primero el índice y abre solo las particiones necesarias; no hace falta descargar todo el corpus.

En git viven el TEI, la traducción al inglés, los metadatos (`-meta.tsv`, `.registry`), los scripts, los informes y esta base partida. Los derivados lingüísticos pesados (`.ana.xml`, `.conllu`, `.vert`) de las tandas de expansión viven como assets de release por órgano: https://github.com/arnoldsalcedo/public-policy-and-parliament-in-madrid/releases/tag/derivados-v1 (Sanidad se conserva también en git para no romper enlaces existentes). Criterio para tandas futuras: mismo reparto, release nueva por lote de órganos y particiones regeneradas con `metodologia/scripts/particionar_base_datos.py`.
