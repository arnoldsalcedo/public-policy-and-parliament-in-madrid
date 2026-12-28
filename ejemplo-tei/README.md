# Primer ejemplo TEI Parla-CLARIN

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
- **Resultado:** `diario-737-2026-04-06-comision-sanidad.xml` — componente
  TEI de sesión con 83 turnos (`u`), 12 oradores, 9 `debateSection`
  (apertura + 8 preguntas PCOC) y 15.437 palabras en los `seg`. Cada
  turno lleva tipo según la secuencia PCOC: **62 intervención, 13
  réplica y 8 dúplica** (ver «Método»). **Válido contra el esquema
  estricto `ParlaMint-TEI.rng`** (ver «Validación»).
- **Informe de sesión:** [`informe-sesion-diario-737.md`](informe-sesion-diario-737.md)
  extrae del XML estructura, orden del día, oradores, grupos, turnos,
  palabras, réplicas y dúplicas codificadas, incidentes y límites del
  corpus.
- **Raíz del corpus:** `ParlaMint-ES-MAD.xml` (`teiCorpus`) con `listOrg`
  (6 organizaciones: Asamblea, cuatro grupos parlamentarios y Gobierno),
  `listPerson` (141 registros: las 136 personas de la mediateca más los
  comparecientes de la sesión; Rodríguez Roiloa dos veces por la errata
  «Director Geneal…»), taxonomías de roles (`chair`/`guest`/`regular`),
  de reunión (`parla.sitting`/`parla.term`) y de tipo de turno
  (`turno.intervencion`/`turno.replica`/`turno.duplica`), `respStmt`/
  `funder` y XInclude del componente. **Válida contra
  `ParlaMint-teiCorpus.rng`**; ningún `@who` ni `@ana` del componente
  queda sin registro/categoría.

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
     impresa y `note type="transcriber"` para acotaciones. Roles:
     `#chair` presidencia (44 turnos), `#guest` comparecientes del
     Gobierno (14), `#regular` resto (25).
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
     Conteos del Diario 737: **62 intervención** (44 presidencia + 12
     diputadas/os: 4 de apertura y 8 formulaciones + 6 respuestas
     codificadas), **13 réplica** y **8 dúplica**; en palabras, 10.064 /
     3.214 / 2.159 de 15.437.
   - Las listas de personas y organizaciones no van en el componente: en
     ParlaMint viven en la cabecera de la raíz `teiCorpus`
     (`ParlaMint-ES-MAD.xml`, construida por `construir_raiz_corpus.py`).
3. El ajuste a la cabecera ParlaMint no tocó el texto: los 83 turnos con
   sus `seg` son idénticos a la primera versión, que era XML bien formado
   pero no válida (7 errores de cabecera/estructura).

## Validación

Puerta de validación reproducible desde esta carpeta (`validar_tei.py` +
esquemas oficiales `ParlaMint-TEI.rng`, `ParlaMint.rng` y
`ParlaMint-teiCorpus.rng`, de
<https://github.com/clarin-eric/ParlaMint/tree/main/Schema>, CC BY 4.0):

```bash
python3 validar_tei.py diario-737-2026-04-06-comision-sanidad.xml
# XML bien formado: diario-737-2026-04-06-comision-sanidad.xml (raíz <TEI>)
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

## Límites declarados

- Registro de personas completo: las 136 personas del índice de la
  mediateca (XIII Legislatura, 4 páginas, enumeradas en navegador en
  vivo el 28-12-2026) con grupo parlamentario, más los comparecientes
  de la sesión codificada; 141 registros en `listPerson`, raíz válida
  contra `ParlaMint-teiCorpus.rng`.
- Dos `xml:id` para Rodríguez Roiloa por una errata del Diario
  («Director Geneal…» en un encabezado): se conserva tal cual y se
  unificará en el registro de personas, sin tocar el texto.
- `pb` recoge la última página impresa vista antes del turno; el número va
  al pie de cada página del Diario, así que puede ir una página por detrás
  del inicio real del turno. Precisión de página exacta: pendiente.
- Réplica/dúplica se marcan por tipo de turno, pero sin relación
  explícita de respuesta a un turno anterior concreto; y dos respuestas
  (`u71`, `u76`) y dos dúplicas (`u79`, `u82`) de Nieves González y
  Jimeno Alcalde siguen incrustadas en turnos de la presidenta, así que
  cuentan como intervención de presidencia en los conteos codificados:
  las dúplicas reales de la sesión son 10, no 8. La siguiente capa es
  afirmación/veredicto/evidencia enlazados por `xml:id` de turno.
- Sin anotación lingüística (lemas, sintaxis, entidades): eso es la capa
  ParlaMint.ana, posterior.

## Licencias

TEI: CC BY / BSD-2. Parla-CLARIN, corpus ParlaMint y esquemas `.rng` de
esta carpeta: CC BY 4.0 con atribución (CLARIN ERIC / consorcio
ParlaMint). El texto es el Diario oficial de la Asamblea de Madrid.
