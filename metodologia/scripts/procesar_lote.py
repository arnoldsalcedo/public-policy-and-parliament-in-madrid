#!/usr/bin/env python3
"""Runner por lotes generalizado: CSV de sesiones -> corpus TEI ParlaMint.

Procesa en paralelo (N workers) el pipeline completo por sesión, sin
modificar los scripts del repo ejemplo-tei/:

  1. pdftotext -layout
  2. convertir_diario_tei.py --numero --fecha --organo [--fuente-url
     --mediateca-url]
  3. validar_tei.py            (ParlaMint-TEI.rng)
  4. anotar_linguistico_ana.py (spaCy, venv tei-ejemplo)
  5. validar_tei.py .ana       (ParlaMint-TEI.ana.rng)
  6. convertir_tei_derivados.py --registro  (.conllu/.vert/-meta.tsv/.registry)
  7. traducir_diario_tei_en.py --beam 1     (OPUS-MT/CTranslate2, venv-mt)
  8. validar_tei.py -en        (ParlaMint-TEI.rng)

CSV de entrada (cabecera obligatoria):
  numero,fecha,organo,slug_organo,pdf,url_ficha,url_pdf
  - numero: número de Diario (p. ej. 857); fecha: YYYY-MM-DD
  - organo: nombre para la cabecera TEI (p. ej. "Comisión de Sanidad",
    "Pleno"); slug_organo: sufijo del nombre base (p. ej. comision-sanidad,
    pleno)
  - pdf: ruta local del PDF (absoluta o relativa al CSV)
  - url_ficha: URL de la ficha/visionado en la mediateca (puede ir vacía;
    va a --fuente-url y --mediateca-url); url_pdf: URL del PDF (puede ir
    vacía; si no hay url_ficha va a --fuente-url)
Nombre base de salida: diario-<numero>-<fecha>-<slug_organo>
7 archivos por sesión: .xml .ana.xml -en.xml .conllu .vert -meta.tsv
.registry (más .txt, .pipeline.log y .pipeline.json de control).

Reanudable: una sesión con los 7 archivos presentes, no vacíos y con los
3 XML válidos contra su RNG se salta. Si falta algo, se reanuda por
etapas: XML válido no se reconvierte, .ana válido no se reanota,
derivados completos no se regeneran y -en válido no se retraduce
(--force rehace todo). Las salidas se escriben a temporal y se renombran
al terminar la etapa, para que un corte no deje archivos truncados que
parezcan completos (los derivados, que son 4 archivos, igual).

Un fallo en una sesión no detiene el lote: queda registrado y se sigue.
Estado: <salida>/estado.jsonl (una línea por sesión terminada en cada
ejecución, append) y <salida>/estado.csv (resumen de la última
ejecución, reescrito al final y cada 25 sesiones). Cada sesión deja
además <base>.pipeline.log (salida de cada etapa) y <base>.pipeline.json
(tiempos por etapa, tamaños, estado).

Salida siempre fuera del repo (se rechaza un destino dentro de él).

Intérpretes (defectos de esta máquina):
  --python      python3 del sistema (lxml): conversor/validación/derivados
  --python-ana  ~/workspace/tei-ejemplo/venv/bin/python (spaCy)
  --python-mt   ~/workspace/tei-legislatura/venv-mt/bin/python
                (ctranslate2 + sentencepiece + lxml)
Modelo MT: ~/.cache/opus-mt-es-en-ct2-int8 (--model-dir / $OPUS_MT_MODEL_DIR)

Ojo con los hilos: traducir_diario_tei_en.py fija intra_threads=2 en
CTranslate2, así que con 4 workers la etapa MT pide hasta 8 hilos en una
máquina de 4 núcleos (sobresuscripción; el benchmark lo cuantifica).
spaCy va a 1 hilo por worker (OMP_NUM_THREADS=1 y afines).

Uso:
  procesar_lote.py sesiones.csv --salida ~/workspace/tei-legislatura/corpus \
      --workers 4 [--limite N] [--force] [--dry-run]
"""
import argparse
import csv
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
SCRIPTS_DEFAULT = HOME / "workspace/repos/public-policy-and-parliament-in-madrid/ejemplo-tei"
REPO = HOME / "workspace/repos/public-policy-and-parliament-in-madrid"
SUFIJOS = [".xml", ".ana.xml", "-en.xml", ".conllu", ".vert",
           "-meta.tsv", ".registry"]
