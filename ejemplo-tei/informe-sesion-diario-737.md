# Informe de sesión desde el XML TEI ParlaMint

> **Actualización (28-12-2026):** el conversor ya reconoce los
> encabezados de compareciente con cargo largo partidos entre líneas:
> las respuestas antes incrustadas de Nieves González y Jimeno Alcalde
> son turnos propios, ruegos y preguntas tiene sección propia y el pie
> editorial quedó fuera. El componente actual tiene **88 turnos en 10
> secciones (65 intervención, 13 réplica, 10 dúplica; 15.349
> palabras)** y sigue válido contra ParlaMint. Los conteos de abajo
> describen la versión anterior (83 turnos codificados, 87
> intervenciones reconstruidas) y quedan como registro de aquel límite.
>
> **Capa mínima, parte 2 (28-12-2026):** cargo, mandato XIII
> Legislatura y sustituciones constan como metadatos en la raíz
> `teiCorpus`; 31 turnos llevan `@corresp` explícito al turno al que
> responden; pausas, rumores, palabras no percibidas y
> apertura/cierre son eventos `incident`/`vocal`/`gap` (quedan 4
> `(Pausa.)` en `head` de sección). Palabras habladas en `seg`:
> 15.334. Componente y raíz siguen válidos contra ParlaMint.

## Comisión de Sanidad, 6 de abril de 2026 — Diario de Sesiones núm. 737

Este informe se ha generado exclusivamente a partir del componente TEI
[`diario-737-2026-04-06-comision-sanidad.xml`](diario-737-2026-04-06-comision-sanidad.xml),
válido contra `ParlaMint-TEI.rng`. No incorpora fact checking ni información
externa sobre el fondo de las intervenciones. Cuando un dato se recupera del
texto de una cabecera o se infiere de la secuencia de turnos, se indica
expresamente, porque no está codificado como metadato estructurado.

## Resumen ejecutivo

- La sesión queda representada como **un componente TEI de sesión** con
  **9 secciones de debate** (`debateSection`): apertura y ocho preguntas
  orales en comisión (PCOC).
- El XML contiene **83 turnos codificados** (`u`), **161 segmentos**
  (`seg`) y **15.437 palabras** en los segmentos. La cifra coincide con el
  `extent` de la cabecera.
- Hay **12 identificadores de orador** en los atributos `@who`, pero no
  equivalen a 12 personas correctamente resueltas:
  - Miguel Rodríguez Roiloa aparece con dos identificadores por una errata
    del Diario («Director Geneal…»).
  - José Nieves González y Pilar Jimeno Alcalde no tienen turno propio:
    sus respuestas están incrustadas en cuatro turnos atribuidos a la
    presidenta.
  - Corrigiendo solo esa segmentación, se obtienen **87 intervenciones**
    y **13 personas** que hablan.
- Por roles codificados, el reparto inicial es 44 turnos de presidencia
  (`#chair`), 25 de diputadas y diputados (`#regular`) y 14 de
  comparecientes del Gobierno (`#guest`). Tras separar las respuestas
  incrustadas, el reparto real de palabras cambia mucho: **51,7 %**
  diputadas y diputados, **41,6 %** comparecientes y **6,7 %** presidencia.
- Cada turno lleva además tipo según la secuencia PCOC, en el segundo
  token de `@ana`: **62 intervención, 13 réplica y 8 dúplica** sobre los
  83 turnos codificados (10.064, 3.214 y 2.159 palabras). Dos respuestas
  y dos dúplicas incrustadas en turnos de la presidenta no cuentan como
  tales en esa cifra: las dúplicas reales son 10 (ver §5).
- El corpus permite reconstruir con precisión el orden del día, quién habla,
  en qué orden, sobre qué iniciativa, con qué extensión, con qué texto
  literal y en qué posición de la secuencia pregunta-respuesta-réplica-
  dúplica. Todavía no permite responder de forma estructurada a qué turno
  concreto responde cada réplica, cuánto duró cada turno, qué
  afirmaciones son verdaderas o qué recepción tuvieron.

## 1. Estructura recuperable del XML

### 1.1. Cabecera

La cabecera TEI (`teiHeader`) conserva:

