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
  (apertura + 8 preguntas PCOC) y 15.437 palabras en los `seg`.
  **Válido contra el esquema estricto `ParlaMint-TEI.rng`** (ver
  «Validación»).
- **Informe de sesión:** [`informe-sesion-diario-737.md`](informe-sesion-diario-737.md)
  extrae del XML estructura, orden del día, oradores, grupos, turnos,
  palabras, réplicas observables, incidentes y límites del corpus.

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
   - `u who="#orador" ana="#chair|#guest|#regular"` por turno en orden
     cronológico —réplicas incluidas en la secuencia—, con `seg` por
     párrafo, `pb n` con la página impresa y `note type="transcriber"`
     para acotaciones. Roles: `#chair` presidencia (44 turnos), `#guest`
     comparecientes del Gobierno (14), `#regular` resto (25).
   - Las listas de personas y organizaciones no van en el componente: en
     ParlaMint viven en la cabecera de la raíz `teiCorpus`. El conversor
     imprime el registro por stdout (abajo) para construir esa raíz
     cuando haya varias sesiones.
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

- Sin raíz `teiCorpus` todavía: faltan `listPerson`/`listOrg`,
  taxonomías de roles y la decisión de `respStmt`/`funder` que exige su
  esquema. Los `@who` apuntan a las fichas de esa raíz pendiente, como en
  los corpus ParlaMint publicados.
- Dos `xml:id` para Rodríguez Roiloa por una errata del Diario
  («Director Geneal…» en un encabezado): se conserva tal cual y se
  unificará en el registro de personas, sin tocar el texto.
- `pb` recoge la última página impresa vista antes del turno; el número va
  al pie de cada página del Diario, así que puede ir una página por detrás
  del inicio real del turno. Precisión de página exacta: pendiente.
- Réplica/dúplica no se marcan aún en este ejemplo: es la siguiente capa,
  junto con afirmación/veredicto/evidencia enlazados por `xml:id` de turno.
- Sin anotación lingüística (lemas, sintaxis, entidades): eso es la capa
  ParlaMint.ana, posterior.

## Licencias

TEI: CC BY / BSD-2. Parla-CLARIN, corpus ParlaMint y esquemas `.rng` de
esta carpeta: CC BY 4.0 con atribución (CLARIN ERIC / consorcio
ParlaMint). El texto es el Diario oficial de la Asamblea de Madrid.
