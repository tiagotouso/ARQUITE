"""
02 — BMW Sedã Esportivo Série 3 (1.84m x 4.70m x 1.44m)
Sedã executivo azul metálico com a clássica grade frontal duplo-rim cromada,
faróis angel-eyes LED, silhueta 3 volumes elegante, retrovisores, lanternas em L,
escapamento duplo e 4 rodas esportivas aro 19". Frente aponta para -Y.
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
    W = 1.84
    paint = pal["paint_bmw_blue"]

    # 1. Carroceria 3 volumes elegante
    lower_profile = [
        (-2.32, 0.22),
        (-2.35, 0.58),
        (-2.22, 0.80),
        (-1.05, 0.95),
        (1.60, 0.97),
        (2.30, 0.92),
        (2.34, 0.34),
        (2.14, 0.22),
    ]
    gc.add_extruded_profile("Body_Lower", lower_profile, W, col, paint, bevel_width=0.055, bevel_segments=4, taper_top_x=0.95)

    # 2. Cabine sedã 4 portas + vidros
    cabin_profile = [
        (-0.98, 0.90),
        (-0.38, 1.42),
        (0.76, 1.42),
        (1.52, 0.94),
    ]
    gc.add_extruded_profile("Cabin_Main", cabin_profile, W * 0.82, col, paint, bevel_width=0.038, bevel_segments=3, taper_top_x=0.82)

    glass_profile = [
        (-1.01, 0.94),
        (-0.43, 1.39),
        (0.80, 1.39),
        (1.55, 0.96),
    ]
    gc.add_extruded_profile("Cabin_Glass", glass_profile, W * 0.835, col, pal["car_glass"], bevel_width=0.015, bevel_segments=2, taper_top_x=0.82)

    # Antena barbatana de tubarão no teto
    gc.add_box("Shark_Fin", (0.0, 0.62, 1.45), (0.035, 0.14, 0.065), col, paint, bevel_width=0.010)

    # 3. Grade frontal icônica Duplo-Rim (Kidney Grille) com moldura cromada
    for side in (-1.0, 1.0):
        gc.add_box(f"Kidney_Chrome_{side}", (side * 0.18, -2.355, 0.66), (0.30, 0.04, 0.22), col, pal["chrome"], bevel_width=0.014)
        gc.add_box(f"Kidney_Inner_{side}", (side * 0.18, -2.365, 0.66), (0.25, 0.03, 0.17), col, pal["black_plastic"], bevel_width=0.008)
        # Farol LED moderno
        gc.add_box(f"Headlight_{side}", (side * 0.66, -2.345, 0.69), (0.34, 0.05, 0.11), col, pal["headlight"], bevel_width=0.008)
        gc.add_box(f"Side_Mirror_{side}", (side * (W * 0.50), -0.62, 1.05), (0.18, 0.10, 0.08), col, paint, bevel_width=0.018)
        # Maçanetas laterais
        gc.add_box(f"Door_Handle_F_{side}", (side * (W * 0.495), -0.10, 0.82), (0.03, 0.16, 0.032), col, paint, bevel_width=0.006)
        gc.add_box(f"Door_Handle_R_{side}", (side * (W * 0.495), 0.72, 0.84), (0.03, 0.16, 0.032), col, paint, bevel_width=0.006)

    gc.add_box("Front_Intake", (0.0, -2.35, 0.36), (1.38, 0.06, 0.18), col, pal["black_plastic"], bevel_width=0.010)
    gc.add_box("Front_Plate", (0.0, -2.365, 0.42), (0.40, 0.012, 0.12), col, pal["plate_white"], bevel_width=0.002)

    # 4. Traseira (+Y): lanternas vermelhas, placa, difusor e escapamento duplo
    for side in (-1.0, 1.0):
        gc.add_box(f"Taillight_{side}", (side * 0.62, 2.33, 0.80), (0.42, 0.04, 0.12), col, pal["taillight"], bevel_width=0.008)
        gc.add_cylinder(f"Exhaust_{side}", (side * 0.54, 2.35, 0.28), 0.046, 0.14, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))
    gc.add_box("Rear_Diffuser", (0.0, 2.32, 0.28), (1.46, 0.08, 0.16), col, pal["black_plastic"], bevel_width=0.008)
    gc.add_box("Rear_Plate", (0.0, 2.345, 0.60), (0.40, 0.012, 0.13), col, pal["plate_white"], bevel_width=0.002)

    # 5. 4 Rodas liga leve prata aro 19"
    wheel_r = 0.345
    for s_idx, side in enumerate((-1.0, 1.0)):
        for a_idx, wy in enumerate((-1.42, 1.40)):
            gc.add_wheel(
                f"Wheel_{s_idx}_{a_idx}",
                (side * (W * 0.47), wy, wheel_r),
                radius=wheel_r,
                width=0.25,
                col=col,
                pal=pal,
                side_sign=side,
                rim_mat_key="alloy",
                spokes=6,
            )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("BMW_Seda")
    pal = gc.build_garagem_palette()
    build(col, pal)
    gc.render_garagem_asset(col, SCRIPT_DIR, "bmw", elevation_deg=15.0)


if __name__ == "__main__":
    main()
