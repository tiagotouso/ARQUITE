"""
06 — Balcão Auxiliar de Cozinha (1.20m x 0.58m x 0.88m)
Gabinete em madeira freijó com 2 portas shaker + 3 gavetas externas, puxadores
preto fosco, pés com sapatas, tampo em granito escuro com frontão traseiro e
traseira com MDF + perfil H.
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
    W, D, H = 1.20, 0.58, 0.88
    foot_h = 0.10
    top_t = 0.032
    cab_h = H - foot_h - top_t
    t = 0.022
    y_front = -D * 0.5
    y_back = D * 0.5

    # 1. Pés + rodapé
    for ix, fx in enumerate((-W * 0.5 + 0.08, 0.0, W * 0.5 - 0.08)):
        for iy, fy in enumerate((-D * 0.5 + 0.07, D * 0.5 - 0.07)):
            kc.add_cylinder(f"Foot_Pad_{ix}_{iy}", (fx, fy, 0.004), 0.018, 0.008, col, pal["rubber"])
            kc.add_box(f"Foot_{ix}_{iy}", (fx, fy, 0.008 + (foot_h - 0.008) * 0.5), (0.04, 0.04, foot_h - 0.008), col, pal["black_metal"], bevel_width=0.002)
    kc.add_box("Plinth_Front", (0.0, y_front + 0.055, foot_h - 0.045), (W - 0.14, 0.02, 0.09), col, pal["wood"])

    # 2. Carcaça
    kc.add_box("Cab_Bottom", (0.0, 0.0, foot_h + t * 0.5), (W, D, t), col, pal["wood"])
    side_h = cab_h - t
    side_cz = foot_h + t + side_h * 0.5
    kc.add_box("Cab_Side_L", (-W * 0.5 + t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    kc.add_box("Cab_Side_R", (W * 0.5 - t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    kc.add_box("Cab_Back", (0.0, y_back - 0.008, side_cz), (W - 2 * t, 0.008, side_h), col, pal["back_mdf"], bevel_width=0.001)
    kc.add_box("Cab_Back_H", (0.0, y_back - 0.004, side_cz), (0.018, 0.010, side_h), col, pal["wood"])

    # 3. 2 Portas à esquerda + 3 Gavetas à direita
    door_t = 0.020
    gap = 0.004
    y_door_front = y_front - door_t
    z0, z1 = foot_h + 0.004, foot_h + cab_h - 0.004

    x_l, x_r = -W * 0.5 + 0.004, W * 0.5 - 0.004
    mod_w = (x_r - x_l - 2 * gap) / 3.0
    cols = [(x_l + i * (mod_w + gap), x_l + i * (mod_w + gap) + mod_w) for i in range(3)]

    for i in range(2):
        kc.add_shaker_door(f"Door_{i}", cols[i][0], cols[i][1], z0, z1, y_door_front, door_t, col, pal["wood"], frame_w=0.038)
    hz = z1 - 0.14
    kc.add_bar_handle("H_Door_0", (cols[0][1] - 0.022, y_door_front, hz), 0.18, "V", col, pal["black_metal"])
    kc.add_bar_handle("H_Door_1", (cols[1][0] + 0.022, y_door_front, hz), 0.18, "V", col, pal["black_metal"])

    dh = (z1 - z0 - 2 * gap) / 3.0
    gx0, gx1 = cols[2]
    gcx = (gx0 + gx1) * 0.5
    for g in range(3):
        gz0 = z0 + g * (dh + gap)
        gz1 = gz0 + dh
        kc.add_box(f"Drawer_{g}", (gcx, y_door_front + door_t * 0.5, (gz0 + gz1) * 0.5), (gx1 - gx0, door_t, dh), col, pal["wood"])
        kc.add_bar_handle(f"H_Drawer_{g}", (gcx, y_door_front, (gz0 + gz1) * 0.5), 0.18, "H", col, pal["black_metal"])

    # 4. Tampo em granito + frontão
    top_w = W + 0.024
    top_d = D + 0.036
    kc.add_box("Counter_Top", (0.0, -0.010, H - top_t * 0.5), (top_w, top_d, top_t), col, pal["granite"], bevel_width=0.003)
    kc.add_box("Backsplash", (0.0, top_d * 0.5 - 0.022, H + 0.045), (top_w, 0.022, 0.09), col, pal["granite"], bevel_width=0.002)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Balcao_Auxiliar")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "balcao_auxiliar", elevation_deg=18.0)


if __name__ == "__main__":
    main()
