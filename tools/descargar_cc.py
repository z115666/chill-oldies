"""Descarga solo las pistas CC BY de tools/candidatos_cc.tsv a entrada/ y comprueba la licencia en su página.

- Silverman Sound y Free Music Archive: lee la página de la pista, exige que enlace a una licencia CC BY (sin NC, ND
  ni SA) y baja el MP3 que la propia página ofrece.
- incompetech (Kevin MacLeod): todo su catálogo es CC BY 4.0; baja el MP3 por su nombre.
- Lo que no cuadre se salta y se dice por qué. Después ejecuta add_local.py para convertir y fichar.
Uso:  python tools\\descargar_cc.py
"""

import json
import re
import subprocess  # nosec B404
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "entrada"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) NightcoreStudio-chill-oldies/1.0"}
BAD = re.compile(r"licenses/by-(nc|nd|sa)", re.I)
GOOD = re.compile(r"creativecommons\.org/licenses/by/[34]\.0|CC BY 4\.0", re.I)


def get(url: str) -> bytes:
    if not url.startswith("https://"):
        raise ValueError("solo https")
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310  # nosec B310
        return r.read()


def mp3_from_page(html: str, base: str) -> str | None:
    html = html.replace("\\/", "/")
    for pat in (r'https://[^"\'\s<>]+?\.mp3', r'"fileUrl"\s*:\s*"([^"]+)"', r'data-url="([^"]+)"'):
        for m in re.finditer(pat, html):
            u = m.group(1) if m.groups() else m.group(0)
            if u.startswith("https://") and ("mp3" in u or "files.freemusicarchive.org" in u):
                return u
    return None


def resolve(tid: str, title: str, page: str) -> tuple[str | None, str]:
    if "incompetech.com" in page:
        return "https://incompetech.com/music/royalty-free/mp3-royaltyfree/" + urllib.parse.quote(title) + ".mp3", "incompetech: todo el catálogo es CC BY 4.0"
    html = get(page).decode("utf-8", "replace")
    if BAD.search(html):
        return None, "la página enlaza una licencia NC/ND/SA"
    if not GOOD.search(html):
        return None, "no veo CC BY en la página"
    return mp3_from_page(html, page), "CC BY comprobada en la página"


def main() -> None:
    IN.mkdir(exist_ok=True)
    ok = skip = 0
    for line in (ROOT / "tools" / "candidatos_cc.tsv").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        tid, title, _author, _lic, page = line.split("\t")
        dst = IN / f"{tid}.mp3"
        if dst.exists() or (ROOT / "tracks" / f"{tid}.mp3").exists():
            print(f"ya estaba: {tid}")
            continue
        try:
            url, why = resolve(tid, title, page)
            if not url:
                print(f"SALTADA {tid}: {why or 'no encuentro el MP3'}")
                skip += 1
                continue
            data = get(url)
            if len(data) < 50_000 or not (data[:3] == b"ID3" or data[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2")):
                print(f"SALTADA {tid}: lo descargado no parece un MP3")
                skip += 1
                continue
            dst.write_bytes(data)
            print(f"descargada: {tid} ({len(data) // 1024} KB) · {why}")
            ok += 1
            time.sleep(1.5)   # sin saturar a nadie
        except Exception as e:  # noqa: BLE001
            print(f"SALTADA {tid}: {e}")
            skip += 1
    print(f"\nDescargadas: {ok} · saltadas: {skip}. Ahora se convierten y se fichan:")
    sys.exit(subprocess.call([sys.executable, str(ROOT / "tools" / "add_local.py")]))  # noqa: S603  # nosec


if __name__ == "__main__":
    main()
