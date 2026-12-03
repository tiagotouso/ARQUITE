"""
Área Externa 04 — Guarda-sol / Ombrelone de Jardim (Ø 2.50m x 2.45m)
Base pesada redonda em granito escuro com tubo metálico, mastro central em madeira
tratada com emenda em latão, 8 varetas estruturais e lona octogonal em tecido bege.
"""

from __future__ import annotations

import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    R = 1.25
    H = 2.42
    rim_z = 2.02

    # 1. Base pesada em granito escuro + colar metálico
    hc.add_cylinder("Granite_Base", (0.0, 0.0, 0.035), 0.28, 0.070, col, pal["granite"], vertices=48, bevel_width=0.010)
    hc.add_cylinder("Base_Tube", (0.0, 0.0, 0.18), 0.032, 0.26, col, pal["black_metal"], vertices=32)

    # 2. Mastro central em madeira + emenda em latão + ponteira superior
    hc.add_cylinder("Pole_Main", (0.0, 0.0, 1.24), 0.022, 2.30, col, pal["wood"], vertices=32)
    hc.add_cylinder("Pole_Joint", (0.0, 0.0, 1.18), 0.025, 0.08, col, pal["brass"], vertices=32)
    hc.add_cylinder("Top_Finial", (0.0, 0.0, H + 0.04), 0.026, 0.08, col, pal["wood"], vertices=24, bevel_width=0.012)

    # 3. Lona octogonal (8 gomos) com espessura real + aba pendente
    mesh = bpy.data.meshes.new("Canopy_Mesh")
    bm = bmesh.new()
    top_v = bm.verts.new((0.0, 0.0, H))
    ring_rim = []
    ring_valance = []
    for i in range(8):
        ang = math.radians(i * 45.0)
        ring_rim.append(bm.verts.new((math.cos(ang) * R, math.sin(ang) * R, rim_z)))
        ring_valance.append(bm.verts.new((math.cos(ang) * R, math.sin(ang) * R, rim_z - 0.10)))
    for i in range(8):
        ni = (i + 1) % 8
        bm.faces.new((top_v, ring_rim[i], ring_rim[ni]))
        bm.faces.new((ring_rim[i], ring_valance[i], ring_valance[ni], ring_rim[ni]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    canopy = bpy.data.objects.new("Umbrella_Canopy", mesh)
    col.objects.link(canopy)
    sr.add_solidify(canopy, thickness=0.008)
    sr.assign_material(canopy, pal["lampshade"])

    # 4. 8 Varetas internas em madeira sob a lona
    for i in range(8):
        ang = math.radians(i * 45.0)
        p_out = Vector((math.cos(ang) * (R - 0.04), math.sin(ang) * (R - 0.04), rim_z - 0.01))
        hc.add_tube(f"Rib_{i}", Vector((0.0, 0.0, H - 0.04)), p_out, 0.009, col, pal["wood"], vertices=12)
        p_mid = Vector((math.cos(ang) * (R * 0.45), math.sin(ang) * (R * 0.45), (H + rim_z) * 0.5 - 0.02))
        hc.add_tube(f"Strut_{i}", Vector((0.0, 0.0, rim_z - 0.20)), p_mid, 0.008, col, pal["wood"], vertices=12)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Guarda_Sol_Ombrelone")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "guarda_sol_ombrelone", elevation_deg=15.0)


if __name__ == "__main__":
    main()