| Campo | Valor codificado |
|---|---|
| Identificador del componente | `ParlaMint-ES-MAD_2026-04-06-comision-de-sanidad-737` |
| Lengua | Español (`xml:lang="es"`) |
| Tipo de sesión | `#parla.sitting` |
| Título | Diario de Sesiones núm. 737, Comisión de Sanidad, 2026-04-06 |
| Órgano | Asamblea de Madrid, Comisión de Sanidad |
| Legislatura | XIII (`meeting ana="#parla.term" n="XIII"`) |
| Extensión declarada | 83 intervenciones y 15.437 palabras |
| Fuente | Diario de Sesiones de la Asamblea de Madrid núm. 737 |
| Enlace de mediateca | Conservado en `sourceDesc/bibl/idno` |
| Licencia de la codificación | CC BY 4.0 |
| Fecha de la sesión | 2026-04-06 |
| Fecha de codificación | 2026-12-28 |

La hora de apertura y cierre no está en metadatos temporales estructurados:
consta en el texto. La sesión se abre a las **16:01** y se levanta a las
**17:28**, es decir, dura **87 minutos** según las acotaciones del Diario.

### 1.2. Cuerpo

La jerarquía efectiva es:

```text
TEI (@xml:id, @xml:lang="es", @ana="#parla.sitting")
├── teiHeader
│   ├── fileDesc
│   ├── encodingDesc
│   ├── profileDesc/settingDesc
│   └── revisionDesc
└── text/body
    └── div type="debateSection" × 9
        ├── head
        └── u (@xml:id, @who, @ana) × 83 en total
            ├── pb (página impresa, cuando consta)
            └── seg × 161 en total
```

Elementos principales:

| Elemento | Recuento | Información que aporta |
|---|---:|---|
| `div type="debateSection"` | 9 | Apertura y puntos del orden del día |
| `head` | 9 | Expediente, iniciativa, autoría, objeto y compareciente |
| `u` | 83 | Turno en orden cronológico |
| `seg` | 161 | Párrafos o segmentos dentro de cada turno |
| `pb` | 74 | Página impresa asociada al turno |
| `note type="transcriber"` | 1 | Apertura de la sesión a las 16:01 |

Las cabeceras `head` suman **755 palabras** adicionales. No están incluidas
en las 15.437 palabras de los turnos. Contienen gran parte de la información
procedimental: expediente, grupo de la persona que pregunta, objeto literal
de la PCOC y compareciente. Por tanto, excluirlas del recuento de palabras
es correcto para medir intervenciones, pero excluirlas del análisis perdería
metadatos esenciales que hoy solo existen como texto.

## 2. Orden del día y estructura de la sesión

La apertura registra sustituciones y una reordenación completa de las
preguntas. El orden efectivamente tramitado fue:

| Orden | Sección XML | Iniciativa | Pregunta | Grupo* | Compareciente | Turnos | Palabras |
|---:|---|---|---|---|---|---:|---:|
| — | `debate-1` | Apertura | Sustituciones y reordenación | — | — | 9 | 297 |
| 1 | `debate-2` | PCOC-707/2025 | Atracción de profesionales ante la crisis de recursos humanos | Vox | Miguel Rodríguez Roiloa | 8 | 1.654 |
| 2 | `debate-3` | PCOC-425/2026 | Cantidad abonada por hora de guardia médica | Socialista | Miguel Rodríguez Roiloa | 8 | 1.936 |
| 3 | `debate-4` | PCOC-5351/2025 | Acceso sin acoso a clínicas acreditadas de IVE | Socialista | Almudena Quintana Morgado | 8 | 1.871 |
| 4 | `debate-5` | PCOC-400/2026 | Hospitales de concesión de obra pública | Socialista | Almudena Quintana Morgado | 12 | 1.953 |
| 5 | `debate-6` | PCOC-828/2026 | Infraestructuras de Atención Primaria en la zona del Centro de Salud Goya | Más Madrid | Almudena Quintana Morgado | 14 | 1.673 |
| 6 | `debate-7` | PCOC-1130/2025 | Aumento de la tasa de IVE | Vox | Andradas Aragonés | 10 | 2.176 |
| 7 | `debate-8` | PCOC-5255/2025 | Acceso a medicamentos extranjeros | Más Madrid | José Nieves González | 5 codificados | 1.837 |
| 8 | `debate-9` | PCOC-5263/2025 | Confidencialidad del registro de objetores a la ayuda para morir | Más Madrid | Pilar Jimeno Alcalde | 9 codificados | 2.040 |

