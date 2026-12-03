"""
10 — Aparador / Buffet em Madeira Freijó (1.45m x 0.42m x 0.80m)
Móvel elegante em madeira freijó com 3 portas shaker, puxadores verticais em
preto fosco, tampo chanfrado, pés altos em metal preto fosco e traseira com MDF.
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
    W, D, H = 1.45, 0.42, 0.80
    leg_h = 0.22
    t = 0.022
    cab_h = H - leg_h
    hw, hd = W * 0.5, D * 0.5
    y_front = -hd
    y_back = hd

    # 1. Base alta em metal preto fosco (4 pernas + quadro retangular)
    for ix, fx in enumerate((-hw + 0.08, hw - 0.08)):
        for iy, fy in enumerate((-hd + 0.05, hd - 0.05)):
            sc.add_box(f"Leg_{ix}_{iy}", (fx, fy, leg_h * 0.5 + 0.004), (0.024, 0.024, leg_h), col, pal["black_metal"], bevel_width=0.002)
            sc.add_cylinder(f"Pad_{ix}_{iy}", (fx, fy, 0.004), 0.014, 0.008, col, pal["rubber"])
    sc.add_box("Base_F", (0.0, -hd + 0.05, leg_h - 0.012), (W - 0.16, 0.022, 0.022), col, pal["black_metal"])
    sc.add_box("Base_B", (0.0, hd - 0.05, leg_h - 0.012), (W - 0.16, 0.022, 0.022), col, pal["black_metal"])

    # 2. Carcaça em madeira freijó
    sc.add_box("Cab_Bottom", (0.0, 0.0, leg_h + t * 0.5), (W, D, t), col, pal["wood"])
    sc.add_box("Cab_Top", (0.0, -0.004, H - t * 0.5), (W + 0.014, D + 0.010, t), col, pal["wood"])
    side_h = cab_h - 2 * t
    side_cz = leg_h + t + side_h * 0.5
    sc.add_box("Cab_Side_L", (-hw + t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    sc.add_box("Cab_Side_R", (hw - t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    sc.add_box("Cab_Back", (0.0, y_back - 0.008, side_cz), (W - 2 * t, 0.008, side_h), col, pal["back_mdf"], bevel_width=0.001)
    sc.add_box("Cab_Back_H", (0.0, y_back - 0.004, side_cz), (0.018, 0.010, side_h), col, pal["wood"])

    # 3. 3 Portas shaker em madeira + puxadores em preto fosco
    door_t = 0.020
    gap = 0.004
    y_door_front = y_front - door_t
    z0, z1 = leg_h + 0.004, H - t - 0.004
    x_l, x_r = -hw + 0.004, hw - 0.004
    col_w = (x_r - x_l - 2 * gap) / 3.0
    cols = [(x_l + i * (col_w + gap), x_l + i * (col_w + gap) + col_w) for i in range(3)]

    for i, (xmin, xmax) in enumerate(cols):
        sc.add_shaker_door(f"Door_{i}", xmin, xmax, z0, z1, y_door_front, door_t, col, pal["wood"], frame_w=0.038)

    hz = z1 - 0.13
    sc.add_bar_handle("H_0", (cols[0][1] - 0.022, y_door_front, hz), 0.16, "V", col, pal["black_metal"])
    sc.add_bar_handle("H_1", (cols[1][0] + 0.022, y_door_front, hz), 0.16, "V", col, pal["black_metal"])
    sc.add_bar_handle("H_2", (cols[2][0] + 0.022, y_door_front, hz), 0.16, "V", col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Aparador_Buffet")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "aparador_buffet", elevation_deg=18.0)


if __name__ == "__main__":
    main()
