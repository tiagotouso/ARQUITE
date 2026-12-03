"""
Mesa Varanda Bistrô Redonda (Ø 0.70m x 0.74m)
Mesinha bistrô individual para varandas e sacadas: tampo redondo em madeira freijó
com borda chanfrada, flange metálica sob o tampo, coluna central em aço preto fosco
e base em cruz com 4 sapatas niveladoras de borracha.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    # 1. Tampo redondo em madeira freijó + flange metálica de fixação
    hc.add_cylinder("Table_Top", (0.0, 0.0, 0.726), 0.35, 0.028, col, pal["wood"], vertices=64, bevel_width=0.005)
    hc.add_cylinder("Top_Flange", (0.0, 0.0, 0.706), 0.11, 0.012, col, pal["black_metal"], vertices=32, bevel_width=0.002)

    # 2. Coluna central metálica + colar de reforço na base
    hc.add_cylinder("Table_Stem", (0.0, 0.0, 0.365), 0.026, 0.68, col, pal["black_metal"], vertices=32)
    hc.add_cylinder("Base_Collar", (0.0, 0.0, 0.042), 0.046, 0.036, col, pal["black_metal"], vertices=32, bevel_width=0.004)

    # 3. Base em cruz + 4 sapatas niveladoras de borracha
    for ang_deg in (0, 90):
        hc.add_box(
            f"Table_Foot_{ang_deg}",
            (0.0, 0.0, 0.024),
            (0.50, 0.036, 0.026),
            col,
            pal["black_metal"],
            bevel_width=0.004,
            rotation=(0.0, 0.0, math.radians(ang_deg)),
        )
    for px, py in ((-0.23, 0.0), (0.23, 0.0), (0.0, -0.23), (0.0, 0.23)):
        hc.add_cylinder(f"Foot_Pad_{px:+.2f}_{py:+.2f}", (px, py, 0.006), 0.018, 0.012, col, pal["rubber"], vertices=20)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Mesa_Varanda_Bistro")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "mesa_varanda_bistro", elevation_deg=20.0)


if __name__ == "__main__":
    main()