\* El grupo se recupera del texto de `head` o de la apertura. No hay todavía
una lista estructurada de organizaciones (`listOrg`) en el componente.

El punto de **ruegos y preguntas** no tiene `debateSection` propia: aparece
dentro del último turno de la presidenta (`u83`), junto con el cierre y el
pie editorial del Diario. Es recuperable por búsqueda textual, pero no como
unidad estructural comparable a los demás puntos.

### Reordenación

Del turno `u9` se puede reconstruir el cambio de orden:

- PCOC-425/2026: del punto 7 al 2.
- PCOC-5351/2025: del punto 5 al 3.
- PCOC-400/2026: del punto 6 al 4.
- PCOC-828/2026: del punto 8 al 5.
- PCOC-1130/2025: del punto 2 al 6.
- PCOC-5255/2025: del punto 3 al 7.
- PCOC-5263/2025: del punto 4 al 8.

La PCOC-707/2025 quedó como primer punto. Esta información es valiosa para
estudiar agenda y procedimiento, pero actualmente depende de leer el texto
de `u9`; no hay atributos de posición original y posición final.

## 3. Oradores, grupos y roles

### 3.1. Roles

ParlaMint distingue en este ejemplo tres roles mediante `@ana`:

- `#chair`: presidencia.
- `#regular`: diputadas y diputados.
- `#guest`: comparecientes del Gobierno.

| Rol | Turnos codificados | Palabras codificadas | Intervenciones tras corregir incrustaciones | Palabras corregidas | % de palabras |
|---|---:|---:|---:|---:|---:|
| Presidencia (`#chair`) | 44 | 2.558 | 44 | 1.036 | 6,7 % |
| Diputadas/os (`#regular`) | 25 | 7.982 | 25 | 7.982 | 51,7 % |
| Comparecientes (`#guest`) | 14 | 4.897 | 18 | 6.419 | 41,6 % |
| **Total** | **83** | **15.437** | **87** | **15.437** | **100 %** |

La corrección consiste en separar los segmentos de Nieves González y Jimeno
Alcalde de los turnos `u71`, `u76`, `u79` y `u82`. Esas respuestas suman
**1.522 palabras** que el XML atribuye formalmente a la presidenta. Por eso,
la validez contra el esquema no debe confundirse con corrección semántica de
la atribución.

Además, las 755 palabras de las cabeceras contienen presentación procedimental
de la presidencia e información de las iniciativas. Si se sumaran sin más a la
presidencia, su peso aumentaría, pero se mezclarían texto del Diario,
presentación oral y metadatos de iniciativa. Deben tratarse como capa
separada hasta decidir su codificación definitiva.

### 3.2. Personas

| Persona | Rol | Grupo o condición recuperable | Intervenciones corregidas | Palabras | % |
|---|---|---|---:|---:|---:|
| Marta Carmona Osorio | `#regular` | Más Madrid | 10 | 3.047 | 19,7 % |
| Almudena Quintana Morgado | `#guest` | Directora general Asistencial | 8 | 2.325 | 15,1 % |
| Miguel Rodríguez Roiloa | `#guest` | Director general de Recursos Humanos y Relaciones Laborales | 4 | 1.625 | 10,5 % |
| Carlos Moreno Vinués | `#regular` | Socialista | 3 | 1.125 | 7,3 % |
| Belén González | `#regular` | Vox, por sustitución en la PCOC-1130/2025 | 3 | 1.110 | 7,2 % |
| Lorena Morales Porro | `#regular` | Socialista | 2 | 1.067 | 6,9 % |
| Andradas Aragonés | `#guest` | Directora general de Salud Pública | 2 | 947 | 6,1 % |
| Sara Bonmati García | `#regular` | Socialista | 3 | 857 | 5,6 % |
| José Nieves González | `#guest` | Director general de Gestión Económico-Financiera | 1 | 787 | 5,1 % |
| Raquel Barrero Alba | `#regular` | Vox | 3 | 759 | 4,9 % |
| Pilar Jimeno Alcalde | `#guest` | Directora general de Inspección y Ordenación Sanitaria | 3 | 735 | 4,8 % |
| Presidenta | `#chair` | Presidencia; el XML no codifica su nombre | 44 | 1.036 | 6,7 % |
| Marbán de Frutos | `#regular` | Popular | 1 | 17 | 0,1 % |