DERIVADOS = [".conllu", ".vert", "-meta.tsv", ".registry"]


def ahora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def run(argv, env_extra=None):
    env = dict(os.environ)
    env.update({"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
                "MKL_NUM_THREADS": "1", "TOKENIZERS_PARALLELISM": "false"})
    if env_extra:
        env.update(env_extra)
    t0 = time.monotonic()
    r = subprocess.run(argv, capture_output=True, text=True, env=env)
    return r, round(time.monotonic() - t0, 2)


def valido(cfg, xml, rng=None):
    """True si xml existe, no está vacío y valida contra su RNG."""
    if not xml.is_file() or xml.stat().st_size == 0:
        return False
    argv = [cfg["python"], str(Path(cfg["scripts"]) / "validar_tei.py"), str(xml)]
    if rng:
        argv.append(str(Path(cfg["scripts"]) / rng))
    r, _ = run(argv)
    return r.returncode == 0


def completa(cfg, out):
    sufijos = [x for x in SUFIJOS if not (cfg.get("sin_traduccion") and x == "-en.xml")]
    if any(not Path(f"{out}{s}").is_file() or Path(f"{out}{s}").stat().st_size == 0
           for s in sufijos):
        return False
    return (valido(cfg, Path(f"{out}.xml"))
            and valido(cfg, Path(f"{out}.ana.xml"), "ParlaMint-TEI.ana.rng")
            and (cfg.get("sin_traduccion") or valido(cfg, Path(f"{out}-en.xml"))))


