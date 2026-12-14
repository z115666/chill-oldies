"""Añade una pista de Internet Archive a chill-oldies comprobando que la licencia es de dominio público.

Uso (en el PC, con FFmpeg instalado):
    python tools/add_track.py <identificador_de_archive.org> [--file nombre.mp3] [--composer "..." --died 1917]

Solo acepta ítems cuya ficha declare Public Domain Mark o CC0, o grabaciones anteriores a 1963 cuyo autor murió hace
más de 80 años (hay que indicarlo con --composer y --died). Si algo no cuadra, no añade nada.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess  # nosec B404 - argv fijo
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PD = ("publicdomain/mark", "publicdomain/zero")
MAX_BYTES = 15 * 1024 * 1024


def meta(ident: str) -> dict:
    if not re.fullmatch(r"[A-Za-z0-9._-]{3,100}", ident):
        sys.exit("identificador no válido")
    with urllib.request.urlopen(f"https://archive.org/metadata/{ident}", timeout=30) as r:  # noqa: S310  # nosec B310
        return json.load(r)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("ident")
    ap.add_argument("--file")
    ap.add_argument("--composer", default="")
    ap.add_argument("--died", type=int)
    a = ap.parse_args()
    m = meta(a.ident)
    md = m.get("metadata", {})
    lic = str(md.get("licenseurl", ""))
    year = int(re.match(r"\d{4}", str(md.get("date", "9999"))).group()) if re.match(r"\d{4}", str(md.get("date", ""))) else 9999
    composer_free = a.died is not None and dt.date.today().year - a.died > 80
    by_mark = any(p in lic for p in PD) and composer_free
    by_age = year < 1963 and composer_free
    if not (by_mark or by_age):
        sys.exit(f"NO entra: licencia «{lic or 'sin licencia'}», año {year}, autor fallecido {a.died}")
    mp3s = [f["name"] for f in m.get("files", []) if f["name"].lower().endswith(".mp3")]
    name = a.file or (mp3s[0] if mp3s else None)
    if not name:
        sys.exit("el ítem no tiene MP3")
    tid = re.sub(r"[^a-z0-9]+", "-", f"{a.ident}-{Path(name).stem}".lower()).strip("-")[:80]
    if (ROOT / "tracks" / f"{tid}.mp3").exists():
        print(f"ya estaba: {tid}")
        return
    raw = ROOT / "tracks" / f"{tid}.src"
    urllib.request.urlretrieve(f"https://archive.org/download/{a.ident}/{urllib.request.quote(name)}", raw)  # noqa: S310  # nosec B310
    out = ROOT / "tracks" / f"{tid}.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-ac", "2", "-b:a", "128k", "-map_metadata", "-1", str(out)], check=True)  # noqa: S603,S607  # nosec
    raw.unlink()
    size = out.stat().st_size
    if size > MAX_BYTES:
        out.unlink()
        sys.exit("demasiado grande para jsDelivr (>15 MB)")
    secs = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)], capture_output=True, text=True, check=True).stdout)  # noqa: S603,S607  # nosec
    cat = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    cat["tracks"] = [t for t in cat["tracks"] if t["id"] != tid] + [{
        "id": tid, "title": str(md.get("title", tid))[:120], "composer": a.composer or str(md.get("creator", ""))[:120],
        "composer_died": a.died, "performer": str(md.get("creator", ""))[:120], "recorded": year,
        "source_url": f"https://archive.org/details/{a.ident}", "license": "Public Domain Mark / CC0" if by_mark else "Dominio público por antigüedad (UE/ES)",
        "license_url": lic, "checked": dt.date.today().isoformat(), "file": f"tracks/{tid}.mp3", "bytes": size, "secs": round(secs),
    }]
    (ROOT / "catalog.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"añadida: {tid} ({size // 1024} KB, {round(secs)} s)")


if __name__ == "__main__":
    main()