Notas de identidad:

- Rodríguez Roiloa suma 1.146 palabras bajo el identificador correcto y 479
  bajo el identificador con errata. La tabla ya los unifica.
- La presidenta aparece solo como `#presidenta`. Su nombre consta en la
  identificación documental del ejemplo, pero no como persona estructurada
  dentro del XML.
- Marbán de Frutos solo interviene para comunicar sustituciones del Grupo
  Popular. No formula ninguna de las ocho preguntas.
- Belén González formula la pregunta registrada a iniciativa de Ana María
  Cuartero Lorenzo. El XML conserva ambos datos en texto, pero no codifica la
  relación de sustitución.

### 3.3. Palabras por grupo parlamentario

Recuperando el grupo desde las cabeceras y la apertura:

| Grupo | Personas que hablan | Turnos | Palabras | % de la sesión | % de palabras de diputadas/os |
|---|---:|---:|---:|---:|---:|
| Socialista | 3 | 8 | 3.049 | 19,8 % | 38,2 % |
| Más Madrid | 1 | 10 | 3.047 | 19,7 % | 38,2 % |
| Vox | 2 | 6 | 1.869 | 12,1 % | 23,4 % |
| Popular | 1 | 1 | 17 | 0,1 % | 0,2 % |

La lectura correcta no es que el Grupo Popular apenas participara en la
sesión en sentido político general: en esta sesión respondían comparecientes
del Gobierno y las preguntas eran de Vox, Socialista y Más Madrid. El corpus
mide presencia oral en el Diario, no asistencia, trabajo previo ni influencia.

Por iniciativa, Socialista y Más Madrid formularon tres preguntas cada uno;
Vox, dos. Carmona Osorio concentró las tres de Más Madrid.

## 4. Turnos y extensión de las intervenciones

### 4.1. Distribución general

Con los 83 turnos tal como están codificados:

- Media: **186,0 palabras** por turno.
- Mediana: **43 palabras**.
- Mínimo: **3 palabras**.
- Máximo: **991 palabras**.
- 24 turnos tienen 10 palabras o menos.
- 21 tienen entre 11 y 50.
- 12 tienen entre 51 y 200.
- 15 tienen entre 201 y 500.
- 11 superan las 500.

La diferencia entre media y mediana muestra la estructura real de una sesión
de control: muchos turnos breves de ordenación por la presidencia y un número
menor de intervenciones sustantivas largas.

Tras separar las cuatro respuestas incrustadas, hay 87 intervenciones, con
media de **177,4 palabras** y mediana de **29**.

### 4.2. Extensión por rol

| Rol corregido | Intervenciones | Media | Mediana | Mínimo | Máximo |
|---|---:|---:|---:|---:|---:|
| Presidencia | 44 | 23,5 | 9 | 3 | 195 |
| Diputadas/os | 25 | 319,3 | 234 | 4 | 991 |
| Comparecientes | 18 | 356,6 | 383 | 60 | 787 |

La presidencia interviene con mucha frecuencia, pero normalmente para dar la
palabra, recordar tiempos o cerrar iniciativas. Su turno corregido más largo
es `u9`, con 195 palabras, dedicado a explicar la reordenación del orden del
día.

Las intervenciones sustantivas más largas son:

| Turno | Orador/a | Sección | Palabras |
|---|---|---|---:|
| `u64` | Belén González | PCOC-1130/2025 | 991 |
| `u18` | Carlos Moreno Vinués | PCOC-425/2026 | 969 |
| `u26` | Lorena Morales Porro | PCOC-5351/2025 | 833 |
| `u75` | Marta Carmona Osorio | PCOC-5263/2025 | 796 |
| `u10` | Raquel Barrero Alba | PCOC-707/2025 | 704 |
| `u46` | Marta Carmona Osorio | PCOC-828/2026 | 681 |
| `u70` | Marta Carmona Osorio | PCOC-5255/2025 | 615 |