def procesar(fila, cfg):
    """Pipeline completo de una sesión. Nunca lanza: devuelve el estado."""
    base = f"diario-{fila['numero']}-{fila['fecha']}-{fila['slug_organo']}"
    salida = Path(cfg["salida"])
    out = salida / base
    xml, ana, en = (Path(f"{out}.xml"), Path(f"{out}.ana.xml"),
                    Path(f"{out}-en.xml"))
    txt = Path(f"{out}.txt")
    scripts = Path(cfg["scripts"])
    estado = {"base": base, "numero": fila["numero"], "fecha": fila["fecha"],
              "organo": fila["organo"], "slug_organo": fila["slug_organo"],
              "pdf": fila["pdf"], "estado": "error", "etapa_fallo": "",
              "error": "", "tiempos_s": {}, "inicio": ahora(), "fin": "",
              "archivos": {}}
    log = [f"# {base} inicio {estado['inicio']}"]
    etapa = "preparacion"
    try:
        if not cfg["force"] and completa(cfg, out):
            estado["estado"] = "saltada_completa"
            return estado
        pdf = Path(fila["pdf"]).expanduser()
        if not pdf.is_absolute():
            pdf = (Path(cfg["csv_dir"]) / pdf).resolve()
        if not pdf.is_file():
            raise FileNotFoundError(f"PDF no encontrado: {pdf}")

        def paso(nombre, argv, destino_tmp=None, destino=None):
            nonlocal etapa
            etapa = nombre
            log.append(f"$ {shlex.join(argv)}")
            r, dt = run(argv)
            estado["tiempos_s"][nombre] = dt
            log.append((r.stdout + r.stderr).rstrip())
            if r.returncode != 0:
                raise RuntimeError(
                    f"{nombre} salió con código {r.returncode}: "
                    f"{(r.stderr or r.stdout).strip()[-500:]}")
            if destino_tmp is not None:
                os.replace(destino_tmp, destino)
            return r

        # 1-3. PDF -> TEI -> validar (se salta si el XML ya es válido)
        if cfg["force"] or not valido(cfg, xml):
            tmp_txt = Path(f"{out}.txt.tmp")
            paso("pdftotext", ["pdftotext", "-layout", str(pdf), str(tmp_txt)],
                 tmp_txt, txt)
            tmp_xml = Path(f"{out}.xml.tmp")
            conv = [cfg["python"], str(scripts / "convertir_diario_tei.py"),
                    str(txt), str(tmp_xml), "--numero", str(fila["numero"]),
                    "--fecha", fila["fecha"], "--organo", fila["organo"],
                    "--legislatura", cfg["legislatura"]]
            fuente = fila.get("url_ficha") or fila.get("url_pdf")
            if fuente:
                conv += ["--fuente-url", fuente]
            if fila.get("url_ficha"):
                conv += ["--mediateca-url", fila["url_ficha"]]
            paso("convertir_tei", conv, tmp_xml, xml)
        else:
            estado["tiempos_s"]["convertir_tei"] = 0.0
            log.append("# XML ya válido: se salta pdftotext+conversor")
        paso("validar_xml", [cfg["python"], str(scripts / "validar_tei.py"),
                             str(xml)])

        # 4-5. Anotación lingüística .ana -> validar
        if cfg["force"] or not valido(cfg, ana, "ParlaMint-TEI.ana.rng"):
            tmp_ana = Path(f"{out}.ana.xml.tmp")
            paso("anotar_ana", [cfg["python_ana"],
                                str(scripts / "anotar_linguistico_ana.py"),
                                str(xml), str(tmp_ana)], tmp_ana, ana)
        else:
            estado["tiempos_s"]["anotar_ana"] = 0.0
            log.append("# .ana ya válido: se salta la anotación")
        paso("validar_ana", [cfg["python"], str(scripts / "validar_tei.py"),
                             str(ana), str(scripts / "ParlaMint-TEI.ana.rng")])

        # 6. Derivados desde el .ana (a prefijo temporal y renombrado)
        if cfg["force"] or any(
                not Path(f"{out}{s}").is_file()
                or Path(f"{out}{s}").stat().st_size == 0 for s in DERIVADOS):
            tmp_out = f"{out}-tmp-derivados"  # sin punto: with_suffix() se lo comería
            paso("derivados", [cfg["python"],
                               str(scripts / "convertir_tei_derivados.py"),
                               str(ana), "--raiz", cfg["raiz"], "--registro",
                               "--salida", tmp_out])
            for s in DERIVADOS:
                os.replace(f"{tmp_out}{s}", f"{out}{s}")
        else:
            estado["tiempos_s"]["derivados"] = 0.0
            log.append("# derivados completos: se saltan")

        # 7-8. Traducción EN (beam 1) -> validar.
        # Decisión 2026-12-29: traducción al final, tras descarga y
        # etiquetado completos; con --sin-traduccion se omite aquí y las
        # sesiones ya traducidas quedan como están.
        if cfg.get("sin_traduccion"):
            estado["tiempos_s"]["traducir_en"] = 0.0
            log.append("# traducción omitida (--sin-traduccion): al final")
        elif cfg["force"] or not valido(cfg, en):
            tmp_en = Path(f"{out}-en.xml.tmp")
            paso("traducir_en", [cfg["python_mt"],
                                 str(scripts / "traducir_diario_tei_en.py"),
                                 str(xml), str(tmp_en),
                                 "--model-dir", cfg["model_dir"],
                                 "--beam", str(cfg["beam"])], tmp_en, en)
        else:
            estado["tiempos_s"]["traducir_en"] = 0.0
            log.append("# -en ya válido: se salta la traducción")
        if not cfg.get("sin_traduccion"):
            paso("validar_en", [cfg["python"], str(scripts / "validar_tei.py"),
                                str(en)])
        estado["estado"] = "ok"
    except Exception as e:  # un fallo no detiene el lote
        estado["etapa_fallo"] = etapa
        estado["error"] = f"{type(e).__name__}: {e}"[:1000]
        log.append(f"# FALLO en {etapa}: {estado['error']}")
    finally:
        estado["fin"] = ahora()
        estado["segundos_total"] = round(sum(estado["tiempos_s"].values()), 2)
        for s in SUFIJOS:
            p = Path(f"{out}{s}")
            if p.is_file():
                estado["archivos"][p.name] = p.stat().st_size
        try:
            Path(f"{out}.pipeline.log").write_text(
                "\n".join(log) + "\n", encoding="utf-8")
            Path(f"{out}.pipeline.json").write_text(
                json.dumps(estado, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8")
        except OSError:
            pass
    return estado


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv", help="CSV: numero,fecha,organo,slug_organo,pdf,url_ficha,url_pdf")
    ap.add_argument("--salida", required=True,
                    help="directorio de salida (fuera del repo)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--beam", type=int, default=1)
    ap.add_argument("--sin-traduccion", action="store_true",
                    help="omite la traducción EN (se hará al final, tras "
                         "descarga y etiquetado completos); completa = 6 archivos")
    ap.add_argument("--legislatura", default="XIII")
    ap.add_argument("--limite", type=int, default=None,
                    help="procesa como mucho N sesiones (pruebas)")
    ap.add_argument("--force", action="store_true",
                    help="rehace todas las etapas aunque existan salidas válidas")
    ap.add_argument("--dry-run", action="store_true",
                    help="lista sesiones y estado previo sin ejecutar nada")
    ap.add_argument("--scripts-dir", default=str(SCRIPTS_DEFAULT))
    ap.add_argument("--raiz", default=None,
                    help="teiCorpus raíz (defecto: <scripts-dir>/ParlaMint-ES-MAD.xml)")
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--python-ana",
                    default=str(HOME / "workspace/tei-ejemplo/venv/bin/python"))
    ap.add_argument("--python-mt",
                    default=str(HOME / "workspace/tei-legislatura/venv-mt/bin/python"))
    ap.add_argument("--model-dir", default=os.environ.get(
        "OPUS_MT_MODEL_DIR", str(HOME / ".cache/opus-mt-es-en-ct2-int8")))
    a = ap.parse_args()

    salida = Path(a.salida).expanduser().resolve()
    if salida == REPO or REPO in salida.parents:
        sys.exit(f"ERROR: salida dentro del repo ({salida}); no se toca el repo")
    scripts = Path(a.scripts_dir).expanduser()
    raiz = Path(a.raiz).expanduser() if a.raiz else scripts / "ParlaMint-ES-MAD.xml"
    necesarios = ["convertir_diario_tei.py", "anotar_linguistico_ana.py",
                  "convertir_tei_derivados.py", "validar_tei.py",
                  "ParlaMint-TEI.rng", "ParlaMint-TEI.ana.rng"]
    if not a.sin_traduccion:
        necesarios.append("traducir_diario_tei_en.py")
    for p in [scripts / n for n in necesarios] + [raiz]:
        if not p.is_file():
            sys.exit(f"ERROR: no existe {p}")
    interpretes = [("--python", a.python), ("--python-ana", a.python_ana)]
    if not a.sin_traduccion:
        interpretes.append(("--python-mt", a.python_mt))
    for nombre, py in interpretes:
        if not Path(py).exists() and shutil.which(py) is None:
            sys.exit(f"ERROR: {nombre}={py} no existe")
    if not a.sin_traduccion and not Path(a.model_dir).is_dir():
        sys.exit(f"ERROR: modelo MT no encontrado en {a.model_dir}")
    if shutil.which("pdftotext") is None:
        sys.exit("ERROR: pdftotext no está en PATH (poppler-utils)")

    csv_path = Path(a.csv).expanduser().resolve()
    with csv_path.open(newline="", encoding="utf-8-sig") as f:
        filas = [{k: (v or "").strip() for k, v in fila.items()}
                 for fila in csv.DictReader(f)]
    obligatorias = {"numero", "fecha", "organo", "slug_organo", "pdf"}
    if not filas or not obligatorias <= set(filas[0]):
        sys.exit(f"ERROR: el CSV debe tener columnas "
                 f"numero,fecha,organo,slug_organo,pdf,url_ficha,url_pdf")
    for fila in filas:
        fila.setdefault("url_ficha", "")
        fila.setdefault("url_pdf", "")
    if a.limite:
        filas = filas[:a.limite]

    cfg = {"salida": str(salida), "scripts": str(scripts), "raiz": str(raiz),
           "python": a.python, "python_ana": a.python_ana,
           "python_mt": a.python_mt, "model_dir": a.model_dir,
           "beam": a.beam, "sin_traduccion": a.sin_traduccion, "legislatura": a.legislatura, "force": a.force,
           "csv_dir": str(csv_path.parent)}

    if a.dry_run:
        for fila in filas:
            base = (f"diario-{fila['numero']}-{fila['fecha']}-"
                    f"{fila['slug_organo']}")
            presentes = sum(Path(f"{salida / base}{s}").is_file()
                            for s in SUFIJOS)
            print(f"{base}: {presentes}/7 archivos, pdf={fila['pdf']}")
        print(f"dry-run: {len(filas)} sesiones, workers={a.workers}, "
              f"salida={salida}")
        return 0

    salida.mkdir(parents=True, exist_ok=True)
    jsonl = salida / "estado.jsonl"
    resultados = []
    t0 = time.monotonic()
    print(f"{len(filas)} sesiones, workers={a.workers}, salida={salida}",
          flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as ex, \
            jsonl.open("a", encoding="utf-8") as fj:
        futuros = {ex.submit(procesar, fila, cfg): fila for fila in filas}
        for i, fut in enumerate(as_completed(futuros), 1):
            try:
                est = fut.result()
            except Exception as e:  # el worker murió; el lote sigue
                fila = futuros[fut]
                est = {"base": f"diario-{fila['numero']}-{fila['fecha']}-"
                               f"{fila['slug_organo']}",
                       "numero": fila["numero"], "fecha": fila["fecha"],
                       "organo": fila["organo"],
                       "slug_organo": fila["slug_organo"], "pdf": fila["pdf"],
                       "estado": "error", "etapa_fallo": "worker",
                       "error": f"{type(e).__name__}: {e}"[:1000],
                       "tiempos_s": {}, "segundos_total": 0, "archivos": {}}
            resultados.append(est)
            fj.write(json.dumps(est, ensure_ascii=False) + "\n")
            fj.flush()
            print(f"[{i}/{len(filas)}] {est['base']}: {est['estado']}"
                  f" ({est.get('segundos_total', 0)}s)"
                  + (f" FALLO {est['etapa_fallo']}: {est['error'][:160]}"
                     if est["estado"] == "error" else ""), flush=True)
            if i % 25 == 0:
                escribir_csv(salida, resultados)
    escribir_csv(salida, resultados)
    conteo = {}
    for est in resultados:
        conteo[est["estado"]] = conteo.get(est["estado"], 0) + 1
    print(f"FIN en {round(time.monotonic() - t0, 1)}s: {conteo} "
          f"(estado: {salida / 'estado.csv'}, {jsonl})")
    return 0 if conteo.get("error", 0) == 0 else 1


def escribir_csv(salida, resultados):
    campos = ["base", "numero", "fecha", "organo", "slug_organo", "estado",
              "etapa_fallo", "error", "segundos_total", "inicio", "fin", "pdf"]
    tmp = salida / "estado.csv.tmp"
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        for est in sorted(resultados, key=lambda e: e["base"]):
            w.writerow(est)
    os.replace(tmp, salida / "estado.csv")


if __name__ == "__main__":
    sys.exit(main())
