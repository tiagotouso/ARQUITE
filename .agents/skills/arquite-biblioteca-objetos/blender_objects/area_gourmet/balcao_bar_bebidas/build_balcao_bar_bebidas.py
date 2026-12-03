"""
Área Gourmet 07 — Carrinho Bar Gourmet para Bebidas e Taças (0.90m x 0.44m x 0.84m)
Estrutura metálica preta fosca com 4 rodinhas, 2 bandejas em madeira freijó com
guarda-corpo perimetral em latão dourado, suporte para 3 garrafas e alça lateral.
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
    W, D, H = 0.88, 0.44, 0.82
    mat_dark = pal["black_metal"]
    mat_wood = pal["wood"]
    mat_gold = sr.make_metal("Bar_Brass", color=(0.84, 0.66, 0.28, 1.0), roughness=0.24, brushed=True)

    # 1. 4 Rodinhas + 4 colunas verticais
    for sx in (-W * 0.5 + 0.02, W * 0.5 - 0.02):
        for sy in (-D * 0.5 + 0.02, D * 0.5 - 0.02):
            hc.add_cylinder(f"Wheel_{sx:+.2f}_{sy:+.2f}", (sx, sy, 0.030), 0.030, 0.018, col, pal["rubber"], rotation=(0.0, math.radians(90), 0.0))
            hc.add_cylinder(f"Post_{sx:+.2f}_{sy:+.2f}", (sx, sy, H * 0.5 + 0.025), 0.011, H - 0.03, col, mat_dark)

    # 2. Duas bandejas em madeira freijó (inferior e superior) + guarda-corpo dourado
    for idx, sz in enumerate((0.20, 0.72)):
        hc.add_box(f"Tray_{idx}", (0.0, 0.0, sz), (W - 0.02, D - 0.02, 0.024), col, mat_wood, bevel_width=0.004)
        rail_z = sz + 0.075
        hc.add_cylinder(f"Rail_F_{idx}", (0.0, -D * 0.5 + 0.02, rail_z), 0.0055, W - 0.04, col, mat_gold, rotation=(0.0, math.radians(90), 0.0))
        hc.add_cylinder(f"Rail_B_{idx}", (0.0, D * 0.5 - 0.02, rail_z), 0.0055, W - 0.04, col, mat_gold, rotation=(0.0, math.radians(90), 0.0))
        for sx in (-W * 0.5 + 0.02, W * 0.5 - 0.02):
            hc.add_cylinder(f"Rail_S_{idx}_{sx:+.2f}", (sx, 0.0, rail_z), 0.0055, D - 0.04, col, mat_gold, rotation=(math.radians(90), 0.0, 0.0))

    # 3. Alça lateral direita arqueada
    hc.add_cylinder("Push_Handle", (W * 0.5 + 0.04, 0.0, H + 0.02), 0.011, D - 0.04, col, mat_wood, rotation=(math.radians(90), 0.0, 0.0))
    for sy in (-D * 0.5 + 0.02, D * 0.5 - 0.02):
        hc.add_cylinder(f"Handle_Ext_{sy:+.2f}", (W * 0.5 + 0.01, sy, H + 0.02), 0.009, 0.06, col, mat_dark, rotation=(0.0, math.radians(90), 0.0))

    # 4. 3 Garrafas decorativas na bandeja inferior
    bottle_mats = [
        sr.make_ceramic("Bottle_1", color=(0.08, 0.28, 0.10, 1.0), roughness=0.14, coat_weight=0.8),
        sr.make_ceramic("Bottle_2", color=(0.54, 0.24, 0.05, 1.0), roughness=0.14, coat_weight=0.8),
        sr.make_ceramic("Bottle_3", color=(0.12, 0.14, 0.18, 1.0), roughness=0.14, coat_weight=0.8),
    ]
    for i, b_mat in enumerate(bottle_mats):
        bx = -0.26 + i * 0.11
        hc.add_cylinder(f"B_Body_{i}", (bx, 0.0, 0.305), 0.036, 0.19, col, b_mat, vertices=18)
        hc.add_cylinder(f"B_Neck_{i}", (bx, 0.0, 0.435), 0.013, 0.08, col, b_mat, vertices=14)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Balcao_Bar_Bebidas")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "balcao_bar_bebidas", elevation_deg=18.0)


if __name__ == "__main__":
    main()
