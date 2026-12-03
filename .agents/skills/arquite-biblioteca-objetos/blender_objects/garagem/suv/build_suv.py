"""
03 — SUV Urbano Moderno Prata Metálico (1.92m x 4.65m x 1.72m)
Carroceria alta robusta com molduras pretas nas caixas de roda, barras de rack no teto,
grade hexagonal com detalhes cromados, faróis LED, barra luminosa traseira e rodas aro 19".
Frente aponta para -Y.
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
    W = 1.92
    paint = pal["paint_suv_silver"]

    # 1. Carroceria inferior alta de SUV
    lower_profile = [
        (-2.30, 0.30),
        (-2.32, 0.78),
        (-2.18, 1.04),
        (-1.02, 1.12),
        (2.22, 1.14),
        (2.32, 0.88),
        (2.30, 0.36),
        (2.10, 0.28),
    ]
    gc.add_extruded_profile("Body_Lower", lower_profile, W, col, paint, bevel_width=0.06, bevel_segments=4, taper_top_x=0.95)

    # 2. Cabine longa de SUV + área envidraçada panorâmica
    cabin_profile = [
        (-0.96, 1.06),
        (-0.34, 1.68),
        (1.62, 1.66),
        (2.22, 1.10),
    ]
    gc.add_extruded_profile("Cabin_Main", cabin_profile, W * 0.86, col, paint, bevel_width=0.045, bevel_segments=3, taper_top_x=0.86)

    glass_profile = [
        (-0.99, 1.10),
        (-0.39, 1.64),
        (1.66, 1.62),
        (2.25, 1.12),
    ]
    gc.add_extruded_profile("Cabin_Glass", glass_profile, W * 0.875, col, pal["car_glass"], bevel_width=0.015, bevel_segments=2, taper_top_x=0.86)

    # 3. Rack de teto (2 longarinas em alumínio) + antena barbatana
    for side in (-1.0, 1.0):
        gc.add_box(f"Roof_Rail_{side}", (side * 0.62, 0.64, 1.71), (0.045, 1.85, 0.045), col, pal["alloy"], bevel_width=0.010)
        # Moldura preta inferior lateral (estribos/cladding de SUV)
        gc.add_box(f"Side_Cladding_{side}", (side * (W * 0.495), 0.0, 0.36), (0.04, 1.72, 0.14), col, pal["black_plastic"], bevel_width=0.008)
        gc.add_box(f"Side_Mirror_{side}", (side * (W * 0.51), -0.60, 1.24), (0.20, 0.12, 0.10), col, paint, bevel_width=0.020)

    # 4. Frente (-Y): grade ampla, protetor inferior prata e faróis LED
    gc.add_box("Front_Grille", (0.0, -2.32, 0.80), (1.16, 0.06, 0.34), col, pal["black_plastic"], bevel_width=0.014)
    gc.add_box("Front_Skid", (0.0, -2.32, 0.34), (1.28, 0.08, 0.14), col, pal["alloy"], bevel_width=0.010)
    for side in (-1.0, 1.0):
        gc.add_box(f"Headlight_{side}", (side * 0.72, -2.31, 0.90), (0.30, 0.05, 0.11), col, pal["headlight"], bevel_width=0.008)
        gc.add_box(f"Foglight_{side}", (side * 0.74, -2.32, 0.48), (0.16, 0.04, 0.10), col, pal["headlight"], bevel_width=0.006)

    # 5. Traseira (+Y): barra de lanterna LED contínua + protetor inferior + escapamentos
    gc.add_box("Rear_Lightbar", (0.0, 2.31, 1.04), (1.68, 0.04, 0.10), col, pal["taillight"], bevel_width=0.008)
    gc.add_box("Rear_Skid", (0.0, 2.31, 0.36), (1.36, 0.08, 0.16), col, pal["alloy"], bevel_width=0.010)
    gc.add_box("Rear_Plate", (0.0, 2.325, 0.72), (0.40, 0.012, 0.13), col, pal["plate_white"], bevel_width=0.002)
    for side in (-1.0, 1.0):
        gc.add_cylinder(f"Exhaust_{side}", (side * 0.56, 2.33, 0.35), 0.045, 0.12, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))

    # 6. 4 Rodas grandes de SUV (raio 0.39m)
    wheel_r = 0.39
    for s_idx, side in enumerate((-1.0, 1.0)):
        for a_idx, wy in enumerate((-1.42, 1.40)):
            gc.add_wheel(
                f"Wheel_{s_idx}_{a_idx}",
                (side * (W * 0.47), wy, wheel_r),
                radius=wheel_r,
                width=0.27,
                col=col,
                pal=pal,
                side_sign=side,
                rim_mat_key="alloy",
                spokes=5,
            )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("SUV_Moderno")
    pal = gc.build_garagem_palette()
    build(col, pal)
    gc.render_garagem_asset(col, SCRIPT_DIR, "suv", elevation_deg=16.0)


if __name__ == "__main__":
    main()
