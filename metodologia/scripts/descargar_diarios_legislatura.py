#!/usr/bin/env python3
"""Descarga incremental de transcripciones de la Mediateca de la Asamblea de Madrid.

Búsqueda: gbody_id= (Comisión de Sanidad), legs_id=355 (XIII Legislatura).
Solo biblioteca estándar. Secuencial, con pausa entre peticiones. Si se relanza,
no redescarga archivos cuyo tamaño y SHA-256 coinciden con el manifiesto.
Ante 403/429 se detiene sin intentar rodear el bloqueo.
"""
import csv, hashlib, html, json, os, re, sys, time, unicodedata
import urllib.request, urllib.error
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urlparse, parse_qs

BASE = "https://mediateca.asambleamadrid.es"
SEARCH = (BASE + "/search?category_id=&channel_id=&date=&date_from=&date_to="
          "&format=html&gbody_id=&legs_id=355&search=&speaker_id=&tag_id=&text=&vt=list")
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "transcripciones"
MANIFEST = ROOT / "manifiesto.csv"
UA = {"User-Agent": "Poly-descarga-transcripciones/1.0 (uso personal, ritmo educado)"}
PAUSE = 1.0
MESES = {m: i + 1 for i, m in enumerate(
    ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
     "agosto", "septiembre", "octubre", "noviembre", "diciembre"])}

opener = urllib.request.build_opener(urllib.request.ProxyHandler())


class Bloqueo(Exception):
    pass


def fetch(url, binary=False):
    # Reintentos ante timeouts/cierres transitorios del sitio (mataron el
    # bucle varias veces el 2026-12-29); 403/429 sigue parando sin rodear.
    for intento in range(4):
        time.sleep(PAUSE if intento == 0 else 5 * intento)
        req = urllib.request.Request(url, headers=UA)
        try:
            with opener.open(req, timeout=90) as r:
                data = r.read()
                ctype = r.headers.get_content_type()
            return (data, ctype) if binary else data.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                raise Bloqueo(f"HTTP {e.code} en {url}; parada sin rodear el bloqueo")
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
            if intento == 3:
                raise
            print(f"  reintento {intento + 1} tras error transitorio en {url}", flush=True)


def clean(s):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s or "")).split())


def slug(s, maxlen=70):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return s[:maxlen].strip("-") or "sesion"


def parse_date(s):
    m = re.search(r"(\d{1,2}) de (\w+) de (\d{4})", s, re.I)
    if not m:
        return ""
    d, mes, y = m.groups()
    return f"{y}-{MESES.get(mes.lower(), 0):02d}-{int(d):02d}"


def parse_search(page_html):
    items = []
    # Cada resultado: enlace gallery_item + título h2 + fecha + órgano
    blocks = re.split(r'class="gallery_item"', page_html)[1:]
    for b in blocks:
        m = re.search(r'href="([^"]*watch\?id=[^"]+)"', b)
        if not m:
            continue
        ficha = html.unescape(m.group(1)).replace(":443", "")
        t = re.search(r'class="h2">\s*<span[^>]*title="([^"]*)"', b)
        title = clean(t.group(1)) if t else "Sesión"
        d = re.search(r"(\d{1,2} de \w+ de \d{4}(?:, [\d:]+)?)", b)
        fecha_txt = d.group(1) if d else ""
        o = re.search(r"Órgano:</span>\s*([^<]+)", b)
        organo = clean(o.group(1)).split(",")[0].strip() if o else ""
        items.append({"titulo": title, "fecha": parse_date(fecha_txt),
                      "fecha_texto": fecha_txt, "organo": organo, "ficha": ficha})
    return items


