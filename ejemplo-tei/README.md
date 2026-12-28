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
- **Resultado:** `diario-737-2026-04-06-comision-sanidad.xml` — 83 turnos
  (`u`), 12 oradores, 9 debates (apertura + 8 preguntas PCOC).

## Método

1. Texto del Diario con `pdftotext -layout`.
2. `convertir_diario_tei.py` codifica según Parla-CLARIN (personalización TEI
   de CLARIN para corpus parlamentarios):
   - `teiHeader` con título, fuente, `listPerson` (oradores y grupo cuando
     consta verificado) y `settingDesc` (órgano y fecha).
   - `div type="session"` → `div type="debate"` por punto del orden del día,
     con su expediente (PCOC-… RGEP.…).
   - `u who="#orador"` por turno en orden cronológico —réplicas incluidas en
     la secuencia—, con `seg` por párrafo, `pb n` con la página impresa y
     `note type="transcriber"` para acotaciones.
3. XML bien formado verificado (83 `u`). La validación contra el esquema
   RelaxNG oficial `parla-clarin/Schema/parla-clarin.rng`
   (github.com/clarin-eric/parla-clarin) se intentó con lxml y no completó
   en esta máquina (compilación del esquema >110 s): **validación de esquema
   pendiente**, no se afirma conformidad formal todavía.

## Límites declarados

- El grupo parlamentario solo se codifica cuando consta verificado; el resto
  de oradores va por su denominación en el Diario, sin afiliación inventada.
- `pb` recoge la última página impresa vista antes del turno; el número va
  al pie de cada página del Diario, así que puede ir una página por detrás
  del inicio real del turno. Precisión de página exacta: pendiente.
- Réplica/dúplica no se marcan aún como atributo: es la siguiente capa,
  junto con afirmación/veredicto/evidencia enlazados por `xml:id` de turno.
- Sin anotación lingüística (lemas, sintaxis, entidades): eso es la capa
  ParlaMint.ana, posterior.

## Licencias

TEI: CC BY / BSD-2. Parla-CLARIN y corpus ParlaMint: CC BY 4.0 con
atribución. El texto es el Diario oficial de la Asamblea de Madrid.
