"""
Escritório 04 — Monitor Ultrawide 34" de Escritório (0.82m x 0.22m x 0.49m)
Tela 21:9 ultrafina sem bordas com vidro reflexivo escuro, coluna ergonômica com
ajuste de altura, base em V em alumínio escovado e painel traseiro de conexões.
Frente em -Y.
"""

from __future__ import annotations

import math
import os
import sys

from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, SH = 0.82, 0.355
    cz = 0.31
    mat_alu = sr.make_metal("Mon_Aluminum", color=(0.74, 0.76, 0.79, 1.0), roughness=0.26, brushed=True)
    mat_dark = pal["black_metal"]
    mat_plastic = pal["black_plastic"]

    # 1. Base em V em alumínio escovado + coluna ergonômica
    hc.add_box("Base_Hub", (0.0, 0.06, 0.008), (0.14, 0.09, 0.014), col, mat_alu, bevel_width=0.003)
    for side in (-1.0, 1.0):
        hc.add_box(
            f"Base_Leg_{side:+.0f}",
            (side * 0.13, -0.02, 0.007),
            (0.032, 0.22, 0.012),
            col,
            mat_alu,
            bevel_width=0.002,
            rotation=(0.0, 0.0, math.radians(side * 42)),
        )
    hc.add_box("Stand_Column", (0.0, 0.065, 0.195), (0.058, 0.026, 0.37), col, mat_alu, bevel_width=0.004)
    hc.add_box("VESA_Bracket", (0.0, 0.040, cz), (0.11, 0.030, 0.11), col, mat_dark, bevel_width=0.003)

    # 2. Corpo ultrafino do monitor + tela 21:9 frontal (-Y)
    hc.add_box("Monitor_Bezel", (0.0, 0.0, cz), (W, 0.018, SH), col, mat_dark, bevel_width=0.003)
    hc.add_box("Monitor_Screen", (0.0, -0.0092, cz + 0.005), (W - 0.012, 0.003, SH - 0.020), col, pal["dark_glass"], bevel_width=0.0008)
    hc.add_cylinder("Power_LED", (W * 0.5 - 0.04, -0.010, cz - SH * 0.5 + 0.006), 0.0022, 0.002, col, pal["led_warm"], rotation=(math.radians(90), 0.0, 0.0))

    # 3. Traseira estilizada (+Y) com entradas HDMI/DP/USB-C
    hc.add_box("Back_Shell", (0.0, 0.016, cz), (W - 0.08, 0.018, SH - 0.06), col, mat_plastic, bevel_width=0.006)
    hc.add_box("IO_Bay", (-0.18, 0.025, cz - 0.08), (0.14, 0.004, 0.04), col, pal["gray_plastic"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Monitor_Ultrawide")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "monitor_ultrawide", elevation_deg=14.0)


if __name__ == "__main__":
    main()
