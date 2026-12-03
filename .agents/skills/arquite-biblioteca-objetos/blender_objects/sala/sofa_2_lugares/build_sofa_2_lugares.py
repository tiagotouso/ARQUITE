"""
02 — Sofá 2 Lugares em Linho Cinza com Base de Madeira (1.56m x 0.88m x 0.84m)
No mesmo padrão visual do sofá de 3 lugares para compor conjunto de sala.
"""

from __future__ import annotations

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
SOFA3_DIR = os.path.join(SALA_DIR, "sofa_3_lugares")
for p in (SALA_DIR, SOFA3_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402
from build_sofa_3_lugares import build_sofa  # noqa: E402


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Sofa_2_Lugares")
    pal = sc.build_sala_palette()
    build_sofa(col, pal, seats=2)
    sc.render_sala_asset(col, SCRIPT_DIR, "sofa_2_lugares", elevation_deg=18.0)


if __name__ == "__main__":
    main()
