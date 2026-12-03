"""
01 — Chevrolet Camaro Esportivo (1.90m x 4.72m x 1.34m)
Muscle car amarelo metálico com faixas pretas de corrida duplas, capô musculoso,
grade frontal agressiva com faróis afilados LED, cabine cupê baixa, aerofólio
traseiro, escapamento duplo cromado e 4 rodas esportivas aro 20" com pinças vermelhas.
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
    W = 1.90
    paint = pal["paint_yellow"]

    # 1. Carroceria inferior esportiva (silhueta lateral Y, Z — frente em -Y)
    lower_profile = [
        (-2.34, 0.22),  # splitter dianteiro
        (-2.36, 0.56),  # ponta do nariz
        (-2.24, 0.78),  # frente do capô
        (-1.10, 0.94),  # base do para-brisa
        (1.48, 0.96),   # ombro traseiro musculoso
        (2.30, 0.90),   # tampa do porta-malas
        (2.34, 0.34),   # para-choque traseiro
        (2.15, 0.22),   # difusor
    ]
    gc.add_extruded_profile("Body_Lower", lower_profile, W, col, paint, bevel_width=0.055, bevel_segments=4, taper_top_x=0.94)

    # 2. Cabine cupê baixa (estreitada no topo)
    cabin_profile = [
        (-1.02, 0.88),
        (-0.32, 1.34),  # topo do para-brisa
        (0.72, 1.33),   # teto cupê
        (1.62, 0.90),   # vidro traseiro fastback
    ]
    gc.add_extruded_profile("Cabin_Main", cabin_profile, W * 0.80, col, paint, bevel_width=0.040, bevel_segments=3, taper_top_x=0.80)

    # Vidros (para-brisa, vidro traseiro e janelas laterais em vidro escuro reflexivo)
    glass_profile = [
        (-1.05, 0.92),
        (-0.37, 1.31),
        (0.75, 1.30),
        (1.65, 0.93),
    ]
    gc.add_extruded_profile("Cabin_Glass", glass_profile, W * 0.815, col, pal["car_glass"], bevel_width=0.015, bevel_segments=2, taper_top_x=0.80)

    # 3. Duas faixas pretas clássicas de corrida (capô + teto + porta-malas)
    for s_idx, sx in enumerate((-0.24, 0.24)):
        gc.add_box(f"Stripe_Hood_{s_idx}", (sx, -1.68, 0.865), (0.30, 1.12, 0.012), col, pal["black_metal"], bevel_width=0.002, rotation=(math.radians(7.5), 0.0, 0.0))
        gc.add_box(f"Stripe_Roof_{s_idx}", (sx, 0.20, 1.338), (0.28, 0.96, 0.012), col, pal["black_metal"], bevel_width=0.002)
        gc.add_box(f"Stripe_Trunk_{s_idx}", (sx, 1.94, 0.935), (0.28, 0.62, 0.012), col, pal["black_metal"], bevel_width=0.002, rotation=(math.radians(-4), 0.0, 0.0))

    # 4. Frente agressiva (-Y): grade superior, grade inferior, splitter e faróis LED
    gc.add_box("Front_Upper_Grille", (0.0, -2.35, 0.68), (1.30, 0.06, 0.14), col, pal["black_plastic"], bevel_width=0.008)
    gc.add_box("Front_Lower_Grille", (0.0, -2.35, 0.36), (1.42, 0.08, 0.20), col, pal["black_plastic"], bevel_width=0.010)
    gc.add_box("Front_Splitter", (0.0, -2.37, 0.22), (W - 0.04, 0.16, 0.032), col, pal["black_metal"], bevel_width=0.006)
    for side in (-1.0, 1.0):
        gc.add_box(f"Headlight_{side}", (side * 0.72, -2.35, 0.69), (0.28, 0.05, 0.095), col, pal["headlight"], bevel_width=0.006)
        gc.add_box(f"Side_Mirror_{side}", (side * (W * 0.50), -0.68, 1.02), (0.18, 0.10, 0.08), col, paint, bevel_width=0.018)

    # 5. Traseira (+Y): aerofólio, lanternas duplas vermelhas, difusor e escapamento duplo
    gc.add_box("Spoiler_Wing", (0.0, 2.22, 1.03), (W * 0.84, 0.16, 0.028), col, pal["black_metal"], bevel_width=0.006)
    for side in (-1.0, 1.0):
        gc.add_box(f"Spoiler_Post_{side}", (side * 0.48, 2.20, 0.97), (0.04, 0.10, 0.11), col, pal["black_metal"], bevel_width=0.004)
        gc.add_box(f"Taillight_{side}", (side * 0.64, 2.33, 0.78), (0.38, 0.04, 0.11), col, pal["taillight"], bevel_width=0.008)
        gc.add_cylinder(f"Exhaust_{side}", (side * 0.58, 2.35, 0.28), 0.052, 0.14, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))
    gc.add_box("Rear_Diffuser", (0.0, 2.32, 0.28), (1.54, 0.10, 0.18), col, pal["black_plastic"], bevel_width=0.010)
    gc.add_box("Rear_Plate", (0.0, 2.345, 0.56), (0.40, 0.012, 0.13), col, pal["plate_white"], bevel_width=0.002)

    # 6. 4 Rodas esportivas aro 20" (raio 0.36m)
    wheel_r = 0.36
    for s_idx, side in enumerate((-1.0, 1.0)):
        for a_idx, wy in enumerate((-1.42, 1.38)):
            gc.add_wheel(
                f"Wheel_{s_idx}_{a_idx}",
                (side * (W * 0.47), wy, wheel_r),
                radius=wheel_r,
                width=0.28,
                col=col,
                pal=pal,
                side_sign=side,
                rim_mat_key="dark_alloy",
                spokes=5,
            )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Camaro")
    pal = gc.build_garagem_palette()
    build(col, pal)
    gc.render_garagem_asset(col, SCRIPT_DIR, "camaro", elevation_deg=15.0)


if __name__ == "__main__":
    main()
