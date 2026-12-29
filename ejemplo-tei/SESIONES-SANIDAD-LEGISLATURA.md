# Comisión de Sanidad, XIII Legislatura — consolidado

Rastreo completo desde la constitución de la XIII Legislatura
(13-06-2023) hasta el 28-12-2026, con el mismo proceso ParlaMint por
defecto por año: enumeración en el buscador oficial/mediateca
(Mesa y Portavoces excluidas), descarga de Diarios, TEI válido contra
`ParlaMint-TEI.rng`, réplica/dúplica y relaciones `@corresp`,
anotación `.ana` válida contra `ParlaMint-TEI.ana.rng`, derivados
CoNLL-U/vertical desde `.ana` y traducción automática al inglés
válida contra `ParlaMint-TEI.rng`. Sin capas propias nuevas; la skill
`analisis_intervencion_parlamentaria` no se ha tocado.

| Año | Sesiones (denominador) | Codificadas | Sin Diario / no descargable | Turnos | Palabras habladas |
|---|---:|---:|---|---:|---:|
| 2023 (desde 13-06) | 6 | 6 | — | 430 | 94.891 |
| 2024 | 15 | 15 | — | 1.664 | 337.412 |
| 2025 | 15 | 15 | — | 1.598 | 325.432 |
| 2026 | 14 | 13 | 02-02-2026, Diario 672 no descargable (403/404 declarados) | 1.322 | 270.706* |
| **Total legislatura** | **50** | **49** | **1 declarada** | **5.014** | **1.028.666 en `seg`** |

\* 2026 según la raíz al cierre de ese año; el total es recuento de
palabras en `seg` de las 49 sesiones codificadas.

Detalle por año: `SESIONES-SANIDAD-2023.md`,
`SESIONES-SANIDAD-2024.md`, `SESIONES-SANIDAD-2025.md` y
`SESIONES-SANIDAD-2026.md` (enumeración, Diarios, método, límites y
personas nuevas de cada año). En diciembre de 2026 no consta sesión
de la Comisión según el buscador oficial a 28-12-2026.

Raíz `ParlaMint-ES-MAD.xml`: 49 XInclude en orden cronológico,
198 registros de persona, válida contra `ParlaMint-teiCorpus.rng`;
ningún `@who` de las 49 sesiones queda sin registro. Límites
heredados y declarados en los documentos por año: roles del
conversor tal cual (presidentas/es de asociaciones `#chair`,
comparecientes sin «DIRECTOR» `#regular`), identificadores genéricos
de Mesa (`presidenta`, `vicepresidente`, `secretaria`…) cuyo titular
cambia a lo largo de la legislatura —la presidencia de 2023 era Alma
Lucía Ezcurra Almansa y la de 2026 Susana Pérez Quislant, ambas bajo
`presidenta`—, erratas del Diario conservadas (`secretria`,
POSTABORTO/POSTPARTO), acotaciones residuales en `head` y sin
tiempos por turno.
