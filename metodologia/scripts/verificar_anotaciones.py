#!/usr/bin/env python3
"""Verifica la capa de anotación enlazada del Diario 737 contra el
componente ParlaMint: cada annotation apunta a un turno (u) existente,
su veredicto pertenece a la escala cerrada de la taxonomía, la evidencia
lleva URI y la recepción medio y fecha. Sin anotaciones, verifica la
estructura y lo declara. Salida 0/1, como puerta.

Uso: python3 verificar_anotaciones.py [anotaciones.xml] [componente.xml]
"""
import sys
import xml.etree.ElementTree as ET

TEI = "{http://www.tei-c.org/ns/1.0}"
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"
ESCALA = {"#veredicto.confirmada", "#veredicto.parcial",
          "#veredicto.no-confirmada", "#veredicto.no-verificable",
          "#veredicto.enganosa-en-contexto"}


def main():
    anot = sys.argv[1] if len(sys.argv) > 1 else "anotaciones-diario-737.xml"
    comp = (sys.argv[2] if len(sys.argv) > 2
            else "diario-737-2026-04-06-comision-sanidad.xml")
    turnos = {u.get(XML_ID) for u in ET.parse(comp).iter(TEI + "u")}
    raiz = ET.parse(anot).getroot()
    categorias = {"#" + c.get(XML_ID)
                  for c in raiz.iter(TEI + "category")}
    errores = []
    if not ESCALA <= categorias:
        errores.append(f"taxonomía sin la escala completa: "
                       f"{sorted(ESCALA - categorias)}")
    anotaciones = list(raiz.iter(TEI + "annotation"))
    for a in anotaciones:
        aid = a.get(XML_ID) or "?"
        destino = (a.get("target") or "").split("#")[-1]
        if destino not in turnos:
            errores.append(f"{aid}: target sin turno existente ({destino})")
        for nota in a.iter(TEI + "note"):
            if nota.get("type") == "veredicto" and nota.get("ana") not in ESCALA:
                errores.append(f"{aid}: veredicto fuera de escala "
                               f"({nota.get('ana')})")
        for bibl in a.iter(TEI + "bibl"):
            tipo = bibl.get("type")
            if tipo == "evidencia" and bibl.find(TEI + "idno") is None:
                errores.append(f"{aid}: evidencia sin URI")
            if tipo == "recepcion" and (bibl.find(TEI + "publisher") is None
                                        or bibl.find(TEI + "date") is None):
                errores.append(f"{aid}: recepción sin medio o fecha")
    print(f"turnos en el componente: {len(turnos)}; "
          f"anotaciones: {len(anotaciones)}")
    if errores:
        for e in errores:
            print("ERROR:", e)
        return 1
    print("anotaciones enlazadas: OK"
          + (" (estructura preparada, sin anotaciones todavía)"
             if not anotaciones else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
