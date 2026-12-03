"""
Área Gourmet 06 — Cooler Carrinho Térmico de Bebidas com Rodinhas (0.82m x 0.46m x 0.86m)
Estrutura em aço preto fosco com 4 rodinhas giratórias e prateleira inferior,
cuba térmica em aço vermelho-vinho com tampa dupla articulada, puxadores cromados,
alça lateral de transporte e abridor de garrafas frontal. Frente em -Y.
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
    W, D = 0.78, 0.44
    mat_red = sr.make_ceramic("Cooler_Red_Enamel", color=(0.56, 0.06, 0.08, 1.0), roughness=0.22, coat_weight=0.55)
    mat_black = pal["black_metal"]
    mat_chrome = pal["chrome"]

    # 1. 4 Rodinhas + 4 pernas verticais + prateleira inferior
    for sx in (-W * 0.5 + 0.04, W * 0.5 - 0.04):
        for sy in (-D * 0.5 + 0.04, D * 0.5 - 0.04):
            hc.add_cylinder(f"Wheel_{sx:+.2f}_{sy:+.2f}", (sx, sy, 0.032), 0.032, 0.022, col, pal["rubber"], rotation=(0.0, math.radians(90), 0.0))
            hc.add_cylinder(f"Leg_{sx:+.2f}_{sy:+.2f}", (sx, sy, 0.28), 0.015, 0.44, col, mat_black)

    hc.add_box("Lower_Shelf", (0.0, 0.0, 0.16), (W - 0.06, D - 0.06, 0.020), col, mat_black, bevel_width=0.003)

    # 2. Cuba térmica principal + tampa dupla com puxadores cromados
    tub_z = 0.65
    tub_h = 0.34
    hc.add_box("Cooler_Tub", (0.0, 0.0, tub_z), (W, D, tub_h), col, mat_red, bevel_width=0.014)
    hc.add_box("Cooler_Rim", (0.0, 0.0, tub_z + tub_h * 0.5 + 0.008), (W + 0.02, D + 0.02, 0.022), col, mat_black, bevel_width=0.004)
    # 2 tampas articuladas
    for side in (-1.0, 1.0):
        hc.add_box(f"Lid_{side:+.0f}", (side * (W * 0.25), 0.0, tub_z + tub_h * 0.5 + 0.028), (W * 0.48, D - 0.02, 0.022), col, mat_red, bevel_width=0.006)
        hc.add_box(f"Lid_Handle_{side:+.0f}", (side * (W * 0.25), -D * 0.28, tub_z + tub_h * 0.5 + 0.046), (0.11, 0.018, 0.016), col, mat_chrome, bevel_width=0.003)

    # 3. Alça lateral direita de transporte + abridor de garrafas e coletor de tampinhas na frente (-Y)
    hc.add_cylinder("Push_Bar", (W * 0.5 + 0.055, 0.0, 0.76), 0.011, D - 0.12, col, mat_chrome, rotation=(math.radians(90), 0.0, 0.0))
    for sy in (-0.14, 0.14):
        hc.add_cylinder(f"Push_Arm_{sy:+.2f}", (W * 0.5 + 0.025, sy, 0.76), 0.009, 0.065, col, mat_chrome, rotation=(0.0, math.radians(90), 0.0))
    hc.add_box("Bottle_Opener", (-0.28, -D * 0.5 - 0.008, 0.72), (0.042, 0.018, 0.062), col, mat_chrome, bevel_width=0.003)
    hc.add_box("Cap_Catcher", (-0.28, -D * 0.5 - 0.028, 0.58), (0.095, 0.055, 0.11), col, mat_black, bevel_width=0.004)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Cooler_Bebidas_Rodinhas")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "cooler_bebidas_rodinhas", elevation_deg=18.0)


if __name__ == "__main__":
    main()
