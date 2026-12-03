"""
Lavanderia 07 — Cesto de Roupa Suja com Tampa e Alças (0.44m x 0.36m x 0.62m)
Corpo retangular arredondado em fibra natural/bambu ripado com frestas de ventilação,
anel estrutural superior em madeira, alças laterais de corda/metal e tampa articulada
com puxador superior.
Frente em -Y.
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
    W, D, H = 0.44, 0.34, 0.60
    hw, hd = W * 0.5, D * 0.5

    mat_bamboo = sr.make_wood("Hamper_Bamboo", color_light=(0.76, 0.62, 0.42, 1.0), color_dark=(0.56, 0.42, 0.26, 1.0), roughness=0.52, grain_scale=10.0)
    mat_liner = pal["bed_white"]
    mat_dark = pal["black_metal"]

    # 1. Base sólida + saco interno em tecido claro (visível pelas frestas)
    hc.add_box("Base_Plate", (0.0, 0.0, 0.016), (W - 0.01, D - 0.01, 0.024), col, mat_bamboo, bevel_width=0.004)
    hc.add_box("Inner_Liner", (0.0, 0.0, H * 0.5), (W - 0.045, D - 0.045, H - 0.05), col, mat_liner, bevel_width=0.012)

    # 2. Ripas verticais de bambu ao redor das 4 faces
    # Frente e trás (-Y e +Y)
    n_front = 12
    for sy in (-hd + 0.008, hd - 0.008):
        for i in range(n_front):
            sx = -hw + 0.025 + i * ((W - 0.05) / (n_front - 1))
            hc.add_box(f"Slat_FB_{sy:+.2f}_{i}", (sx, sy, H * 0.5), (0.026, 0.012, H - 0.03), col, mat_bamboo, bevel_width=0.002)

    # Laterais (-X e +X)
    n_side = 9
    for sx in (-hw + 0.008, hw - 0.008):
        for i in range(n_side):
            sy = -hd + 0.025 + i * ((D - 0.05) / (n_side - 1))
            hc.add_box(f"Slat_LR_{sx:+.2f}_{i}", (sx, sy, H * 0.5), (0.012, 0.026, H - 0.03), col, mat_bamboo, bevel_width=0.002)

    # 4 cantoneiras verticais estruturais
    for sx in (-hw + 0.010, hw - 0.010):
        for sy in (-hd + 0.010, hd - 0.010):
            hc.add_cylinder(f"Corner_{sx:+.2f}_{sy:+.2f}", (sx, sy, H * 0.5), 0.014, H - 0.01, col, mat_bamboo, vertices=16)

    # 3. Aro superior reforçado + Tampa com puxador central
    hc.add_box("Top_Rim", (0.0, 0.0, H - 0.012), (W + 0.008, D + 0.008, 0.024), col, mat_bamboo, bevel_width=0.004)
    hc.add_box("Lid", (0.0, 0.0, H + 0.012), (W + 0.014, D + 0.014, 0.022), col, mat_bamboo, bevel_width=0.005)
    # Puxador em alça metálica discreta no topo da tampa
    hc.add_box("Lid_Handle_L", (-0.045, -0.02, H + 0.030), (0.008, 0.012, 0.020), col, mat_dark, bevel_width=0.001)
    hc.add_box("Lid_Handle_R", (0.045, -0.02, H + 0.030), (0.008, 0.012, 0.020), col, mat_dark, bevel_width=0.001)
    hc.add_box("Lid_Handle_Bar", (0.0, -0.02, H + 0.040), (0.10, 0.012, 0.009), col, mat_dark, bevel_width=0.002)

    # 4. Alças laterais em arco para transporte
    for side in (-1.0, 1.0):
        ax = side * (hw + 0.014)
        hc.add_box(f"Side_Handle_Bar_{side:+.0f}", (ax, 0.0, H - 0.11), (0.010, 0.12, 0.014), col, mat_dark, bevel_width=0.002)
        for py in (-0.055, 0.055):
            hc.add_box(f"Side_Handle_Pin_{side:+.0f}_{py:+.2f}", (side * (hw + 0.004), py, H - 0.11), (0.018, 0.012, 0.014), col, mat_dark, bevel_width=0.001)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Cesto_Roupa_Suja")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "cesto_roupa_suja", elevation_deg=20.0)


if __name__ == "__main__":
    main()
