"""
Quarto Casal 02 — Mesa de Cabeceira Casal com Nicho (0.54m x 0.42m x 0.58m)
Madeira freijó com nicho superior aberto, 2 gavetas com puxadores preto fosco
e base metálica elevada.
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
    W, D, H = 0.54, 0.42, 0.58
    leg_h = 0.15
    t = 0.020
    hw, hd = W * 0.5, D * 0.5
    niche_z = H - 0.15

    for ix, fx in enumerate((-hw + 0.05, hw - 0.05)):
        for iy, fy in enumerate((-hd + 0.05, hd - 0.05)):
            hc.add_box(f"Leg_{ix}_{iy}", (fx, fy, leg_h * 0.5 + 0.004), (0.022, 0.022, leg_h), col, pal["black_metal"])
            hc.add_cylinder(f"Pad_{ix}_{iy}", (fx, fy, 0.004), 0.012, 0.008, col, pal["rubber"])

    side_h = H - leg_h - 2 * t
    side_cz = leg_h + t + side_h * 0.5
    hc.add_box("Bottom", (0.0, 0.0, leg_h + t * 0.5), (W, D, t), col, pal["wood"])
    hc.add_box("Top", (0.0, -0.004, H - t * 0.5), (W + 0.014, D + 0.010, t), col, pal["wood"])
    hc.add_box("Niche_Shelf", (0.0, 0.0, niche_z), (W - 2 * t, D - 0.01, t), col, pal["wood"])
    hc.add_box("Side_L", (-hw + t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    hc.add_box("Side_R", (hw - t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    hc.add_box("Back", (0.0, hd - 0.008, side_cz), (W - 2 * t, 0.008, side_h), col, pal["back_mdf"], bevel_width=0.001)

    # 2 Gavetas abaixo do nicho
    gap = 0.004
    z0, z1 = leg_h + 0.004, niche_z - t * 0.5 - 0.002
    dh = (z1 - z0 - gap) * 0.5
    y_front = -hd - 0.018
    for g in range(2):
        cz = z0 + g * (dh + gap) + dh * 0.5
        hc.add_box(f"Drawer_{g}", (0.0, y_front + 0.009, cz), (W - 0.008, 0.018, dh), col, pal["wood"])
        hc.add_bar_handle(f"Handle_{g}", (0.0, y_front, cz), 0.16, "H", col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Mesa_Cabeceira_Casal")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "mesa_cabeceira_casal", elevation_deg=18.0)


if __name__ == "__main__":
    main()