La respuesta incrustada de Nieves González suma 787 palabras y sería la
cuarta intervención más larga si tuviera turno propio.

### 4.3. Segmentos

Los 83 turnos contienen 161 `seg`:

- 54 turnos tienen un solo segmento.
- 6 tienen dos.
- 8 tienen tres.
- 9 tienen cuatro.
- 3 tienen cinco.
- 1 tiene seis.
- 2 tienen siete.

Esto permite analizar estructura interna por párrafos, localizar pasajes y
enlazar anotaciones futuras a un turno o segmento concreto. Todavía no hay
segmentación en frases, tokens, lemas ni sintaxis: esa sería la capa
lingüística tipo ParlaMint.ana.

## 5. Réplicas, dúplicas y secuencia de interacción

Las réplicas y dúplicas **están marcadas** en el XML: el segundo token de
`@ana` de cada `u` lleva el tipo de turno (taxonomía `parla-turnos` de la
raíz `teiCorpus`). Regla de codificación, por bando y no por nombre —el
encabezado del compareciente incluye el cargo y puede variar o traer
erratas entre turnos—: en cada PCOC el primer turno de cada bando es
`#turno.intervencion` (formulación de quien pregunta, respuesta de quien
comparece), los posteriores de quien pregunta son `#turno.replica` y los
posteriores de quien comparece, `#turno.duplica`, incluidas rondas extra
por tiempo restante y continuaciones tras aviso de la presidencia.
Presidencia y apertura: intervención. No hay relación explícita de
respuesta a un turno anterior concreto.

Conteos sobre los 83 turnos codificados:

| Tipo | Turnos | Palabras | Composición |
|---|---:|---:|---|
| Intervención | 62 | 10.064 | 44 presidencia + 12 diputadas/os (4 apertura, 8 formulaciones) + 6 respuestas codificadas |
| Réplica | 13 | 3.214 | Turnos posteriores de quien pregunta |
| Dúplica | 8 | 2.159 | Turnos posteriores codificados de quien comparece |
| **Total** | **83** | **15.437** | |

La estructura en las ocho PCOC es:

- **21 turnos codificados** de la persona que pregunta dentro de las
  secciones PCOC: 8 formulaciones y **13 réplicas**. Dos réplicas son
  continuaciones breves tras una llamada de atención de la presidencia
  (`u56` y `u66`), por lo que quedan **11 réplicas sustantivas**.
- Hay **14 turnos codificados** de comparecientes: 6 respuestas y
  **8 dúplicas**. Tras corregir las incrustaciones son **18
  intervenciones**: 8 primeras respuestas y 10 posteriores, porque dos
  respuestas (`u71`, `u76`) y dos dúplicas (`u79`, `u82`) de Nieves
  González y Jimeno Alcalde están dentro de turnos de la presidenta y en
  los conteos codificados figuran como intervención de presidencia.
- La presidencia ordena casi todos los cambios de turno. Solo aparece la
  palabra «dúplica» en `u57`, cuando concede expresamente ese turno a
  Quintana Morgado (`u58`, codificado dúplica).

Patrones por iniciativa:

| Iniciativa | Turnos de quien pregunta | Respuestas del Gobierno | Réplicas codificadas | Dúplicas codificadas | Observación |
|---|---:|---:|---|---|---|
| PCOC-707/2025 | 2 | 2 | `u14` | `u16` | Pregunta, respuesta, réplica breve y dúplica |
| PCOC-425/2026 | 2 | 2 | `u22` | `u24` | Misma estructura; `u24` es dúplica aunque el encabezado de `u20` trae la errata «Director Geneal…» |
| PCOC-5351/2025 | 2 | 2 | `u30` | `u32` | Misma estructura |
| PCOC-400/2026 | 3 | 3 | `u38`, `u42` | `u40`, `u44` | Formulación breve y dos rondas sustantivas |
| PCOC-828/2026 | 4 codificados | 3 | `u50`, `u54`, `u56` | `u52`, `u58` | Tercer turno y continuación de 9 palabras tras interrupción presidencial |
| PCOC-1130/2025 | 3 codificados | 2 | `u64`, `u66` | `u68` | Continuación de 23 palabras tras aviso de tiempo |
| PCOC-5255/2025 | 2 | 1 incrustada | `u73` | — | La presidencia no concede más tiempo al compareciente |
| PCOC-5263/2025 | 3 | 3 incrustadas | `u78`, `u81` | — codificadas; 2 incrustadas | Tres rondas, con respuestas incrustadas en turnos de presidencia |

