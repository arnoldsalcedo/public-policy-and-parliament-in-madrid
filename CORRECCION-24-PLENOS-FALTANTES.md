# Corrección: los 24 plenos "faltantes" SÍ tienen Diario de Sesiones descargable

**Fecha:** 31/12/2026
**Repo afectado:** `arnoldsalcedo/public-policy-and-parliament-in-madrid`
**Corpus:** `ejemplo-tei/` (XIII Legislatura, Comisión de Sanidad completa + pleno y comisiones parciales)

---

## 1. El error

El policy brief del proyecto *«Discurso Nacionalista en Europa»* y el informe de cobertura
(`output/informe_cobertura_corpus_madrid.md` en `arnoldsalcedo/discurso-nacionalista-europa`)
afirmaban que el corpus TEI de plenos de Madrid tenía **78/102 plenos** y que parte de los
faltantes podían no ser descargables.

Esa suposición era **incorrecta**. Verificado con navegador real (Playwright/CDP), **23 de
los 24 plenos faltantes tienen su Diario de Sesiones (DD.SS.) publicado y descargable** en la
web oficial de la Asamblea de Madrid. Solo 1 (2026-12-17, pleno muy reciente) no está
publicado aún.

El motivo del malentendido: el enlace al diario en la web se llama **«DD.SS. N»** (no contiene
la palabra "diario"), por lo que un filtro léxico por "diario" no lo detectaba.

## 2. Los 23 diarios de sesión descargables (con enlace exacto)

URL patrón: `https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-<N>.pdf`

| # | Fecha del pleno | id sesión | DD.SS. | Enlace directo (descargable) |
|---|---|---|---|---|
| 1 | 2023-11-23 | 1T-962 | 93 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-93.pdf |
| 2 | 2023-12-14 | 1T-965 | 108 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-108.pdf |
| 3 | 2023-12-21 | 1T-966 | 118 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-118.pdf |
| 4 | 2024-09-19 | 1T-994 | 292 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-292.pdf |
| 5 | 2024-10-03 | 1T-999 | 301 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-301.pdf |
| 6 | 2024-12-19 | 1T-1018 | 393 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-393.pdf |
| 7 | 2025-06-12 | 1T-1050 | 543 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-543.pdf |
| 8 | 2025-06-19 | 1T-1052 | 555 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-555.pdf |
| 9 | 2025-09-18 | 1T-1056 | 569 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-569.pdf |
| 10 | 2025-12-11 | 1T-1075 | 659 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-659.pdf |
| 11 | 2025-12-18 | 1T-1077 | 670 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-670.pdf |
| 12 | 2026-02-12 | 1T-1080 | 688 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-688.pdf |
| 13 | 2026-03-12 | 1T-1083 | 721 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-721.pdf |
| 14 | 2026-04-09 | 1T-1086 | 745 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-745.pdf |
| 15 | 2026-04-23 | 1T-1088 | 763 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-763.pdf |
| 16 | 2026-05-07 | 1T-1089 | 773 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-773.pdf |
| 17 | 2026-06-11 | 1T-1094 | 811 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-811.pdf |
| 18 | 2026-06-18 | 1T-1096 | 820 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-820.pdf |
| 19 | 2026-09-17 | 1T-1099 | 829 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-829.pdf |
| 20 | 2026-10-01 | 1T-1101 | 840 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-840.pdf |
| 21 | 2026-10-15 | 1T-1104 | 857 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-857.pdf |
| 22 | 2026-11-05 | 1T-1106 | 877 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-877.pdf |
| 23 | 2026-12-10 | 1T-1111 | 913 | https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-913.pdf |

**Único sin DD.SS.:** 2026-12-17 (1T-1112) — pleno muy reciente, diario aún no publicado.

## 3. Cómo ejecutar la corrección (completar el corpus a 101/102 plenos)

Para cada uno de los 23 PDFs de la tabla anterior:

```bash
# 1. Descargar el diario
wget -O "XIII-DS-<N>.pdf" "https://www.asambleamadrid.es/static/doc/publicaciones/XIII-DS-<N>.pdf"
#    (HTTP 200, application/pdf, ~1.0-1.4 MB; verificado)

# 2. Convertir a TEI Parla-CLARIN con el pipeline del corpus
python3 convertir_diario_tei.py "XIII-DS-<N>.pdf" \
  --fecha "<YYYY-MM-DD>" \
  --org "pleno" \
  --raiz "ParlaMint-ES-MAD.xml"

# 3. Validar contra el esquema estricto ParlaMint
python3 validar_tei.py "ejemplo-tei/pleno/<año>/diario-<N>-<fecha>-pleno.xml"

# 4. (Opcional) Anotación lingüística, derivados CoNLL-U/vertical y traducción -en
python3 anotar_linguistico_ana.py ...
python3 convertir_tei_derivados.py ... --raiz ParlaMint-ES-MAD.xml
python3 traducir_diario_tei_en.py ... --download
```

> **Nota:** los scripts (`convertir_diario_tei.py`, `validar_tei.py`, `anotar_linguistico_ana.py`,
> `convertir_tei_derivados.py`, `traducir_diario_tei_en.py`) viven en la raíz de
> `ejemplo-tei/` y están documentados en `ejemplo-tei/README.md`. La página de cada sesión
> (para `Orden del Día`, `Asistentes` y contexto) se abre en:
> `https://www.asambleamadrid.es/actividad/sesiones/sesion?sesion=<id>` (p. ej. `1T-1111`).

## 4. Resultado esperado

Tras procesar los 23 diarios, el corpus de plenos pasa de **78/102 a 101/102 (98%)**.
Solo quedaría pendiente el pleno de **2026-12-17** (1T-1112) hasta que la Asamblea publique
su Diario de Sesiones.

## 5. Fuentes

- Buscador oficial de sesiones: https://www.asambleamadrid.es/actividad/sesiones
- Datos crudos (verificación navegador): `Discurso nacionalista Europa/input/calendario_asamblea/verificacion_diarios_plenos_faltantes.json`
- Informe de cobertura: `Discurso nacionalista Europa/output/informe_cobertura_corpus_madrid.md`