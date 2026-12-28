#!/usr/bin/env python3
"""Valida un XML TEI de sesión contra el esquema RelaxNG ParlaMint-TEI
(personalización Parla-CLARIN). Uso: validar_tei.py <archivo.xml> [esquema.rng]
Esquemas oficiales: github.com/clarin-eric/ParlaMint/tree/main/Schema
(ParlaMint-TEI.rng incluye ParlaMint.rng; parla-clarin.rng es el esquema
general Parla-CLARIN). Salida: VÁLIDO/NO VÁLIDO + errores con línea."""
import sys
from pathlib import Path
from lxml import etree

xml_path = Path(sys.argv[1])
rng_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).with_name("ParlaMint-TEI.rng")

doc = etree.parse(str(xml_path))
print(f"XML bien formado: {xml_path.name} (raíz <{etree.QName(doc.getroot()).localname}>)")
schema = etree.RelaxNG(etree.parse(str(rng_path)))
ok = schema.validate(doc)
print(f"Esquema: {rng_path.name} -> {'VÁLIDO' if ok else 'NO VÁLIDO'}")
for e in schema.error_log:
    print(f"  línea {e.line}: {e.message}")
sys.exit(0 if ok else 1)
