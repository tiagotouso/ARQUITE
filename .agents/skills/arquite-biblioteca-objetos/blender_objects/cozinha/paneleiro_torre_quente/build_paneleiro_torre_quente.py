"""
08 — Torre Quente / Paneleiro em Madeira (0.70m x 0.60m x 2.20m)
Armário vertical alto com 2 gavetões inferiores, 2 nichos centrais abertos
(forno de embutir + micro-ondas), 2 portas superiores shaker, pés com sapatas
e traseira com recorte/grade de ventilação térmica.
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
    W, D, H = 0.70, 0.60, 2.20
    foot_h = 0.10
    t = 0.022
    y_front = -D * 0.5
    y_back = D * 0.5

    # 1. 4 Pés + rodapé recuado
    for ix, fx in enumerate((-W * 0.5 + 0.07, W * 0.5 - 0.07)):
        for iy, fy in enumerate((-D * 0.5 + 0.07, D * 0.5 - 0.07)):
            kc.add_cylinder(f"Foot_Pad_{ix}_{iy}", (fx, fy, 0.004), 0.020, 0.008, col, pal["rubber"])
            kc.add_box(f"Foot_{ix}_{iy}", (fx, fy, 0.008 + (foot_h - 0.008) * 0.5), (0.044, 0.044, foot_h - 0.008), col, pal["black_metal"], bevel_width=0.002)
    kc.add_box("Plinth_Front", (0.0, y_front + 0.05, foot_h - 0.045), (W - 0.12, 0.02, 0.09), col, pal["wood"])

    # 2. Carcaça vertical
    body_h = H - foot_h
    side_h = body_h - 2 * t
    side_cz = foot_h + t + side_h * 0.5
    kc.add_box("Cab_Bottom", (0.0, 0.0, foot_h + t * 0.5), (W, D, t), col, pal["wood"])
    kc.add_box("Cab_Top", (0.0, -0.005, H - t * 0.5), (W + 0.014, D + 0.012, t), col, pal["wood"])
    kc.add_box("Cab_Side_L", (-W * 0.5 + t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    kc.add_box("Cab_Side_R", (W * 0.5 - t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])

    # Prateleiras estruturais dos 2 nichos centrais (forno: 0.70..1.28, micro: 1.28..1.66)
    z_s1, z_s2, z_s3 = 0.70, 1.28, 1.66
    for idx, sz in enumerate((z_s1, z_s2, z_s3)):
        kc.add_box(f"Shelf_{idx}", (0.0, 0.0, sz), (W - 2 * t, D - 0.012, t), col, pal["wood"])

    # Fundo traseiro com abertura/grade de ventilação na área dos nichos
    kc.add_box("Back_Lower", (0.0, y_back - 0.008, (foot_h + z_s1) * 0.5), (W - 2 * t, 0.008, z_s1 - foot_h), col, pal["back_mdf"], bevel_width=0.001)
    kc.add_box("Back_Upper", (0.0, y_back - 0.008, (z_s3 + H - t) * 0.5), (W - 2 * t, 0.008, (H - t) - z_s3), col, pal["back_mdf"], bevel_width=0.001)
    # Travessas ventiladas atrás dos nichos quentes
    for v_idx, vz in enumerate((0.88, 1.08, 1.47)):
        kc.add_box(f"Back_Vent_Bar_{v_idx}", (0.0, y_back - 0.006, vz), (W - 2 * t, 0.012, 0.05), col, pal["wood"])

    # 3. 2 Gavetões inferiores (entre foot_h e z_s1)
    door_t = 0.020
    gap = 0.004
    y_door_front = y_front - door_t
    z_d0, z_d1 = foot_h + 0.004, z_s1 - t * 0.5 - 0.002
    dh = (z_d1 - z_d0 - gap) * 0.5
    for g in range(2):
        gz0 = z_d0 + g * (dh + gap)
        gz1 = gz0 + dh
        kc.add_box(f"Drawer_{g}", (0.0, y_door_front + door_t * 0.5, (gz0 + gz1) * 0.5), (W - 0.008, door_t, dh), col, pal["wood"])
        kc.add_bar_handle(f"H_Drawer_{g}", (0.0, y_door_front, (gz0 + gz1) * 0.5), 0.24, "H", col, pal["black_metal"])

    # 4. 2 Portas superiores shaker (acima de z_s3)
    z_u0, z_u1 = z_s3 + t * 0.5 + 0.002, H - t - 0.004
    pw = (W - 0.008 - gap) * 0.5
    x_l = -W * 0.5 + 0.004
    kc.add_shaker_door("Upper_Door_L", x_l, x_l + pw, z_u0, z_u1, y_door_front, door_t, col, pal["wood"], frame_w=0.036)
    kc.add_shaker_door("Upper_Door_R", x_l + pw + gap, x_l + 2 * pw + gap, z_u0, z_u1, y_door_front, door_t, col, pal["wood"], frame_w=0.036)
    kc.add_bar_handle("H_Upper_L", (x_l + pw - 0.020, y_door_front, z_u0 + 0.11), 0.16, "V", col, pal["black_metal"])
    kc.add_bar_handle("H_Upper_R", (x_l + pw + gap + 0.020, y_door_front, z_u0 + 0.11), 0.16, "V", col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Paneleiro_Torre_Quente")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "paneleiro_torre_quente", elevation_deg=14.0)


if __name__ == "__main__":
    main()
