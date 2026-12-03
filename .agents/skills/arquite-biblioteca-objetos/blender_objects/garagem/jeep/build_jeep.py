"""
04 — Jeep 4x4 Off-Road Verde-Oliva (1.88m x 4.42m x 1.84m)
Clássico jipe 4x4 com frente reta e grade de 7 fendas verticais, faróis redondos LED,
para-lamas pretos salientes, para-choques reforçados, capota rígida preta fosca,
pneus lameiros grandes e estepe completo montado na tampa traseira. Frente em -Y.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GARAGEM_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if GARAGEM_DIR not in sys.path:
    sys.path.insert(0, GARAGEM_DIR)

import garagem_common as gc  # noqa: E402
from garagem_common import sr  # noqa: E402


def build(col, pal) -> None:
    W = 1.76
    paint = pal["paint_jeep_olive"]

    # 1. Corpo principal quadrado do Jeep (capô reto + laterais retas)
    gc.add_box("Jeep_Hood", (0.0, -1.32, 0.94), (W - 0.16, 1.42, 0.48), col, paint, bevel_width=0.035)
    gc.add_box("Jeep_Tub", (0.0, 0.52, 0.82), (W, 2.38, 0.72), col, paint, bevel_width=0.030)

    # 2. Capota rígida preta (Hardtop) + para-brisa quase vertical + vidros
    gc.add_box("Hardtop_Roof", (0.0, 0.56, 1.48), (W - 0.06, 2.26, 0.66), col, pal["black_plastic"], bevel_width=0.032)
    # Vidros laterais e traseiro da capota
    gc.add_box("Side_Windows", (0.0, 0.58, 1.48), (W - 0.03, 1.88, 0.42), col, pal["car_glass"], bevel_width=0.008)
    # Moldura do para-brisa verde-oliva + vidro dianteiro
    gc.add_box("Windshield_Frame", (0.0, -0.62, 1.46), (W - 0.06, 0.09, 0.64), col, paint, bevel_width=0.020, rotation=(math.radians(-14), 0.0, 0.0))
    gc.add_box("Windshield_Glass", (0.0, -0.65, 1.46), (W - 0.24, 0.04, 0.48), col, pal["car_glass"], bevel_width=0.006, rotation=(math.radians(-14), 0.0, 0.0))

    # 3. Grade frontal clássica de 7 fendas verticais + 2 faróis redondos LED (-Y)
    y_grille = -2.04
    gc.add_box("Front_Grille_Face", (0.0, y_grille, 0.92), (W - 0.14, 0.08, 0.48), col, paint, bevel_width=0.018)
    for slot in range(7):
        sx = -0.42 + slot * 0.14
        gc.add_box(f"Grille_Slot_{slot}", (sx, y_grille - 0.042, 0.92), (0.075, 0.02, 0.34), col, pal["black_plastic"], bevel_width=0.008)
    for side in (-1.0, 1.0):
        # Farol redondo clássico
        gc.add_cylinder(f"Headlight_Ring_{side}", (side * 0.64, y_grille - 0.03, 0.96), 0.105, 0.05, col, pal["black_metal"], rotation=(math.radians(90), 0.0, 0.0))
        gc.add_cylinder(f"Headlight_LED_{side}", (side * 0.64, y_grille - 0.052, 0.96), 0.088, 0.02, col, pal["headlight"], rotation=(math.radians(90), 0.0, 0.0))
        # Retrovisor quadrado off-road
        gc.add_box(f"Mirror_{side}", (side * (W * 0.56), -0.58, 1.24), (0.14, 0.08, 0.16), col, pal["black_plastic"], bevel_width=0.012)
        # Estribo lateral reforçado
        gc.add_box(f"Rock_Slider_{side}", (side * (W * 0.53), 0.0, 0.44), (0.16, 1.68, 0.06), col, pal["black_metal"], bevel_width=0.008)
        # Para-lamas salientes pretos (dianteiro e traseiro)
        gc.add_box(f"Fender_F_{side}", (side * (W * 0.52), -1.36, 0.94), (0.28, 0.96, 0.09), col, pal["black_plastic"], bevel_width=0.016)
        gc.add_box(f"Fender_R_{side}", (side * (W * 0.52), 1.18, 0.94), (0.28, 0.96, 0.09), col, pal["black_plastic"], bevel_width=0.016)

    # Para-choques off-road dianteiro (com quebra-mato) e traseiro
    gc.add_box("Front_Bumper", (0.0, -2.14, 0.52), (W + 0.16, 0.22, 0.18), col, pal["black_metal"], bevel_width=0.018)
    gc.add_box("Rear_Bumper", (0.0, 1.76, 0.52), (W + 0.12, 0.18, 0.18), col, pal["black_metal"], bevel_width=0.018)

    # 4. Lanternas quadradas traseiras + ESTEPE COMPLETO na tampa traseira (+Y, 180°)
    for side in (-1.0, 1.0):
        gc.add_box(f"Taillight_{side}", (side * 0.76, 1.73, 0.88), (0.14, 0.08, 0.22), col, pal["taillight"], bevel_width=0.010)
    # Estepe montado na vertical atrás
    spare_r = 0.42
    gc.add_cylinder("Spare_Tire", (0.0, 1.88, 1.02), spare_r, 0.28, col, pal["tire"], rotation=(math.radians(90), 0.0, 0.0), vertices=40, bevel_width=0.04)
    gc.add_cylinder("Spare_Rim", (0.0, 1.90, 1.02), spare_r * 0.64, 0.26, col, pal["dark_alloy"], rotation=(math.radians(90), 0.0, 0.0), vertices=36, bevel_width=0.006)

    # 5. 4 Rodas grandes off-road (raio 0.43m)
    wheel_r = 0.43
    for s_idx, side in enumerate((-1.0, 1.0)):
        for a_idx, wy in enumerate((-1.36, 1.18)):
            gc.add_wheel(
                f"Wheel_{s_idx}_{a_idx}",
                (side * (W * 0.51), wy, wheel_r),
                radius=wheel_r,
                width=0.30,
                col=col,
                pal=pal,
                side_sign=side,
                rim_mat_key="dark_alloy",
                spokes=5,
            )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Jeep_4x4")
    pal = gc.build_garagem_palette()
    build(col, pal)
    gc.render_garagem_asset(col, SCRIPT_DIR, "jeep", elevation_deg=16.0)


if __name__ == "__main__":
    main()
