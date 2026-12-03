"""
Tapete 05 — Tapete Redondo de Juta / Fibra Natural Trançada (Ø 1.80m x 0.018m)
Tapete circular artesanal em fibra natural de juta/sisal com anéis concêntricos
trançados em relevo e borda contrastante em algodão escuro.
"""

from __future__ import annotations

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
    R = 0.90
    H = 0.015
    mat_jute_1 = sr.make_fabric("Rug_Jute_Light", color=(0.74, 0.60, 0.42, 1.0), roughness=0.94)
    mat_jute_2 = sr.make_fabric("Rug_Jute_Mid", color=(0.64, 0.50, 0.34, 1.0), roughness=0.95)
    mat_trim = sr.make_fabric("Rug_Jute_Trim", color=(0.24, 0.19, 0.14, 1.0), roughness=0.92)

    # Base circular + anéis concêntricos trançados em relevo (torus achatados)
    sc.add_cylinder("Rug_Disc", (0.0, 0.0, H * 0.5), R, H, col, mat_jute_1, vertices=72, bevel_width=0.005)
    for idx in range(1, 10):
        rad = idx * (R / 10.0)
        bpy.ops.mesh.primitive_torus_add(
            major_segments=64,
            minor_segments=12,
            major_radius=rad,
            minor_radius=0.007,
            location=(0.0, 0.0, H - 0.001),
        )
        ring = bpy.context.active_object
        ring.name = f"Jute_Braid_{idx}"
        ring.scale = (1.0, 1.0, 0.45)
        sr.link_to_collection(ring, col)
        sr.smooth_object(ring)
        sr.assign_material(ring, mat_jute_2 if idx % 2 == 0 else mat_jute_1)

    # Borda externa escura em torus
    bpy.ops.mesh.primitive_torus_add(major_segments=72, minor_segments=14, major_radius=R, minor_radius=0.010, location=(0.0, 0.0, H * 0.55))
    edge = bpy.context.active_object
    edge.name = "Jute_Outer_Trim"
    edge.scale = (1.0, 1.0, 0.75)
    sr.link_to_collection(edge, col)
    sr.smooth_object(edge)
    sr.assign_material(edge, mat_trim)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Tapete_Redondo_Juta")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "tapete_redondo_juta", elevation_deg=34.0)


if __name__ == "__main__":
    main()
