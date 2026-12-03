"""
Tapete 06 — Tapete Redondo Mandala Geométrico Off-White e Chumbo (Ø 2.00m x 0.018m)
Tapete circular contemporâneo em tecido macio off-white com anéis concêntricos,
raios geométricos radiais e centro contrastante em cinza-chumbo e dourado-areia.
"""

from __future__ import annotations

import math
import os
import sys

import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if SALA_DIR not in sys.path:
    sys.path.insert(0, SALA_DIR)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402


def build(col, pal) -> None:
    R = 1.00
    H = 0.016
    mat_base = sr.make_fabric("Rug_Mandala_Base", color=(0.90, 0.88, 0.84, 1.0), roughness=0.92)
    mat_dark = sr.make_fabric("Rug_Mandala_Dark", color=(0.18, 0.20, 0.24, 1.0), roughness=0.90)
    mat_gold = sr.make_fabric("Rug_Mandala_Sand", color=(0.76, 0.65, 0.46, 1.0), roughness=0.92)

    sc.add_cylinder("Rug_Base", (0.0, 0.0, H * 0.5), R, H, col, mat_base, vertices=72, bevel_width=0.005)
    # Centro contrastante
    sc.add_cylinder("Center_Disc", (0.0, 0.0, H + 0.001), 0.26, 0.004, col, mat_dark, vertices=48)
    sc.add_cylinder("Center_Dot", (0.0, 0.0, H + 0.0025), 0.11, 0.004, col, mat_gold, vertices=36)

    # Anéis concêntricos geométricos
    for idx, (rad, r_mat) in enumerate(((0.46, mat_gold), (0.68, mat_dark), (0.88, mat_dark))):
        bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=10, major_radius=rad, minor_radius=0.014, location=(0.0, 0.0, H + 0.001))
        ring = bpy.context.active_object
        ring.name = f"Mandala_Ring_{idx}"
        ring.scale = (1.0, 1.0, 0.22)
        sr.link_to_collection(ring, col)
        sr.smooth_object(ring)
        sr.assign_material(ring, r_mat)

    # 12 raios geométricos ligando o centro ao anel externo
    for i in range(12):
        ang = math.radians(i * 30.0)
        sc.add_box(
            f"Ray_{i}",
            (math.cos(ang) * 0.56, math.sin(ang) * 0.56, H + 0.0015),
            (0.62, 0.016, 0.003),
            col,
            mat_dark if i % 2 == 0 else mat_gold,
            bevel_width=0.001,
            rotation=(0.0, 0.0, ang),
        )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Tapete_Redondo_Mandala")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "tapete_redondo_mandala", elevation_deg=34.0)


if __name__ == "__main__":
    main()
