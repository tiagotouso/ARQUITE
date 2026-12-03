"""
Área Gourmet 02 — Adega Climatizada de Vinhos (0.50m x 0.54m x 0.90m)
Gabinete preto fosco, porta de vidro fumê com puxador em inox, 5 prateleiras ripadas
em madeira freijó com garrafas de vinho deitadas visíveis e painel digital superior.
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
    W, D, H = 0.50, 0.54, 0.90
    mat_black = pal["black_metal"]
    mat_chrome = pal["chrome"]
    mat_wood = pal["wood"]
    mat_wine = sr.make_ceramic("Wine_Bottle_Dark", color=(0.05, 0.14, 0.05, 1.0), roughness=0.12, coat_weight=0.85)
    mat_foil = sr.make_ceramic("Wine_Foil_Red", color=(0.55, 0.04, 0.08, 1.0), roughness=0.32, coat_weight=0.25)

    for sx in (-W * 0.5 + 0.045, W * 0.5 - 0.045):
        for sy in (-D * 0.5 + 0.045, D * 0.5 - 0.045):
            hc.add_cylinder(f"Foot_{sx:+.2f}_{sy:+.2f}", (sx, sy, 0.012), 0.020, 0.024, col, pal["rubber"])

    wall = 0.032
    hc.add_box("Cab_Back", (0.0, D * 0.5 - 0.025, H * 0.5 + 0.012), (W, 0.05, H - 0.024), col, mat_black, bevel_width=0.004)
    hc.add_box("Cab_Top", (0.0, 0.0, H - 0.028), (W, D, 0.056), col, mat_black, bevel_width=0.004)
    hc.add_box("Cab_Base", (0.0, 0.0, 0.085), (W, D, 0.12), col, mat_black, bevel_width=0.004)
    for side in (-1.0, 1.0):
        hc.add_box(f"Cab_Side_{side:+.0f}", (side * (W * 0.5 - wall * 0.5), 0.0, H * 0.5 + 0.012), (wall, D, H - 0.024), col, mat_black, bevel_width=0.004)

    # 5 Prateleiras de madeira com garrafas de vinho deitadas
    for s_i in range(5):
        sz = 0.19 + s_i * 0.135
        hc.add_box(f"Wood_Shelf_{s_i}", (0.0, 0.02, sz), (W - 2 * wall - 0.01, D - 0.10, 0.016), col, mat_wood, bevel_width=0.002)
        for b_i in range(4):
            bx = -0.15 + b_i * 0.10
            hc.add_cylinder(f"Wine_Body_{s_i}_{b_i}", (bx, 0.04, sz + 0.042), 0.032, 0.22, col, mat_wine, rotation=(math.radians(90), 0.0, 0.0), vertices=16)
            hc.add_cylinder(f"Wine_Neck_{s_i}_{b_i}", (bx, -0.10, sz + 0.042), 0.012, 0.09, col, mat_foil, rotation=(math.radians(90), 0.0, 0.0), vertices=12)

    # Porta frontal de vidro fumê + moldura fina + puxador inox
    dy = -D * 0.5 - 0.012
    dh = H - 0.12
    dz = 0.095 + dh * 0.5
    fw = 0.032
    hc.add_box("Door_Top", (0.0, dy, dz + dh * 0.5 - fw * 0.5), (W - 0.008, 0.024, fw), col, mat_black, bevel_width=0.003)
    hc.add_box("Door_Bot", (0.0, dy, dz - dh * 0.5 + fw * 0.5), (W - 0.008, 0.024, fw), col, mat_black, bevel_width=0.003)
    for side in (-1.0, 1.0):
        hc.add_box(f"Door_Side_{side:+.0f}", (side * (W * 0.5 - fw * 0.5 - 0.004), dy, dz), (fw, 0.024, dh - 2 * fw), col, mat_black, bevel_width=0.003)
    hc.add_box("Door_Glass", (0.0, dy, dz), (W - 2 * fw - 0.008, 0.006, dh - 2 * fw), col, pal["dark_glass"])
    # Painel LED superior
    hc.add_box("Temp_Display", (0.0, dy - 0.013, dz + dh * 0.5 - fw * 0.5), (0.09, 0.003, 0.016), col, pal["led_warm"])
    # Puxador inox vertical
    hx = -W * 0.5 + 0.024
    hc.add_cylinder("Handle_Bar", (hx, dy - 0.034, dz), 0.008, 0.34, col, mat_chrome, vertices=16)
    for pz in (dz - 0.13, dz + 0.13):
        hc.add_cylinder(f"Handle_Pin_{pz:.2f}", (hx, dy - 0.018, pz), 0.007, 0.030, col, mat_chrome, rotation=(math.radians(90), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Adega_Climatizada")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "adega_climatizada", elevation_deg=16.0)


if __name__ == "__main__":
    main()
