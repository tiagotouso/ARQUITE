"""
Escritório 03 — Cadeira Executiva Ergonômica Presidente (0.64m x 0.64m x 1.24m)
Base estrela 5 pontas cromada com 5 rodízios duplos, pistão a gás central, assento
anatômico estofado em couro preto, encosto alto ergonômico com apoio lombar e
apoio de cabeça acolchoado, e braços em T acolchoados. Frente em -Y.
"""

from __future__ import annotations

import math
import os
import sys

from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    mat_leather = sr.make_ceramic("Exec_Leather_Black", color=(0.06, 0.065, 0.075, 1.0), roughness=0.42, coat_weight=0.18)
    mat_chrome = pal["chrome"]
    mat_dark = pal["black_plastic"]
    mat_rubber = pal["rubber"]

    # 1. Base estrela 5 pontas + 5 rodízios duplos apoiados em Z=0
    hub_z = 0.095
    hc.add_cylinder("Center_Hub", (0.0, 0.0, hub_z), 0.036, 0.065, col, mat_chrome, vertices=24)
    for i in range(5):
        ang = math.radians(i * 72.0 - 90.0)
        p_in = Vector((0.0, 0.0, hub_z))
        p_out = Vector((math.cos(ang) * 0.30, math.sin(ang) * 0.30, 0.068))
        hc.add_tube(f"Star_Arm_{i}", p_in, p_out, 0.015, col, mat_chrome, vertices=14)
        # Rodízio na ponta (base em Z=0)
        hc.add_cylinder(f"Caster_Stem_{i}", (p_out.x, p_out.y, 0.052), 0.008, 0.030, col, mat_dark)
        hc.add_cylinder(f"Caster_Wheel_{i}", (p_out.x, p_out.y, 0.026), 0.026, 0.032, col, mat_rubber, rotation=(0.0, math.radians(90), ang), vertices=20)

    # 2. Pistão a gás + mecanismo basculante + alavanca de altura
    hc.add_cylinder("Gas_Lift", (0.0, 0.0, 0.25), 0.024, 0.28, col, mat_dark, vertices=20)
    hc.add_box("Tilt_Mech", (0.0, 0.02, 0.405), (0.18, 0.22, 0.055), col, pal["black_metal"], bevel_width=0.005)
    hc.add_cylinder("Height_Lever", (0.14, 0.02, 0.40), 0.005, 0.14, col, mat_dark, rotation=(0.0, math.radians(90), 0.0))

    # 3. Assento anatômico acolchoado
    seat_z = 0.465
    hc.add_box("Seat_Cushion", (0.0, 0.0, seat_z), (0.50, 0.48, 0.085), col, mat_leather, bevel_width=0.028, bevel_segments=5)

    # 4. Encosto alto ergonômico (+Y) ligado por coluna traseira metálica + apoio lombar + cabeça
    hc.add_tube("Back_Spine", Vector((0.0, 0.08, 0.41)), Vector((0.0, 0.23, 0.62)), 0.022, col, mat_chrome, vertices=14)
    hc.add_tube("Back_Spine_Up", Vector((0.0, 0.23, 0.62)), Vector((0.0, 0.25, 0.96)), 0.018, col, mat_chrome, vertices=14)
    hc.add_box("Backrest_Main", (0.0, 0.21, 0.80), (0.47, 0.075, 0.56), col, mat_leather, bevel_width=0.026, bevel_segments=5, rotation=(math.radians(-6), 0.0, 0.0))
    # Apoio lombar saliente
    hc.add_box("Lumbar_Pad", (0.0, 0.175, 0.62), (0.38, 0.045, 0.14), col, mat_leather, bevel_width=0.018, bevel_segments=4)
    # Apoio de cabeça no topo
    hc.add_cylinder("Headrest_Stem", (0.0, 0.24, 1.09), 0.012, 0.09, col, mat_chrome)
    hc.add_box("Headrest_Pad", (0.0, 0.225, 1.16), (0.30, 0.070, 0.14), col, mat_leather, bevel_width=0.024, bevel_segments=4, rotation=(math.radians(8), 0.0, 0.0))

    # 5. Braços ergonômicos em T acolchoados
    for side in (-1.0, 1.0):
        ax = side * 0.285
        hc.add_tube(f"Arm_Under_{side:+.0f}", Vector((side * 0.16, 0.02, 0.43)), Vector((ax, 0.02, 0.46)), 0.012, col, mat_chrome, vertices=12)
        hc.add_tube(f"Arm_Post_{side:+.0f}", Vector((ax, 0.02, 0.46)), Vector((ax, 0.02, 0.65)), 0.014, col, mat_dark, vertices=12)
        hc.add_box(f"Arm_Pad_{side:+.0f}", (ax, -0.01, 0.665), (0.075, 0.26, 0.032), col, mat_leather, bevel_width=0.012, bevel_segments=4)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Cadeira_Executiva_Ergonomica")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "cadeira_executiva_ergonomica", elevation_deg=16.0)


if __name__ == "__main__":
    main()
