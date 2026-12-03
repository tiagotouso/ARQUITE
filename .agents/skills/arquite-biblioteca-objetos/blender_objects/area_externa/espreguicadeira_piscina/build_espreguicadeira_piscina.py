"""
Área Externa 03 — Espreguiçadeira de Piscina em Madeira (0.74m x 1.98m x 0.80m)
Estrutura ripada em madeira tratada, encosto reclinado com suporte traseiro,
2 rodinhas de madeira/borracha atrás, colchonete claro impermeável e almofada de cabeça.
Frente (pés) em -Y, encosto em +Y.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, L = 0.72, 1.96
    hw, hl = W * 0.5, L * 0.5
    deck_z = 0.32

    # 1. Longarinas laterais + 6 pernas (frente, meio e traseira ligada ao eixo das rodinhas)
    wheel_y = hl - 0.14
    wheel_r = 0.095
    for side in (-1.0, 1.0):
        sx = side * (hw - 0.03)
        hc.add_box(f"Rail_{side}", (sx, 0.0, deck_z), (0.045, L, 0.075), col, pal["wood"], bevel_width=0.005)
        hc.add_box(f"Front_Leg_{side}", (sx, -hl + 0.14, deck_z * 0.5), (0.045, 0.055, deck_z), col, pal["wood"])
        hc.add_box(f"Mid_Leg_{side}", (sx, 0.22, deck_z * 0.5), (0.045, 0.055, deck_z), col, pal["wood"])
        # Perna traseira conectando a longarina ao cubo/eixo da rodinha (sem flutuar)
        back_leg_h = deck_z - wheel_r + 0.02
        hc.add_box(f"Back_Leg_{side}", (sx, wheel_y, wheel_r + back_leg_h * 0.5 - 0.01), (0.045, 0.055, back_leg_h), col, pal["wood"], bevel_width=0.004)
        # Rodinha traseira encaixada no eixo metálico (base exatamente em Z=0)
        wx = sx + side * 0.042
        hc.add_cylinder(f"Wheel_{side}", (wx, wheel_y, wheel_r), wheel_r - 0.004, 0.030, col, pal["wood"], rotation=(0.0, math.radians(90), 0.0), bevel_width=0.004)
        hc.add_cylinder(f"Wheel_Tire_{side}", (wx, wheel_y, wheel_r), wheel_r, 0.020, col, pal["rubber"], rotation=(0.0, math.radians(90), 0.0))
        hc.add_cylinder(f"Wheel_Hub_{side}", (wx + side * 0.016, wheel_y, wheel_r), 0.016, 0.008, col, pal["black_metal"], rotation=(0.0, math.radians(90), 0.0))

    # Eixo metálico transversal ligando as duas pernas traseiras e as duas rodinhas
    hc.add_cylinder("Wheel_Axle", (0.0, wheel_y, wheel_r), 0.011, W + 0.06, col, pal["black_metal"], rotation=(0.0, math.radians(90), 0.0))

    # Ripas da base horizontal (-hl até +0.26)
    for i in range(11):
        sy = -hl + 0.08 + i * 0.112
        hc.add_box(f"Base_Slat_{i}", (0.0, sy, deck_z + 0.032), (W - 0.09, 0.085, 0.020), col, pal["wood"])

    # 2. Encosto reclinado a 35° (+Y) + barra de apoio traseira
    back_len = 0.72
    ang = math.radians(35.0)
    hinge_y = 0.28
    bc_y = hinge_y + math.cos(ang) * (back_len * 0.5)
    bc_z = deck_z + 0.04 + math.sin(ang) * (back_len * 0.5)
    hc.add_box("Back_Frame", (0.0, bc_y, bc_z), (W - 0.08, back_len, 0.036), col, pal["wood"], bevel_width=0.005, rotation=(ang, 0.0, 0.0))
    # Suporte traseiro da inclinação
    hc.add_box("Back_Prop", (0.0, hinge_y + 0.44, deck_z + 0.18), (W - 0.18, 0.024, 0.34), col, pal["wood"], rotation=(math.radians(-18), 0.0, 0.0))

    # 3. Colchonete claro impermeável (parte plana + parte reclinada) + almofada de cabeça
    hc.add_box("Pad_Flat", (0.0, -0.35, deck_z + 0.082), (W - 0.04, 1.24, 0.075), col, pal["bed_white"], bevel_width=0.026, bevel_segments=5)
    hc.add_box("Pad_Back", (0.0, bc_y - 0.02, bc_z + 0.045), (W - 0.04, back_len - 0.02, 0.075), col, pal["bed_white"], bevel_width=0.026, bevel_segments=5, rotation=(ang, 0.0, 0.0))
    hc.add_box("Head_Pillow", (0.0, hinge_y + 0.46, bc_z + 0.18), (0.44, 0.18, 0.095), col, pal["bed_sand"], bevel_width=0.036, bevel_segments=5, rotation=(ang, 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Espreguicadeira_Piscina")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "espreguicadeira_piscina", elevation_deg=20.0)


if __name__ == "__main__":
    main()
