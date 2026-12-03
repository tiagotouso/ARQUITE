"""
09 — Estante / Livreiro Industrial em Madeira e Metal (0.90m x 0.36m x 1.95m)
Estrutura lateral em metal preto fosco com travamento em X traseiro, gabinete
inferior fechado em madeira freijó (2 portas shaker) e 4 prateleiras abertas.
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
    W, D, H = 0.90, 0.36, 1.95
    hw, hd = W * 0.5, D * 0.5
    tube = 0.024
    leg_h = 0.14
    cab_z0 = leg_h
    cab_z1 = 0.68

    # 1. 4 Colunas verticais metálicas em preto fosco + travessas laterais + sapatas
    for ix, sx in enumerate((-1.0, 1.0)):
        for iy, sy in enumerate((-1.0, 1.0)):
            px, py = sx * (hw - tube * 0.5), sy * (hd - tube * 0.5)
            sc.add_box(f"Post_{ix}_{iy}", (px, py, H * 0.5 + 0.005), (tube, tube, H), col, pal["black_metal"], bevel_width=0.002)
            sc.add_cylinder(f"Pad_{ix}_{iy}", (px, py, 0.004), 0.014, 0.008, col, pal["rubber"])

    # 2. Gabinete inferior fechado em madeira freijó (2 portas shaker)
    inner_w = W - 2 * tube
    cab_h = cab_z1 - cab_z0
    cab_cz = (cab_z0 + cab_z1) * 0.5
    sc.add_box("Cab_Bottom", (0.0, 0.0, cab_z0 + 0.011), (inner_w, D - 0.01, 0.022), col, pal["wood"])
    sc.add_box("Cab_Top", (0.0, 0.0, cab_z1 - 0.011), (inner_w, D - 0.01, 0.022), col, pal["wood"])
    sc.add_box("Cab_Side_L", (-inner_w * 0.5 + 0.010, 0.0, cab_cz), (0.020, D - 0.01, cab_h - 0.044), col, pal["wood"])
    sc.add_box("Cab_Side_R", (inner_w * 0.5 - 0.010, 0.0, cab_cz), (0.020, D - 0.01, cab_h - 0.044), col, pal["wood"])
    sc.add_box("Cab_Back", (0.0, hd - 0.012, cab_cz), (inner_w - 0.04, 0.008, cab_h - 0.044), col, pal["back_mdf"], bevel_width=0.001)

    gap = 0.004
    pw = (inner_w - 0.008 - gap) * 0.5
    y_door_front = -hd - 0.006
    sc.add_shaker_door("Door_L", -inner_w * 0.5 + 0.004, -gap * 0.5, cab_z0 + 0.004, cab_z1 - 0.004, y_door_front, 0.018, col, pal["wood"], frame_w=0.036)
    sc.add_shaker_door("Door_R", gap * 0.5, inner_w * 0.5 - 0.004, cab_z0 + 0.004, cab_z1 - 0.004, y_door_front, 0.018, col, pal["wood"], frame_w=0.036)
    sc.add_bar_handle("H_L", (-0.024, y_door_front, cab_z1 - 0.12), 0.14, "V", col, pal["black_metal"])
    sc.add_bar_handle("H_R", (0.024, y_door_front, cab_z1 - 0.12), 0.14, "V", col, pal["black_metal"])

    # 3. 4 Prateleiras abertas em madeira freijó + travessas laterais de apoio
    shelf_zs = (1.00, 1.32, 1.64, H - 0.018)
    for idx, sz in enumerate(shelf_zs):
        sc.add_box(f"Shelf_{idx}", (0.0, 0.0, sz), (inner_w, D - 0.01, 0.024), col, pal["wood"], bevel_width=0.003)
        for sx in (-hw + tube * 0.5, hw - tube * 0.5):
            sc.add_box(f"Side_Bar_{idx}_{sx:.2f}", (sx, 0.0, sz - 0.018), (tube * 0.8, D - 2 * tube, 0.016), col, pal["black_metal"])

    # 4. Travamento traseiro em X metálico (180°)
    x_len = math.hypot(W - 0.06, (H - cab_z1) - 0.08)
    ang = math.atan2((H - cab_z1) - 0.08, W - 0.06)
    z_mid = (cab_z1 + H) * 0.5
    for s_idx, sign in enumerate((-1.0, 1.0)):
        sc.add_box(
            f"Back_X_Brace_{s_idx}",
            (0.0, hd - tube * 0.5, z_mid),
            (x_len, 0.008, 0.016),
            col,
            pal["black_metal"],
            bevel_width=0.001,
            rotation=(0.0, sign * ang, 0.0),
        )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Estante_Livreiro")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "estante_livreiro", elevation_deg=14.0)


if __name__ == "__main__":
    main()
