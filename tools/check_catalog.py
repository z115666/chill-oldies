"""CI: cada pista tiene ficha completa, su archivo existe y pesa menos de 15 MB; no hay audio sin ficha."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEED = ("id", "title", "source_url", "license", "checked", "file", "bytes", "secs")
cat = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
bad = []
listed = set()
for t in cat["tracks"]:
    bad += [f"{t.get('id')}: falta {k}" for k in NEED if not t.get(k)]
    f = ROOT / t.get("file", "")
    listed.add(f.name)
    if not f.is_file():
        bad.append(f"{t.get('id')}: no existe {t.get('file')}")
    elif f.stat().st_size > 15 * 1024 * 1024:
        bad.append(f"{t.get('id')}: más de 15 MB")
bad += [f"audio sin ficha: {p.name}" for p in (ROOT / "tracks").glob("*.mp3") if p.name not in listed]
print("\n".join(bad) or f"ok: {len(cat['tracks'])} pistas")
sys.exit(1 if bad else 0)
