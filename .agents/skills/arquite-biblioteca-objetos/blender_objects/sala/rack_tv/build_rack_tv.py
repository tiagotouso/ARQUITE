"""
05 — Rack para TV em Madeira Freijó (1.80m x 0.42m x 0.56m)
Estrutura em madeira freijó com pés metálicos preto fosco, 2 portas shaker nas
extremidades, 2 gavetas inferiores centrais, nicho central aberto para aparelhos
e passa-fios traseiro.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if SALA_DIR not in sys.path:
    sys.path.insert(0, SALA_DIR)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, D, H = 1.80, 0.42, 0.56
    leg_h = 0.16
    t = 0.022
    cab_h = H - leg_h
    hw, hd = W * 0.5, D * 0.5
    y_front = -hd
    y_back = hd

    # 1. Base metálica tubular em preto fosco (6 pés + travessas)
    for ix, fx in enumerate((-hw + 0.08, 0.0, hw - 0.08)):
        for iy, fy in enumerate((-hd + 0.05, hd - 0.05)):
            sc.add_box(f"Leg_{ix}_{iy}", (fx, fy, leg_h * 0.5), (0.024, 0.024, leg_h), col, pal["black_metal"], bevel_width=0.002)
            sc.add_cylinder(f"Pad_{ix}_{iy}", (fx, fy, 0.004), 0.014, 0.008, col, pal["rubber"])
    sc.add_box("Base_Rail_F", (0.0, -hd + 0.05, leg_h - 0.014), (W - 0.16, 0.022, 0.022), col, pal["black_metal"])
    sc.add_box("Base_Rail_B", (0.0, hd - 0.05, leg_h - 0.014), (W - 0.16, 0.022, 0.022), col, pal["black_metal"])

    # 2. Carcaça em madeira freijó
    sc.add_box("Cab_Bottom", (0.0, 0.0, leg_h + t * 0.5), (W, D, t), col, pal["wood"])
    sc.add_box("Cab_Top", (0.0, -0.004, H - t * 0.5), (W + 0.012, D + 0.010, t), col, pal["wood"])
    side_h = cab_h - 2 * t
    side_cz = leg_h + t + side_h * 0.5
    sc.add_box("Cab_Side_L", (-hw + t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    sc.add_box("Cab_Side_R", (hw - t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    # 2 divisórias internas (separam portas laterais da seção central)
    div_x = 0.34
    for d_idx, dx in enumerate((-div_x, div_x)):
        sc.add_box(f"Divider_{d_idx}", (dx, 0.0, side_cz), (0.018, D - 0.02, side_h), col, pal["wood"])
    # Prateleira central separando nicho superior aberto e 2 gavetas inferiores
    mid_z = leg_h + cab_h * 0.52
    sc.add_box("Center_Shelf", (0.0, 0.0, mid_z), (div_x * 2.0 - 0.018, D - 0.02, 0.018), col, pal["wood"])

    # Fundo em MDF com passa-fios circular central (180°)
    sc.add_box("Back_Panel", (0.0, y_back - 0.008, side_cz), (W - 2 * t, 0.008, side_h), col, pal["back_mdf"], bevel_width=0.001)
    sc.add_cylinder("Cable_Grommet", (0.0, y_back - 0.004, mid_z + 0.08), 0.028, 0.016, col, pal["black_plastic"], rotation=(math.radians(90), 0.0, 0.0))

    # 3. 2 Portas shaker nas extremidades + 2 gavetas centrais inferiores
    door_t = 0.020
    gap = 0.004
    y_door_front = y_front - door_t
    z0, z1 = leg_h + 0.004, H - t - 0.004

    # Porta esquerda e porta direita
    sc.add_shaker_door("Door_L", -hw + 0.004, -div_x - gap * 0.5, z0, z1, y_door_front, door_t, col, pal["wood"], frame_w=0.036)
    sc.add_shaker_door("Door_R", div_x + gap * 0.5, hw - 0.004, z0, z1, y_door_front, door_t, col, pal["wood"], frame_w=0.036)
    sc.add_bar_handle("H_Door_L", (-div_x - 0.024, y_door_front, side_cz), 0.14, "V", col, pal["black_metal"])
    sc.add_bar_handle("H_Door_R", (div_x + 0.024, y_door_front, side_cz), 0.14, "V", col, pal["black_metal"])

    # 2 Gavetas centrais lado a lado abaixo do nicho aberto
    gw = div_x - gap * 1.5
    gh = (mid_z - 0.009) - z0
    for g_idx, side in enumerate((-1.0, 1.0)):
        gcx = side * (gw * 0.5 + gap * 0.5)
        sc.add_box(f"Drawer_{g_idx}", (gcx, y_door_front + door_t * 0.5, z0 + gh * 0.5), (gw, door_t, gh), col, pal["wood"])
        sc.add_bar_handle(f"H_Drawer_{g_idx}", (gcx, y_door_front, z0 + gh * 0.5), 0.14, "H", col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Rack_TV")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "rack_tv", elevation_deg=18.0)


if __name__ == "__main__":
    main()
