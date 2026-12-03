"""
Quarto Casal 05 — Espelho de Corpo Inteiro com Cavalete (0.64m x 0.44m x 1.76m)
Moldura alta em madeira freijó com topo levemente arredondado, espelho vertical
cristalino, fundo em MDF e cavalete traseiro articulado em metal preto fosco.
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
    W, H, D = 0.64, 1.76, 0.042
    fw = 0.036
    tilt = math.radians(-8.0)

    # Moldura + Espelho levemente inclinados para trás
    cy = 0.0
    cz = H * 0.5
    hc.add_box("Frame_Outer", (0.0, cy, cz), (W, D, H), col, pal["wood"], bevel_width=0.008, rotation=(tilt, 0.0, 0.0))
    hc.add_box("Mirror_Glass", (0.0, cy - 0.018, cz), (W - 2 * fw, 0.008, H - 2 * fw), col, pal["mirror"], bevel_width=0.001, rotation=(tilt, 0.0, 0.0))
    hc.add_box("Back_MDF", (0.0, cy + 0.018, cz), (W - 2 * fw, 0.008, H - 2 * fw), col, pal["back_mdf"], bevel_width=0.001, rotation=(tilt, 0.0, 0.0))

    # Cavalete traseiro articulado em metal preto fosco (+Y, 180°)
    stand_tilt = math.radians(16.0)
    for side in (-1.0, 1.0):
        hc.add_box(f"Easel_Leg_{side}", (side * 0.22, 0.24, 0.68), (0.022, 0.022, 1.40), col, pal["black_metal"], bevel_width=0.003, rotation=(stand_tilt, 0.0, 0.0))
    hc.add_box("Easel_Bar_Top", (0.0, 0.14, 1.24), (0.46, 0.022, 0.022), col, pal["black_metal"])
    hc.add_box("Easel_Bar_Bot", (0.0, 0.36, 0.24), (0.46, 0.020, 0.020), col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Espelho_Corpo_Inteiro")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "espelho_corpo_inteiro", elevation_deg=14.0)


if __name__ == "__main__":
    main()
