"""
Plantas Jardim 02 — Árvore Ornamental Ipê-Amarelo (Ø 1.80m x 2.85m)
Base com terra/pedras, tronco natural bifurcado em 4 galhos principais e copa
frondosa composta por aglomerados de folhagem verde e flores amarelas vibrantes.
"""

from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def add_icosphere(name: str, pos: tuple[float, float, float], radius: float, col, mat, scale=(1.0, 1.0, 0.85)) -> None:
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=radius, location=pos)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    sr.link_to_collection(obj, col)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)


def build(col, pal) -> None:
    # 1. Base circular de jardim (canteiro de terra + pedriscos)
    hc.add_cylinder("Soil_Mound", (0.0, 0.0, 0.04), 0.44, 0.08, col, pal["soil"], vertices=36, bevel_width=0.025)

    # 2. Tronco principal + 4 galhos estruturais bifurcados
    p_base = Vector((0.0, 0.0, 0.04))
    p_mid = Vector((0.03, 0.0, 1.18))
    hc.add_tube("Trunk_Main", p_base, p_mid, 0.105, col, pal["bark"], vertices=24)
    hc.add_cylinder("Root_Flare", (0.0, 0.0, 0.14), 0.15, 0.24, col, pal["bark"], vertices=20, bevel_width=0.03)

    branches = [
        (Vector((0.42, 0.22, 1.88)), 0.055),
        (Vector((-0.44, 0.18, 1.82)), 0.052),
        (Vector((0.10, -0.45, 1.85)), 0.052),
        (Vector((-0.14, 0.42, 1.98)), 0.050),
    ]
    for idx, (pt, r) in enumerate(branches):
        hc.add_tube(f"Branch_{idx}", p_mid - Vector((0.0, 0.0, 0.08)), pt, r, col, pal["bark"], vertices=16)

    # 3. Copa frondosa de Ipê-Amarelo (clusters de flores amarelas + folhagem verde)
    canopy_clusters = [
        ((0.0, 0.0, 2.38), 0.52, "flower_yellow"),
        ((0.52, 0.28, 2.04), 0.44, "flower_yellow"),
        ((-0.52, 0.24, 1.98), 0.44, "flower_yellow"),
        ((0.14, -0.52, 2.02), 0.44, "flower_yellow"),
        ((-0.22, 0.48, 2.14), 0.42, "flower_yellow"),
        ((0.40, -0.34, 2.22), 0.36, "flower_yellow"),
        ((-0.40, -0.32, 2.18), 0.38, "flower_yellow"),
        ((0.26, 0.10, 1.84), 0.30, "leaf_green"),
        ((-0.28, -0.08, 1.80), 0.30, "leaf_green"),
        ((0.0, 0.22, 1.92), 0.32, "leaf_light"),
    ]
    for idx, (pos, rad, mkey) in enumerate(canopy_clusters):
        add_icosphere(f"Canopy_{idx}", pos, rad, col, pal[mkey], scale=(1.05, 1.0, 0.78))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Arvore_Ipe_Ornamental")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "arvore_ipe_ornamental", elevation_deg=15.0)


if __name__ == "__main__":
    main()
