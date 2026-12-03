"""
04 — Puff Redondo Estofado (Ø 0.48m x 0.43m)
Corpo cilíndrico estofado em tecido bege/linho com friso decorativo metálico em latão,
tampo macio abaulado e base recuada em madeira freijó com sapatas.
"""

from __future__ import annotations

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if SALA_DIR not in sys.path:
    sys.path.insert(0, SALA_DIR)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402


def build(col, pal) -> None:
    R = 0.24
    # 1. Base recuada em madeira freijó + sapatas
    sc.add_cylinder("Puff_Base_Wood", (0.0, 0.0, 0.032), R - 0.025, 0.056, col, pal["wood"], vertices=48, bevel_width=0.004)
    sc.add_cylinder("Puff_Pad", (0.0, 0.0, 0.004), R - 0.045, 0.008, col, pal["rubber"], vertices=40)

    # 2. Aro decorativo fino em latão dourado entre base e estofado
    sc.add_cylinder("Brass_Trim_Ring", (0.0, 0.0, 0.072), R + 0.002, 0.022, col, pal["brass"], vertices=56, bevel_width=0.003)

    # 3. Corpo principal estofado + almofada superior macia
    sc.add_cylinder("Puff_Body", (0.0, 0.0, 0.215), R, 0.27, col, pal["pillow_beige"], vertices=56, bevel_width=0.024)
    sc.add_cylinder("Puff_Top_Cushion", (0.0, 0.0, 0.375), R - 0.004, 0.095, col, pal["pillow_beige"], vertices=56, bevel_width=0.036)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Puff_Redondo")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "puff_redondo", elevation_deg=20.0)


if __name__ == "__main__":
    main()
