"""
Banheiro 02 — Gabinete de Banheiro com Cuba de Apoio e Torneira (0.90m x 0.48m x 0.94m)
Gabinete em madeira freijó com 2 portas shaker + 2 gavetas laterais, tampo em
mármore branco com frontão, cuba de apoio oval em porcelana branca com válvula
click cromada e torneira misturador bica alta cromada.
"""

from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, D, H = 0.90, 0.46, 0.80
    leg_h = 0.16
    top_t = 0.028
    t = 0.020
    cab_h = H - leg_h - top_t
    hw, hd = W * 0.5, D * 0.5

    # 1. Pernas em metal preto fosco
    for ix, fx in enumerate((-hw + 0.05, hw - 0.05)):
        for iy, fy in enumerate((-hd + 0.05, hd - 0.05)):
            hc.add_box(f"Leg_{ix}_{iy}", (fx, fy, leg_h * 0.5 + 0.004), (0.022, 0.022, leg_h), col, pal["black_metal"])
            hc.add_cylinder(f"Pad_{ix}_{iy}", (fx, fy, 0.004), 0.013, 0.008, col, pal["rubber"])

    # 2. Carcaça em madeira freijó
    side_h = cab_h - t
    side_cz = leg_h + t + side_h * 0.5
    hc.add_box("Cab_Bottom", (0.0, 0.0, leg_h + t * 0.5), (W, D, t), col, pal["wood"])
    hc.add_box("Cab_Side_L", (-hw + t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    hc.add_box("Cab_Side_R", (hw - t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    hc.add_box("Cab_Back", (0.0, hd - 0.008, side_cz), (W - 2 * t, 0.008, side_h), col, pal["back_mdf"], bevel_width=0.001)

    # 2 Portas à esquerda + 2 gavetas à direita
    gap = 0.004
    y_front = -hd - 0.018
    z0, z1 = leg_h + 0.004, H - top_t - 0.004
    w_l = W * 0.62
    pw = (w_l - 0.008 - gap) * 0.5
    x0 = -hw + 0.004
    hc.add_shaker_door("Door_0", x0, x0 + pw, z0, z1, y_front, 0.018, col, pal["wood"], frame_w=0.034)
    hc.add_shaker_door("Door_1", x0 + pw + gap, x0 + 2 * pw + gap, z0, z1, y_front, 0.018, col, pal["wood"], frame_w=0.034)
    hc.add_bar_handle("H_0", (x0 + pw - 0.018, y_front, z1 - 0.12), 0.14, "V", col, pal["black_metal"])
    hc.add_bar_handle("H_1", (x0 + pw + gap + 0.018, y_front, z1 - 0.12), 0.14, "V", col, pal["black_metal"])

    gx0 = x0 + 2 * pw + 2 * gap
    gx1 = hw - 0.004
    dh = (z1 - z0 - gap) * 0.5
    for g in range(2):
        cz = z0 + g * (dh + gap) + dh * 0.5
        hc.add_box(f"Drawer_{g}", ((gx0 + gx1) * 0.5, y_front + 0.009, cz), (gx1 - gx0, 0.018, dh), col, pal["wood"])
        hc.add_bar_handle(f"H_D_{g}", ((gx0 + gx1) * 0.5, y_front, cz), 0.14, "H", col, pal["black_metal"])

    # 3. Tampo em mármore branco + frontão traseiro
    hc.add_box("Marble_Top", (0.0, -0.008, H - top_t * 0.5), (W + 0.020, D + 0.028, top_t), col, pal["marble_white"], bevel_width=0.003)
    hc.add_box("Marble_Backsplash", (0.0, hd - 0.004, H + 0.042), (W + 0.020, 0.020, 0.085), col, pal["marble_white"], bevel_width=0.002)

    # 4. Cuba de apoio oval em porcelana branca + válvula click cromada
    basin_x, basin_y = -0.08, -0.02
    basin_profile = [
        (0.0, H),
        (0.11, H),
        (0.165, H + 0.035),
        (0.185, H + 0.125),
        (0.180, H + 0.132),
        (0.172, H + 0.125),
        (0.150, H + 0.040),
        (0.100, H + 0.015),
        (0.0, H + 0.015),
    ]
    basin = hc.create_lathe_mesh("Vessel_Sink", basin_profile, 56, col, pal["porcelain"], location=(basin_x, basin_y, 0.0), subsurf=True)
    basin.scale = (1.28, 0.92, 1.0)
    hc.add_cylinder("Drain_Click", (basin_x, basin_y, H + 0.018), 0.026, 0.006, col, pal["chrome"])

    # 5. Torneira bica alta cromada atrás da cuba (+Y)
    fx, fy = basin_x, basin_y + 0.195
    hc.add_cylinder("Faucet_Body", (fx, fy, H + 0.13), 0.018, 0.26, col, pal["chrome"], bevel_width=0.002)
    hc.add_box("Faucet_Spout", (fx, fy - 0.075, H + 0.245), (0.022, 0.15, 0.016), col, pal["chrome"], bevel_width=0.004)
    hc.add_box("Faucet_Lever", (fx, fy, H + 0.272), (0.024, 0.085, 0.010), col, pal["chrome"], bevel_width=0.003)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Gabinete_Banheiro_Cuba")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "gabinete_banheiro_cuba", elevation_deg=20.0)


if __name__ == "__main__":
    main()
