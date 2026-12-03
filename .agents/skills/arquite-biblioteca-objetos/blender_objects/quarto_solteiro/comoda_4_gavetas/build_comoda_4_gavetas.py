"""
Quarto Solteiro 05 — Cômoda 4 Gavetas em Madeira Freijó (0.88m x 0.46m x 0.94m)
4 gavetas largas com puxadores duplos preto fosco, tampo chanfrado, pés estruturais
e fundo em MDF com perfil central.
"""

from __future__ import annotations

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, D, H = 0.88, 0.46, 0.94
    leg_h = 0.12
    t = 0.022
    cab_h = H - leg_h
    hw, hd = W * 0.5, D * 0.5

    for ix, fx in enumerate((-hw + 0.06, hw - 0.06)):
        for iy, fy in enumerate((-hd + 0.06, hd - 0.06)):
            hc.add_box(f"Leg_{ix}_{iy}", (fx, fy, leg_h * 0.5 + 0.004), (0.036, 0.036, leg_h), col, pal["black_metal"])
            hc.add_cylinder(f"Pad_{ix}_{iy}", (fx, fy, 0.004), 0.016, 0.008, col, pal["rubber"])

    hc.add_box("Bottom", (0.0, 0.0, leg_h + t * 0.5), (W, D, t), col, pal["wood"])
    hc.add_box("Top", (0.0, -0.004, H - t * 0.5), (W + 0.014, D + 0.010, t), col, pal["wood"])
    side_h = cab_h - 2 * t
    side_cz = leg_h + t + side_h * 0.5
    hc.add_box("Side_L", (-hw + t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    hc.add_box("Side_R", (hw - t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    hc.add_box("Back", (0.0, hd - 0.008, side_cz), (W - 2 * t, 0.008, side_h), col, pal["back_mdf"], bevel_width=0.001)

    gap = 0.004
    z0, z1 = leg_h + 0.004, H - t - 0.004
    dh = (z1 - z0 - 3 * gap) / 4.0
    y_front = -hd - 0.020
    for g in range(4):
        gz0 = z0 + g * (dh + gap)
        cz = gz0 + dh * 0.5
        hc.add_box(f"Drawer_{g}", (0.0, y_front + 0.010, cz), (W - 0.008, 0.020, dh), col, pal["wood"])
        for side in (-1.0, 1.0):
            hc.add_bar_handle(f"Handle_{g}_{side}", (side * 0.22, y_front, cz), 0.15, "H", col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Comoda_4_Gavetas")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "comoda_4_gavetas", elevation_deg=18.0)


if __name__ == "__main__":
    main()
