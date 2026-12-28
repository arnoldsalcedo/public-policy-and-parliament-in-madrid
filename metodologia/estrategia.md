# Estrategia

1. Enumerar todas las sesiones de la Comisión de Sanidad desde el 13-06-2023 (constitución XIII Legislatura) en la mediateca; índice completo con fecha, Diario y enlace.
2. Descargar los Diarios de Sesiones; declarar los que falten o den error (p. ej. Diario 672, 02-02-2026, 404; diciembre 2026 sin Diario publicado al revisar).
3. Convertir cada Diario a TEI Parla-CLARIN válido contra ParlaMint-TEI.rng; raíz teiCorpus válida contra ParlaMint-teiCorpus.rng.
4. Identificación de personas: registro completo, grupo, cargo, mandato, sustituciones; ningún @who sin registrar.
5. Réplica/dúplica y relaciones de respuesta; incidentes como eventos.
6. Anotación lingüística .ana (spaCy es_core_news_sm), derivados CoNLL-U/vertical regenerados desde .ana.
7. Traducción automática al inglés (OPUS-MT es-en): necesaria para continuar el resto del proceso de análisis.
8. Solo condiciones por defecto de ParlaMint; sin capas propias nuevas. Skill analisis_intervencion_parlamentaria intacta.
9. Commit y push por tandas con git clásico; logs, scripts y enlaces en esta carpeta para transparencia.
