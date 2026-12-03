"""
07 — Armário Aéreo de Cozinha (1.40m x 0.36m x 0.72m)
Módulo suspenso em madeira freijó com 3 portas shaker, puxadores metálicos preto fosco,
nicho aberto inferior com divisórias para temperos/louças e trilho de fixação traseiro.
"""

from __future__ import annotations

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COZINHA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if COZINHA_DIR not in sys.path:
    sys.path.insert(0, COZINHA_DIR)

import kitchen_common as kc  # noqa: E402
from kitchen_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, D, H = 1.40, 0.36, 0.72
    t = 0.020
    niche_h = 0.17
    y_front = -D * 0.5
    y_back = D * 0.5

    # 1. Carcaça principal (laterais, topo, base e prateleira do nicho inferior)
    kc.add_box("Cab_Bottom", (0.0, 0.0, t * 0.5), (W, D, t), col, pal["wood"])
    kc.add_box("Cab_Top", (0.0, -0.004, H - t * 0.5), (W + 0.010, D + 0.008, t), col, pal["wood"])
    kc.add_box("Cab_Side_L", (-W * 0.5 + t * 0.5, 0.0, H * 0.5), (t, D, H - 2 * t), col, pal["wood"])
    kc.add_box("Cab_Side_R", (W * 0.5 - t * 0.5, 0.0, H * 0.5), (t, D, H - 2 * t), col, pal["wood"])
    kc.add_box("Niche_Shelf", (0.0, 0.0, niche_h), (W - 2 * t, D - 0.008, t), col, pal["wood"])

    # Divisórias verticais no nicho aberto inferior
    for dx in (-W / 6.0, W / 6.0):
        kc.add_box(f"Niche_Div_{dx:.2f}", (dx, 0.0, (t + niche_h) * 0.5), (0.016, D - 0.012, niche_h - t), col, pal["wood"])

    # Fundo em MDF + perfil H + régua de fixação na parede (180°)
    kc.add_box("Cab_Back", (0.0, y_back - 0.007, H * 0.5), (W - 2 * t, 0.007, H - 2 * t), col, pal["back_mdf"], bevel_width=0.001)
    kc.add_box("Wall_Mount_Rail", (0.0, y_back + 0.004, H - 0.075), (W - 0.08, 0.010, 0.055), col, pal["black_metal"], bevel_width=0.001)

    # 2. 3 Portas shaker acima do nicho
    door_t = 0.018
    gap = 0.004
    y_door_front = y_front - door_t
    z0 = niche_h + t * 0.5 + 0.002
    z1 = H - t - 0.003
    x_l, x_r = -W * 0.5 + 0.004, W * 0.5 - 0.004
    col_w = (x_r - x_l - 2 * gap) / 3.0
    cols = [(x_l + i * (col_w + gap), x_l + i * (col_w + gap) + col_w) for i in range(3)]

    for i, (xmin, xmax) in enumerate(cols):
        kc.add_shaker_door(f"Door_{i}", xmin, xmax, z0, z1, y_door_front, door_t, col, pal["wood"], frame_w=0.036)

    hz = z0 + 0.11
    kc.add_bar_handle("H_0", (cols[0][1] - 0.020, y_door_front, hz), 0.15, "V", col, pal["black_metal"])
    kc.add_bar_handle("H_1", (cols[1][0] + 0.020, y_door_front, hz), 0.15, "V", col, pal["black_metal"])
    kc.add_bar_handle("H_2", (cols[2][0] + 0.020, y_door_front, hz), 0.15, "V", col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Armario_Aereo")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "armario_aereo", elevation_deg=16.0)


if __name__ == "__main__":
    main()
