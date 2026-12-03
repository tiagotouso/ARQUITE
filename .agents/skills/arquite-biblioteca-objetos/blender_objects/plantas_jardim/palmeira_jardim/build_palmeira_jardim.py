"""
Plantas Jardim 01 — Palmeira Ornamental (Ø 1.60m x 2.55m)
Vaso grande em concreto texturizado com terra, tronco anelado orgânico
levemente curvado e copa com 12 folhas arqueadas em leque tropical.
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


def add_palm_frond(name: str, origin: tuple[float, float, float], length: float, width: float, ang_deg: float, pitch_deg: float, col, mat) -> None:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    segs = 8
    t = 0.006
    rings = []
    for i in range(segs + 1):
        u = i / segs
        r = u * length
        # Arco parabólico: sobe um pouco e cai suavemente na ponta
        z = math.sin(math.radians(pitch_deg)) * r - (u ** 2.1) * (length * 0.42)
        hw = math.sin(u * math.pi) * (width * 0.5) + 0.012
        ring = [
            bm.verts.new((-hw, r, z - t)),
            bm.verts.new((hw, r, z - t)),
            bm.verts.new((hw, r, z + t)),
            bm.verts.new((-hw, r, z + t)),
        ]
        rings.append(ring)
    for i in range(segs):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(4):
            nj = (j + 1) % 4
            bm.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = origin
    obj.rotation_euler = (0.0, 0.0, math.radians(ang_deg))
    col.objects.link(obj)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)


def build(col, pal) -> None:
    # 1. Vaso grande de jardim em concreto + terra
    pot_profile = [
        (0.0, 0.0),
        (0.22, 0.0),
        (0.28, 0.44),
        (0.29, 0.46),
        (0.25, 0.46),
        (0.24, 0.40),
        (0.0, 0.40),
    ]
    hc.create_lathe_mesh("Garden_Pot", pot_profile, 48, col, pal["concrete"])
    hc.add_cylinder("Pot_Soil", (0.0, 0.0, 0.41), 0.24, 0.03, col, pal["soil"])

    # 2. Tronco anelado em segmentos orgânicos (z = 0.40..2.10)
    num_rings = 14
    for i in range(num_rings):
        u = i / num_rings
        z = 0.44 + i * 0.12
        r = 0.105 * (1.0 - 0.30 * u)
        hc.add_cylinder(f"Trunk_Ring_{i}", (math.sin(u * 1.4) * 0.05, 0.0, z), r, 0.125, col, pal["bark"], vertices=24, bevel_width=0.015)

    # 3. Copa com 12 folhas arqueadas em 2 camadas (inferiores + superiores)
    top_x = math.sin(1.4) * 0.05
    for layer, (count, z_off, length, width, pitch, mkey) in enumerate((
        (7, 2.02, 0.92, 0.24, 24.0, "leaf_green"),
        (5, 2.12, 0.76, 0.20, 44.0, "leaf_light"),
    )):
        for i in range(count):
            ang = i * (360.0 / count) + layer * 28.0
            add_palm_frond(f"Frond_{layer}_{i}", (top_x, 0.0, z_off), length, width, ang, pitch, col, pal[mkey])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Palmeira_Jardim")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "palmeira_jardim", elevation_deg=16.0)


if __name__ == "__main__":
    main()
