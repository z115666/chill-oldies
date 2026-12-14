"""Añade en bloque las pistas de tools/candidatos.tsv con add_track.py (cada una pasa su propia comprobación)."""

import subprocess  # nosec B404
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ok = bad = 0
for line in (HERE / "candidatos.tsv").read_text(encoding="utf-8").splitlines():
    if not line.strip() or line.startswith("#"):
        continue
    ident, composer, died, *_ = line.split("\t")
    r = subprocess.run([sys.executable, str(HERE / "add_track.py"), ident, "--composer", composer, "--died", died])  # noqa: S603  # nosec
    ok, bad = (ok + 1, bad) if r.returncode == 0 else (ok, bad + 1)
print(f"\nAñadidas: {ok} · descartadas: {bad}")