def attachments(ficha_html):
    """Documentos adjuntos (Diario de Sesiones en PDF) de la pestaña Documentos."""
    docs = {}
    for href, label in re.findall(r'<a[^>]+href="([^"]*/f/attachments/[^"]+)"[^>]*>(.*?)</a>',
                                  ficha_html, re.S | re.I):
        url = html.unescape(href).replace(":443", "")
        label = clean(label)
        # Etiqueta buena: XIII-DS-889; se descartan "PDF", tamaño y fecha oculta
        if label and label != "PDF" and not re.match(r"[\d.,]+ ?KiB", label) \
                and not re.match(r"\d{2}/\d{2}/\d{4}", label):
            docs[url] = label
        else:
            docs.setdefault(url, "")
    return docs


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(path, ext):
    data = path.read_bytes()[:16]
    if path.stat().st_size == 0:
        return False, "archivo vacío"
    if ext == ".pdf" and not data.startswith(b"%PDF"):
        return False, "no es PDF (magic bytes)"
    if ext == ".vtt" and not data.startswith(b"WEBVTT"):
        return False, "no es WebVTT"
    if data.lstrip().lower().startswith((b"<!doctype html", b"<html")) and ext not in (".html", ".htm"):
        return False, "HTML de error disfrazado"
    return True, ""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    prev = {}
    if MANIFEST.exists():
        with open(MANIFEST, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                prev[row["url_ficha"]] = row

    cache = ROOT / "enumeracion.json"
    if cache.exists() and "--refrescar-enumeracion" not in sys.argv:
        datos = json.loads(cache.read_text(encoding="utf-8"))
        results, total_site, pages = datos["results"], datos["total_site"], datos["pages"]
        print(f"Enumeración desde caché: {len(results)} fichas "
              f"(sitio: {total_site} en {pages} páginas)", flush=True)
        return descargar(results, total_site, pages, prev)
    first = fetch(SEARCH)
    m = re.search(r"(\d+) sesiones en (\d+) páginas", first)
    total_site, pages = (int(m.group(1)), int(m.group(2))) if m else (None, 1)
    print(f"Sitio: {total_site} sesiones en {pages} páginas", flush=True)

    results, seen = [], set()
    for p in range(1, pages + 1):
        page_html = first if p == 1 else fetch(SEARCH + f"&page={p}")
        for it in parse_search(page_html):
            if it["ficha"] not in seen:
                seen.add(it["ficha"])
                results.append(it)
        print(f"  página {p}: {len(results)} resultados acumulados", flush=True)
    if total_site is not None and len(results) != total_site:
        print(f"AVISO: recogidos {len(results)} != contador del sitio {total_site}", file=sys.stderr)
    cache.write_text(json.dumps({"results": results, "total_site": total_site,
                                 "pages": pages}, ensure_ascii=False), encoding="utf-8")
    return descargar(results, total_site, pages, prev)


def descargar(results, total_site, pages, prev):
    rows = []
    for i, it in enumerate(results, 1):
        row = {**it, "url_ficha": it["ficha"], "url_transcripcion": "",
               "archivo": "", "bytes": "", "sha256": "", "estado": ""}
        prefijo = f"{it['fecha'] or 'sin-fecha'}_{slug(it['titulo'])}_"
        ya = sorted(f for f in OUT.glob(prefijo + "*")
                    if verify(f, f.suffix.lower())[0])
        if ya:
            row.update(archivo=";".join(f.name for f in ya),
                       bytes=";".join(str(f.stat().st_size) for f in ya),
                       sha256=";".join(sha256(f) for f in ya),
                       estado="descargado")
            rows.append(row)
            print(f"[{i}/{len(results)}] {ya[0].name} ya existe, se conserva (sin red)", flush=True)
            if len(rows) % 25 == 0:
                write_outputs(rows, total_site, pages)
            continue
        try:
            ficha_html = fetch(it["ficha"])
            docs = attachments(ficha_html)
            urls = list(docs)
            if not urls:  # sin Diario de Sesiones: subtítulos WebVTT como transcripción
                v = re.search(r"webvtt_url='([^']+)'", ficha_html)
                if v:
                    urls = [html.unescape(v.group(1)).replace(":443", "").split("?")[0]]
                    docs = {urls[0]: "subtitulos"}
            if not urls:
                row["estado"] = "sin transcripción disponible"
                rows.append(row)
                print(f"[{i}/{len(results)}] {it['fecha']} sin transcripción", flush=True)
                continue
            files, sizes, hashes = [], [], []
            for url in urls:
                label = docs.get(url, "")
                ext = Path(urlparse(url).path).suffix.lower() or ".bin"
                att_id = Path(urlparse(url).path).stem
                name = f"{it['fecha'] or 'sin-fecha'}_{slug(it['titulo'])}_{slug(label) if label else att_id}{ext}"
                dest = OUT / name
                old = prev.get(it["ficha"], {})
                if not dest.exists() and old.get("archivo"):
                    for oldname in old["archivo"].split(";"):
                        oldpath = OUT / oldname
                        if oldpath.exists() and sha256(oldpath) in old.get("sha256", "").split(";"):
                            oldpath.rename(dest)
                            break
                if dest.exists() and verify(dest, ext)[0] and (
                        not old.get("sha256")
                        or sha256(dest) in old["sha256"].split(";")):
                    print(f"[{i}/{len(results)}] {name} ya existe, se conserva", flush=True)
                else:
                    try:
                        data, ctype = fetch(url, binary=True)
                    except urllib.error.HTTPError as e:
                        v = re.search(r"webvtt_url='([^']+)'", ficha_html)
                        if e.code != 404 or ext == ".vtt":
                            raise
                        if not v:
                            row["estado"] = ("sin transcripción disponible "
                                              f"(el PDF adjunto {url} devuelve 404 en el sitio)")
                            row["url_transcripcion"] = url
                            rows.append(row)
                            print(f"[{i}/{len(results)}] {it['fecha']} PDF 404, sin transcripción", flush=True)
                            break
                        url = html.unescape(v.group(1)).replace(":443", "").split("?")[0]
                        ext = ".vtt"
                        name = f"{it['fecha'] or 'sin-fecha'}_{slug(it['titulo'])}_subtitulos.vtt"
                        dest = OUT / name
                        row["nota"] = "PDF adjunto 404; se descargó WebVTT"
                        data, ctype = fetch(url, binary=True)
                    dest.write_bytes(data)
                    ok, why = verify(dest, ext)
                    if not ok:
                        dest.unlink()
                        raise ValueError(f"verificación fallida ({why}) en {url}")
                    print(f"[{i}/{len(results)}] {name} ({len(data)} bytes)", flush=True)
                files.append(name)
                sizes.append(str(dest.stat().st_size))
                hashes.append(sha256(dest))
            if row["estado"].startswith("sin transcripción"):
                continue
            row.update(url_transcripcion=";".join(urls) if not row.get("nota") else url, archivo=";".join(files),
                       bytes=";".join(sizes), sha256=";".join(hashes), estado="descargado" + (f" ({row['nota']})" if row.get("nota") else ""))
        except Bloqueo as e:
            row["estado"] = f"error: {e}"
            rows.append(row)
            write_outputs(rows, total_site, pages)
            print(str(e), file=sys.stderr)
            return 2
        except Exception as e:  # noqa: BLE001 - se registra y se sigue
            row["estado"] = f"error: {type(e).__name__}: {e}"
            print(f"[{i}/{len(results)}] ERROR {e}", flush=True)
        rows.append(row)
        if len(rows) % 25 == 0:  # manifiesto incremental: sobrevivir a una muerte del proceso
            write_outputs(rows, total_site, pages)

    write_outputs(rows, total_site, pages)
    ok = sum(1 for r in rows if r["estado"].startswith("descargado"))
    sin = sum(1 for r in rows if r["estado"].startswith("sin transcripción"))
    err = len(rows) - ok - sin
    total_bytes = sum(int(b) for r in rows for b in r["bytes"].split(";") if b)
    print(f"FIN: {len(rows)} resultados, {ok} descargados, {sin} sin transcripción, "
          f"{err} errores, {total_bytes} bytes")
    return 0


def write_outputs(rows, total_site, pages):
    fields = ["titulo", "fecha", "fecha_texto", "organo", "url_ficha",
              "url_transcripcion", "archivo", "bytes", "sha256", "estado"]
    with open(MANIFEST, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    ok = sum(1 for r in rows if r["estado"].startswith("descargado"))
    sin = sum(1 for r in rows if r["estado"].startswith("sin transcripción"))
    err = len(rows) - ok - sin
    total_bytes = sum(int(b) for r in rows for b in r["bytes"].split(";") if b)
    (ROOT / "README.md").write_text(f"""# Transcripciones — Mediateca de la Asamblea de Madrid

Búsqueda descargada: sesiones de la **Comisión de Sanidad** (`gbody_id=`)
en la **XIII Legislatura** (`legs_id=355`), según el propio sitio.

URL de partida:
{SEARCH}

- Fecha de descarga/actualización: {date.today().isoformat()}
- Contador del sitio: {total_site} sesiones en {pages} páginas
- Resultados recogidos: {len(rows)}
- Transcripciones descargadas y verificadas: {ok}
- Sin transcripción disponible: {sin}
- Errores: {err}
- Tamaño total: {total_bytes} bytes ({total_bytes / 1048576:.1f} MiB)

Cada sesión enlaza en su pestaña «Documentos» el Diario de Sesiones en PDF
(p. ej. `XIII-DS-889`), que es la transcripción oficial; se conserva el
formato original sin convertir. Si una sesión no tuviera PDF, se descargan
los subtítulos WebVTT si existen; si tampoco, queda registrada en el
manifiesto como «sin transcripción disponible». No se descargan vídeos ni audios.

## Archivos

- `transcripciones/` — PDF descargados, nombrados `AAAA-MM-DD_titulo_DS-nnn.pdf`.
- `manifiesto.csv` — una fila por resultado con título, fecha, órgano, URL de
  la ficha, URL del archivo, nombre local, bytes, SHA-256 y estado.
- `descargar_transcripciones.py` — script de descarga (solo stdlib).

## Repetir / actualizar

```bash
python3 descargar_transcripciones.py
```

Es incremental: no redescarga lo que ya existe con el mismo SHA-256 que el
manifiesto. Descarga secuencial con pausa de {PAUSE} s entre peticiones y
User-Agent identificable; ante 403/429 se detiene. Nota: `robots.txt` del
sitio desaconseja indexar URL con parámetros (`Disallow: /*?`); esta descarga
es a petición expresa del usuario sobre una búsqueda concreta, para uso local.
""", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