Por tanto, el corpus ya permite estudiar **secuencias de interacción** de
forma automática y comparable por tipo de turno. Para precisión analítica
quedan las relaciones explícitas de respuesta a un turno anterior y
separar las respuestas incrustadas en turnos de la presidenta.

## 6. Incidentes, pausas y acotaciones

No hay elementos `incident` ni `vocal` en este XML. Las acotaciones quedan
dentro del texto de los `seg` o, en un caso, como `note`.

Recuento textual de paréntesis en el cuerpo:

| Acotación | Veces | Dónde consta |
|---|---:|---|
| `(Pausa.)` | 7 | Apertura, cabeceras y cierre |
| Apertura a las 16:01 | 1 | `note type="transcriber"` |
| Palabras no percibidas por micrófono apagado | 1 | Inicio de `u60` |
| `(Rumores.)` | 1 | Cierre, `u83` |
| Cierre a las 17:28 | 1 | `u83` |

Los paréntesis con nombres —`(Nieves González)` y `(Jimeno Alcalde)`— no son
incidentes: son restos del encabezado de orador dentro del turno de la
presidenta y señalan precisamente el error de segmentación.

En consecuencia, hoy se pueden localizar pausas, rumores y problemas de
audición por búsqueda textual, pero no contarlos como eventos estructurados
ni distinguirlos automáticamente de otros paréntesis. Tampoco hay marcas de
aplausos, protestas, interrupciones solapadas, tono, volumen o gestualidad.

## 7. Páginas y trazabilidad

- Hay **74 marcas `pb`**.
- Las páginas impresas asociadas van de **33634 a 33663**, con 30 valores
  distintos.
- Los nueve turnos de apertura no tienen `pb`.
- Cada turno sustantivo puede localizarse aproximadamente en el Diario
  mediante su `xml:id`, su sección y su página.

La precisión de página es limitada: `pb` recoge la última página impresa
vista antes del turno y puede ir una página por detrás del inicio real. El
corpus sirve para volver al Diario, pero todavía no garantiza cita exacta de
página para cada turno.

La trazabilidad fuerte está en los identificadores:

- Sesión: `ParlaMint-ES-MAD_2026-04-06-comision-de-sanidad-737`.
- Secciones: `debate-1` a `debate-9`.
- Turnos: `u1` a `u83`.

Esos identificadores permitirían enlazar después afirmaciones, veredictos,
evidencia, recepción en medios o anotaciones discursivas sin alterar el texto
literal.

## 8. Qué preguntas puede responder ya el corpus

Con este único XML se puede responder de forma reproducible:

1. ¿Qué puntos se trataron y en qué orden?
2. ¿Qué expedientes se tramitaron y cuál era el objeto de cada pregunta?
3. ¿Quién formuló cada pregunta y quién respondió por el Gobierno?
4. ¿Cuántos turnos tuvo cada persona y en qué secciones intervino?
5. ¿Cuántas palabras ocupó cada intervención, persona, rol, grupo o punto?
6. ¿Quién concentró más tiempo oral medido en palabras?
7. ¿Cómo se sucedieron pregunta, respuesta, réplica y dúplica, y cuántas
   hubo por iniciativa? (62 intervención, 13 réplica, 8 dúplica codificadas)
8. ¿Qué texto literal se dijo en un turno concreto?
9. ¿Dónde aparece una palabra, cifra, nombre o expresión?
10. ¿Qué sustituciones y cambios de orden constan en la apertura?
11. ¿Qué pausas, rumores o problemas de micrófono registró el Diario?
12. ¿En qué página aproximada del Diario está cada turno?
13. ¿Qué iniciativas generaron más texto o más rondas de intercambio?
14. ¿Qué compareciente respondió a más iniciativas?

