"""
20 — Freezer Vertical Frost-Free Inox (0.62m x 0.66m x 1.72m)
Gabinete alto em inox escovado, 1 porta inteiriça com puxador vertical tubular longo,
painel digital superior com display LED ciano, borracha de vedação, dobradiça superior,
pés niveladores e grade condensadora traseira com compressor.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COZINHA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if COZINHA_DIR not in sys.path:
    sys.path.insert(0, COZINHA_DIR)

import kitchen_common as kc  # noqa: E402
from kitchen_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, D, H = 0.62, 0.66, 1.72
    foot_h = 0.032
    door_t = 0.060
    gasket_t = 0.012
    body_d = D - door_t - gasket_t
    body_h = H - foot_h

    y_front_door = -D * 0.5
    y_gasket = y_front_door + door_t
    y_body_front = y_gasket + gasket_t
    y_body_center = y_body_front + body_d * 0.5
    y_back = D * 0.5

    # 1. Pés niveladores + rodapé ventilado
    for ix, fx in enumerate((-W * 0.5 + 0.06, W * 0.5 - 0.06)):
        for iy, fy in enumerate((-D * 0.5 + 0.07, D * 0.5 - 0.07)):
            kc.add_cylinder(f"Foot_{ix}_{iy}", (fx, fy, foot_h * 0.5), 0.020, foot_h, col, pal["rubber"])
    kc.add_box("Kick_Grille", (0.0, y_body_front + 0.02, foot_h * 0.55), (W - 0.04, 0.03, foot_h * 0.85), col, pal["black_plastic"], bevel_width=0.002)

    # 2. Gabinete principal + borracha + porta inteiriça em inox escovado
    kc.add_box("Freezer_Cabinet", (0.0, y_body_center, foot_h + body_h * 0.5), (W, body_d, body_h), col, pal["gray_plastic"], bevel_width=0.008)
    kc.add_box("Door_Gasket", (0.0, y_gasket + gasket_t * 0.5, foot_h + body_h * 0.5), (W - 0.022, gasket_t + 0.004, body_h - 0.022), col, pal["rubber"], bevel_width=0.002)
    kc.add_box("Door_Main", (0.0, y_front_door + door_t * 0.5, foot_h + body_h * 0.5), (W - 0.004, door_t, body_h - 0.008), col, pal["inox"], bevel_width=0.010, bevel_segments=4)

    # 3. Puxador tubular vertical longo (lado esquerdo da porta)
    kc.add_bar_handle("Door_Handle", (-W * 0.5 + 0.055, y_front_door, H * 0.58), 0.62, "V", col, pal["black_metal"], standoff=0.038)

    # 4. Painel digital superior com display LED de temperatura
    kc.add_box("Digital_Panel", (0.0, y_front_door - 0.002, H - 0.16), (0.16, 0.006, 0.12), col, pal["dark_glass"], bevel_width=0.002)
    kc.add_box("Temp_LED", (0.0, y_front_door - 0.0055, H - 0.145), (0.085, 0.002, 0.028), col, pal["led_cyan"], bevel_width=0.0)
    # 3 botões touch discretos abaixo do LED
    for b_idx in range(3):
        kc.add_cylinder(f"Panel_Btn_{b_idx}", (-0.04 + b_idx * 0.04, y_front_door - 0.0055, H - 0.19), 0.008, 0.003, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))

    # 5. Dobradiça superior direita
    kc.add_box("Top_Hinge", (W * 0.5 - 0.052, y_front_door + 0.048, H + 0.008), (0.072, 0.088, 0.020), col, pal["black_plastic"], bevel_width=0.004)

    # 6. Traseira realista (180°): grade condensadora + compartimento do compressor
    for idx in range(15):
        gz = 0.46 + idx * 0.072
        kc.add_cylinder(f"Condenser_Tube_{idx}", (0.0, y_back + 0.015, gz), 0.004, W - 0.12, col, pal["black_metal"], rotation=(0.0, math.radians(90), 0.0), vertices=12)
    for s_idx, sx in enumerate((-W * 0.5 + 0.09, W * 0.5 - 0.09)):
        kc.add_cylinder(f"Condenser_Rail_{s_idx}", (sx, y_back + 0.011, 0.96), 0.005, 1.06, col, pal["black_metal"], vertices=12)
    kc.add_box("Compressor_Bay", (0.0, y_back - 0.002, 0.21), (W - 0.08, 0.018, 0.28), col, pal["black_metal"], bevel_width=0.002)
    kc.add_cylinder("Compressor_Unit", (-0.08, y_back - 0.03, 0.17), 0.082, 0.17, col, pal["cast_iron"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Freezer_Vertical")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "freezer_vertical", elevation_deg=14.0)


if __name__ == "__main__":
    main()
