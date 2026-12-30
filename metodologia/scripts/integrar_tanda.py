#!/usr/bin/env python3
"""Integra una tanda de sesiones procesadas en el repo (estructura
ejemplo-tei/<organo>/<año>/, vigente desde 2026-12-30 por decisión de
Rojo: GitHub trunca la lista web a 1.000 ficheros por carpeta).

Copia SOLO los ficheros ligeros de cada sesión completa desde el
directorio de salida local del bucle (plano, fuera del repo) a
ejemplo-tei/<slug_organo>/<año>/:
  .xml  -meta.tsv  .registry   (y -en.xml si existe: traducción ya hecha)
Los derivados pesados (.ana.xml/.conllu/.vert) quedan en local para
release por órgano, salvo los de Sanidad ya versionados históricamente.

Una sesión se integra si su .xml existe y no está vacío y aún no está
en el repo. Tras copiar, reconstruye la raíz con
construir_raiz_general.py --incluir-organos (href XInclude relativos
ejemplo-tei/<organo>/<año>/…, validación RNG) y regenera la base de
datos particionada con particionar_base_datos.py. El -meta.tsv de las
sesiones nuevas se regenera DESDE la raíz con
convertir_tei_derivados.py en el paso manual de la tanda (ver
metodologia/expansion-legislatura-estado.md); este script no lo toca.

Uso:
  integrar_tanda.py --salida ~/workspace/tei-legislatura/salida [--dry-run]
No hace commit: el commit/push por git clásico lo hace quien integra,
tras verificar conteos (sesiones/turnos/personas, 0 @who sin registro).
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TEI = REPO / "ejemplo-tei"
LIGEROS = [".xml", "-meta.tsv", ".registry", "-en.xml"]
PAT = re.compile(r"^diario-(\d+)-(\d{4})-\d{2}-\d{2}-(.+)\.xml$")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", required=True,
                    help="directorio plano de salida del bucle (fuera del repo)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    salida = Path(a.salida).expanduser()
    nuevas = []
    for xml in sorted(salida.glob("diario-*.xml")):
        if xml.name.endswith(("-en.xml", ".ana.xml")) or xml.stat().st_size == 0:
            continue
        m = PAT.match(xml.name)
        if not m:
            continue
        destino = TEI / m.group(3) / m.group(2)
        if (destino / xml.name).exists():
            continue
        base = xml.name[:-4]
        copiados = []
        for sufijo in LIGEROS:
            origen = salida / f"{base}{sufijo}"
            if origen.is_file() and origen.stat().st_size > 0:
                copiados.append(sufijo)
                if not a.dry_run:
                    destino.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(origen, destino / origen.name)
        nuevas.append((xml.name, str(destino.relative_to(REPO)), copiados))
    for nombre, destino, copiados in nuevas:
        print(f"{nombre} -> {destino}/ {copiados}")
    print(f"sesiones nuevas: {len(nuevas)}")
    if a.dry_run or not nuevas:
        return 0
    raiz = [sys.executable, str(REPO / "metodologia/scripts/construir_raiz_general.py"),
            "--sesiones", str(TEI), "--raiz-base", str(TEI / "ParlaMint-ES-MAD.xml"),
            "--salida", str(TEI / "ParlaMint-ES-MAD.xml"), "--incluir-organos"]
    print("+", " ".join(raiz))
    subprocess.run(raiz, check=True)
    particion = [sys.executable,
                 str(REPO / "metodologia/scripts/particionar_base_datos.py")]
    print("+", " ".join(particion))
    subprocess.run(particion, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