Si se codifican más sesiones con el mismo esquema, también se podrá comparar
entre fechas, comisiones, legislaturas, grupos y comparecientes, y construir
series longitudinales de agenda, presencia oral y vocabulario.

## 9. Qué preguntas no puede responder todavía

El XML actual no basta para responder de forma estructurada:

1. **Veracidad:** no hay afirmaciones atomizadas, evidencia ni veredictos.
2. **Posición política fina:** no hay codificación de marcos, presupuestos,
   ethos, tono, emoción o estrategia discursiva.
3. **Réplica exacta:** el tipo de turno está marcado, pero no a qué turno
   concreto responde cada réplica o dúplica.
4. **Grupo y biografía:** la raíz `teiCorpus` ya trae `listPerson` (141
   registros) y `listOrg` con grupo, pero cargo, mandato y trayectoria no
   son metadatos completos.
5. **Duración por turno:** no hay marcas temporales ni alineación con audio
   o vídeo. Las palabras no equivalen a segundos.
6. **Interrupciones reales:** no se codifican solapamientos, aplausos,
   protestas ni incidentes como eventos.
7. **Asistencia:** hablar en la sesión no equivale a asistir; no hay lista
   estructurada de presentes y ausentes.
8. **Resultado político:** no hay votación, acuerdo, compromiso ni seguimiento
   de la iniciativa.
9. **Recepción:** no hay enlaces a prensa, radio, televisión o redes.
10. **Entidades y temas:** no hay anotación lingüística de entidades, lemas,
    sintaxis o tópicos.
11. **Comparación europea inmediata:** componente y raíz `teiCorpus`
    validan contra ParlaMint, pero un solo componente no es todavía un
    corpus comparable en serie.
12. **Atribución perfecta:** la errata de Rodríguez Roiloa y las respuestas
    incrustadas de Nieves González y Jimeno Alcalde exigen corrección del
    conversor y del registro de personas.

## 10. Valor del ejemplo y siguiente capa necesaria

El ejemplo demuestra que una sesión de la Asamblea puede convertirse en un
objeto de datos consultable: orden del día, turnos, oradores, roles, texto
literal, páginas e identificadores estables. Esa es la base que hoy no dan
los DOCX o Excel por sí solos.

También demuestra el límite principal: **válido contra ParlaMint no significa
semánticamente correcto**. El esquema acepta el XML aunque dos comparecientes
queden dentro de turnos de la presidenta y una persona tenga dos
identificadores. La puerta de validación debe complementarse con controles
de atribución e identidad.

La siguiente capa mínima sería:

1. Corregir el conversor para reconocer encabezados de comparecientes con
   cargo largo y separar las respuestas incrustadas.
2. Codificar cargo, mandato y sustituciones como metadatos.
3. Añadir relaciones explícitas de respuesta entre turnos.
4. Convertir pausas, rumores y demás acotaciones en `incident`.
5. Separar ruegos y preguntas y el pie editorial del último turno.
6. Añadir alineación temporal con la mediateca cuando sea posible.
   *(Hecho en lo verificable: grabación enlazada en `recordingStmt`,
   anclas 16:01/17:28 del Diario y `start=4885` sin asignar en
   `tiempos-diario-737.json`; tiempos por turno solo cuando consten,
   vía `@source` del conversor.)*
7. Enlazar después, por `xml:id`, las capas propias de afirmación, veredicto,
   evidencia y recepción. *(Estructura preparada en
   `anotaciones-diario-737.xml`, verificable con
   `verificar_anotaciones.py`; 150 afirmaciones anotadas: 56 ✓ Confirmada, 68 ◐ Parcial, 1 ✕ No confirmada, 19 ? No verificable, 6 ⚠ Engañosa en contexto; recepción sin eco directo verificable localizado
   inventado.)*

Con eso, el corpus pasaría de ser una transcripción estructurada a una base
reproducible para análisis parlamentario longitudinal y comparable.
