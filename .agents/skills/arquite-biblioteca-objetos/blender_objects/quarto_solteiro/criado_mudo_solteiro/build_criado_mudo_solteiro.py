"""
Quarto Solteiro 02 — Criado-mudo em Madeira Freijó (0.46m x 0.40m x 0.56m)
2 gavetas com puxadores preto fosco, tampo chanfrado e pés altos em metal preto.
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
    W, D, H = 0.46, 0.40, 0.56
    leg_h = 0.18
    t = 0.020
    cab_h = H - leg_h
    hw, hd = W * 0.5, D * 0.5

    # Pés metálicos
    for ix, fx in enumerate((-hw + 0.045, hw - 0.045)):
        for iy, fy in enumerate((-hd + 0.045, hd - 0.045)):
            hc.add_box(f"Leg_{ix}_{iy}", (fx, fy, leg_h * 0.5 + 0.004), (0.020, 0.020, leg_h), col, pal["black_metal"])
            hc.add_cylinder(f"Pad_{ix}_{iy}", (fx, fy, 0.004), 0.012, 0.008, col, pal["rubber"])

    # Carcaça
    hc.add_box("Bottom", (0.0, 0.0, leg_h + t * 0.5), (W, D, t), col, pal["wood"])
    hc.add_box("Top", (0.0, -0.004, H - t * 0.5), (W + 0.012, D + 0.008, t), col, pal["wood"])
    side_h = cab_h - 2 * t
    side_cz = leg_h + t + side_h * 0.5
    hc.add_box("Side_L", (-hw + t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    hc.add_box("Side_R", (hw - t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    hc.add_box("Back", (0.0, hd - 0.008, side_cz), (W - 2 * t, 0.008, side_h), col, pal["back_mdf"], bevel_width=0.001)

    # 2 Gavetas frontais
    gap = 0.004
    z0, z1 = leg_h + 0.004, H - t - 0.004
    dh = (z1 - z0 - gap) * 0.5
    y_front = -hd - 0.018
    for g in range(2):
        gz0 = z0 + g * (dh + gap)
        hc.add_box(f"Drawer_{g}", (0.0, y_front + 0.009, gz0 + dh * 0.5), (W - 0.008, 0.018, dh), col, pal["wood"])
        hc.add_bar_handle(f"Handle_{g}", (0.0, y_front, gz0 + dh * 0.5), 0.14, "H", col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Criado_Mudo_Solteiro")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "criado_mudo_solteiro", elevation_deg=18.0)


if __name__ == "__main__":
    main()
