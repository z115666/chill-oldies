"""Añade las pistas con licencia del autor (CC0 / CC BY) de tools/candidatos_cc.tsv que hayas descargado en entrada/.

Solo acepta CC0 y CC BY (con o sin SA no: SA obligaría a licenciar igual nuestra mezcla; NC y ND nunca).
Guarda autor y licencia para que la app muestre el crédito («Música: autor · CC BY 4.0»).
"""

import datetime as dt
import json
import re
import subprocess  # nosec B404
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OK = re.compile(r"^(CC0( 1\.0)?|CC BY( [34]\.0)?)$")
cat = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
added = 0
for line in (ROOT / "tools" / "candidatos_cc.tsv").read_text(encoding="utf-8").splitlines():
    if not line.strip() or line.startswith("#"):
        continue
    tid, title, author, lic, page = line.split("\t")
    src = ROOT / "entrada" / f"{tid}.mp3"
    if not src.is_file():
        continue
    if not OK.match(lic):
        print(f"NO entra {tid}: licencia «{lic}»")
        continue
    out = ROOT / "tracks" / f"{tid}.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ac", "2", "-b:a", "128k", "-map_metadata", "-1", str(out)], check=True)  # noqa: S603,S607  # nosec
    size = out.stat().st_size
    if size > 15 * 1024 * 1024:
        out.unlink()
        print(f"NO entra {tid}: más de 15 MB")
        continue
    secs = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)], capture_output=True, text=True, check=True).stdout)  # noqa: S603,S607  # nosec
    cat["tracks"] = [t for t in cat["tracks"] if t["id"] != tid] + [{
        "id": tid, "title": title, "composer": author, "performer": author, "source_url": page, "license": lic,
        "license_url": "https://creativecommons.org/publicdomain/zero/1.0/" if lic.startswith("CC0") else "https://creativecommons.org/licenses/by/4.0/",
        "credit": f"Música: {author} · {lic}", "checked": dt.date.today().isoformat(), "file": f"tracks/{tid}.mp3", "bytes": size, "secs": round(secs),
    }]
    added += 1
    print(f"añadida: {tid}")
(ROOT / "catalog.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"\nAñadidas: {added}")
sys.exit(0)
