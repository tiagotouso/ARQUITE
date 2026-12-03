"""
Quarto Solteiro 04 — Cadeira de Escritório Giratória (0.62m x 0.62m x 1.02m)
Base estrela 5 pontas com rodízios, pistão cromado a gás, assento e encosto
ergonômicos estofados em tecido cinza e apoios de braço em preto fosco.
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
    # 1. Base giratória 5 pontas + rodízios + pistão central
    for i in range(5):
        ang = math.radians(i * 72 + 18)
        cx, cy = math.cos(ang) * 0.15, math.sin(ang) * 0.15
        hc.add_box(f"Star_Leg_{i}", (cx, cy, 0.085), (0.29, 0.036, 0.028), col, pal["black_metal"], bevel_width=0.005, rotation=(0.0, 0.0, ang))
        wx, wy = math.cos(ang) * 0.285, math.sin(ang) * 0.285
        hc.add_cylinder(f"Caster_{i}", (wx, wy, 0.026), 0.026, 0.036, col, pal["rubber"], rotation=(0.0, math.radians(90), ang))
    hc.add_cylinder("Hub_Base", (0.0, 0.0, 0.105), 0.042, 0.075, col, pal["black_metal"])
    hc.add_cylinder("Gas_Piston", (0.0, 0.0, 0.28), 0.024, 0.30, col, pal["chrome"])

    # 2. Mecanismo sob o assento + alavanca de altura + assento estofado
    seat_z = 0.46
    hc.add_box("Tilt_Mech", (0.0, 0.0, seat_z - 0.045), (0.18, 0.20, 0.065), col, pal["black_metal"])
    hc.add_cylinder("Height_Lever", (0.14, 0.0, seat_z - 0.05), 0.006, 0.16, col, pal["black_metal"], rotation=(0.0, math.radians(90), 0.0))
    hc.add_box("Seat_Cushion", (0.0, -0.01, seat_z + 0.02), (0.48, 0.46, 0.082), col, pal["sofa_fabric"], bevel_width=0.028, bevel_segments=5)

    # 3. Coluna traseira + Encosto alto ergonômico + Apoio de cabeça
    hc.add_box("Back_Spine", (0.0, 0.22, 0.64), (0.065, 0.032, 0.38), col, pal["black_metal"], bevel_width=0.006, rotation=(math.radians(-10), 0.0, 0.0))
    hc.add_box("Backrest", (0.0, 0.21, 0.78), (0.45, 0.075, 0.48), col, pal["sofa_fabric"], bevel_width=0.028, bevel_segments=5, rotation=(math.radians(-10), 0.0, 0.0))

    # 4. 2 Apoios de braço em T
    for side in (-1.0, 1.0):
        hc.add_box(f"Arm_Post_{side}", (side * 0.265, 0.02, seat_z + 0.10), (0.028, 0.045, 0.22), col, pal["black_metal"], bevel_width=0.005)
        hc.add_box(f"Arm_Pad_{side}", (side * 0.265, -0.01, seat_z + 0.215), (0.065, 0.26, 0.028), col, pal["black_plastic"], bevel_width=0.008)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Cadeira_Escritorio")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "cadeira_escritorio", elevation_deg=18.0)


if __name__ == "__main__":
    main()
