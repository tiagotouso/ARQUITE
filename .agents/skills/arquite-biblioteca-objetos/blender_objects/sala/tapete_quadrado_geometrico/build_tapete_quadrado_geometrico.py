"""
Tapete 02 — Tapete Quadrado Geométrico Minimalista (2.20m x 2.20m x 0.018m)
Base em tecido cru/areia com borda costurada, linhas geométricas modernas em relevo
chumbo/preto formando quadrados e losangos minimalistas.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if SALA_DIR not in sys.path:
    sys.path.insert(0, SALA_DIR)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402


def build(col, pal) -> None:
    S = 2.20
    H = 0.016
    mat_base = sr.make_fabric("Rug_Cream_Base", color=(0.88, 0.85, 0.79, 1.0), roughness=0.92)
    mat_line = sr.make_fabric("Rug_Charcoal_Line", color=(0.14, 0.15, 0.17, 1.0), roughness=0.90)
    mat_border = sr.make_fabric("Rug_Sand_Border", color=(0.76, 0.71, 0.63, 1.0), roughness=0.92)

    # Base quadrada macia + borda perimetral costurada
    sc.add_box("Rug_Base", (0.0, 0.0, H * 0.5), (S, S, H), col, mat_base, bevel_width=0.006, bevel_segments=3)
    # Moldura externa sutil em relevo
    for sy in (-S * 0.5 + 0.05, S * 0.5 - 0.05):
        sc.add_box(f"Border_H_{sy:+.2f}", (0.0, sy, H + 0.001), (S - 0.06, 0.05, 0.003), col, mat_border, bevel_width=0.001)
    for sx in (-S * 0.5 + 0.05, S * 0.5 - 0.05):
        sc.add_box(f"Border_V_{sx:+.2f}", (sx, 0.0, H + 0.001), (0.05, S - 0.16, 0.003), col, mat_border, bevel_width=0.001)

    # Linhas geométricas minimalistas em chumbo
    for off in (-0.68, 0.0, 0.68):
        sc.add_box(f"Line_H_{off:+.2f}", (0.0, off, H + 0.002), (S - 0.24, 0.028, 0.003), col, mat_line, bevel_width=0.001)
        sc.add_box(f"Line_V_{off:+.2f}", (off, 0.0, H + 0.002), (0.028, S - 0.24, 0.003), col, mat_line, bevel_width=0.001)
    # Losango central em relevo
    for ang in (45, -45):
        sc.add_box(f"Diag_{ang}", (0.0, 0.0, H + 0.0025), (1.10, 0.026, 0.003), col, mat_line, bevel_width=0.001, rotation=(0.0, 0.0, math.radians(ang)))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Tapete_Quadrado_Geometrico")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "tapete_quadrado_geometrico", elevation_deg=34.0)


if __name__ == "__main__":
    main()
