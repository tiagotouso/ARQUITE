"""
Área Externa 01 — Churrasqueira Gourmet de Alvenaria (0.95m x 0.70m x 2.25m)
Base em concreto/tijolo escuro com nicho inferior para lenha/carvão, bancada
frontal em granito, boca refratária com braseiro aceso e grelha em aço inox com
cabos de madeira, coifa piramidal e chaminé superior. Frente em -Y.
"""

from __future__ import annotations

import math
import os
import sys

import bmesh
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def add_frustum(name: str, wb: float, db: float, wt: float, dt: float, z0: float, z1: float, col, mat) -> None:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    v0 = bm.verts.new((-wb * 0.5, -db * 0.5, z0))
    v1 = bm.verts.new((wb * 0.5, -db * 0.5, z0))
    v2 = bm.verts.new((wb * 0.5, db * 0.5, z0))
    v3 = bm.verts.new((-wb * 0.5, db * 0.5, z0))
    v4 = bm.verts.new((-wt * 0.5, -dt * 0.5, z1))
    v5 = bm.verts.new((wt * 0.5, -dt * 0.5, z1))
    v6 = bm.verts.new((wt * 0.5, dt * 0.5, z1))
    v7 = bm.verts.new((-wt * 0.5, dt * 0.5, z1))
    bm.faces.new((v0, v3, v2, v1))
    bm.faces.new((v4, v5, v6, v7))
    bm.faces.new((v0, v1, v5, v4))
    bm.faces.new((v1, v2, v6, v5))
    bm.faces.new((v2, v3, v7, v6))
    bm.faces.new((v3, v0, v4, v7))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    sr.add_bevel(obj, width=0.008, segments=2)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)


def build(col, pal) -> None:
    W, D = 0.92, 0.68
    hw, hd = W * 0.5, D * 0.5
    counter_z = 0.88

    # 1. Base inferior com nicho aberto para lenha
    hc.add_box("Base_Floor", (0.0, 0.0, 0.04), (W, D, 0.08), col, pal["concrete"])
    hc.add_box("Base_Wall_L", (-hw + 0.07, 0.0, 0.46), (0.14, D, 0.80), col, pal["brick_dark"])
    hc.add_box("Base_Wall_R", (hw - 0.07, 0.0, 0.46), (0.14, D, 0.80), col, pal["brick_dark"])
    hc.add_box("Base_Wall_B", (0.0, hd - 0.06, 0.46), (W - 0.28, 0.12, 0.80), col, pal["brick_dark"])
    # Toras de lenha empilhadas no nicho inferior
    for i in range(4):
        hc.add_cylinder(f"Log_{i}", (-0.21 + i * 0.14, 0.0, 0.15), 0.055, 0.42, col, pal["bark"], rotation=(math.radians(90), 0.0, 0.0))

    # 2. Bancada em granito escuro (z = 0.88)
    hc.add_box("Granite_Deck", (0.0, -0.03, counter_z), (W + 0.08, D + 0.08, 0.055), col, pal["granite"], bevel_width=0.005)

    # 3. Boca da churrasqueira (paredes laterais + fundo + braseiro + grelha inox)
    mouth_h = 0.58
    mouth_cz = counter_z + 0.028 + mouth_h * 0.5
    hc.add_box("Firebox_L", (-hw + 0.06, 0.0, mouth_cz), (0.12, D, mouth_h), col, pal["brick_dark"])
    hc.add_box("Firebox_R", (hw - 0.06, 0.0, mouth_cz), (0.12, D, mouth_h), col, pal["brick_dark"])
    hc.add_box("Firebox_B", (0.0, hd - 0.06, mouth_cz), (W - 0.24, 0.12, mouth_h), col, pal["brick_dark"])
    # Braseiro com brasas acessas
    hc.add_box("Charcoal_Bed", (0.0, 0.0, counter_z + 0.05), (W - 0.28, D - 0.20, 0.04), col, pal["ember"], bevel_width=0.012)
    # Grelha em aço inox com cabos de madeira apontando para -Y
    grill_z = counter_z + 0.20
    for i in range(13):
        gx = -0.30 + i * 0.05
        hc.add_cylinder(f"Grill_Bar_{i}", (gx, -0.02, grill_z), 0.004, 0.44, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))
    for sy in (-0.24, 0.20):
        hc.add_cylinder(f"Grill_Cross_{sy:.2f}", (0.0, sy, grill_z), 0.005, 0.62, col, pal["chrome"], rotation=(0.0, math.radians(90), 0.0))
    for sx in (-0.20, 0.20):
        hc.add_cylinder(f"Grill_Handle_{sx:.2f}", (sx, -0.32, grill_z), 0.012, 0.14, col, pal["wood"], rotation=(math.radians(90), 0.0, 0.0), bevel_width=0.003)

    # 4. Coifa piramidal + chaminé + chapéu superior
    z_hood0 = counter_z + 0.028 + mouth_h
    add_frustum("BBQ_Hood", W, D, 0.36, 0.36, z_hood0, z_hood0 + 0.42, col, pal["concrete"])
    hc.add_box("Chimney_Shaft", (0.0, 0.0, z_hood0 + 0.42 + 0.22), (0.34, 0.34, 0.44), col, pal["concrete"])
    hc.add_box("Chimney_Cap", (0.0, 0.0, z_hood0 + 0.88), (0.44, 0.44, 0.045), col, pal["black_metal"], bevel_width=0.004)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Churrasqueira_Alvenaria")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "churrasqueira_alvenaria", elevation_deg=15.0)


if __name__ == "__main__":
    main()
