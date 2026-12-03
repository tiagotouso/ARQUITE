"""
16 — Vaso de Chão em Cerâmica com Planta Ornamental (Ø 0.34m x 0.96m)
Suporte baixo em madeira freijó, vaso cerâmico bojo orgânico com terra escura
e folhagem ornamental estilo espada-de-são-jorge com 14 folhas em alturas e
inclinações variadas.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if SALA_DIR not in sys.path:
    sys.path.insert(0, SALA_DIR)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402


def build(col, pal) -> None:
    # 1. Suporte baixo cruzado em madeira freijó (cachepô stand)
    for ang in (0, 90):
        sc.add_box(f"Stand_Cross_{ang}", (0.0, 0.0, 0.085), (0.31, 0.028, 0.028), col, pal["wood"], bevel_width=0.003, rotation=(0.0, 0.0, math.radians(ang)))
    for i in range(4):
        rad = math.radians(i * 90)
        sc.add_box(f"Stand_Leg_{i}", (math.cos(rad) * 0.155, math.sin(rad) * 0.155, 0.135), (0.028, 0.028, 0.27), col, pal["wood"], bevel_width=0.003)

    # 2. Vaso cerâmico orgânico apoiado no suporte (z = 0.095..0.42)
    pot_profile = [
        (0.0, 0.095),
        (0.115, 0.095),
        (0.150, 0.175),
        (0.160, 0.280),
        (0.145, 0.395),
        (0.148, 0.415),
        (0.135, 0.415),
        (0.130, 0.365),
        (0.0, 0.365),
    ]
    sc.create_lathe_mesh("Ceramic_Pot", pot_profile, 56, col, pal["ceramic_pot"], subsurf=True)

    # Terra escura dentro do vaso
    sc.add_cylinder("Pot_Soil", (0.0, 0.0, 0.368), 0.130, 0.022, col, pal["soil"], vertices=36)

    # 3. Folhagem ornamental (14 folhas lanceoladas afiladas nascendo dentro da terra)
    import bmesh
    import bpy

    def add_leaf(name: str, base_pos: tuple[float, float, float], h: float, w: float, ang_deg: float, tilt_deg: float, mat) -> None:
        mesh = bpy.data.meshes.new(name)
        bm = bmesh.new()
        t = 0.004
        # Perfil afilado (base estreita -> meio largo -> ponta aguda)
        levels = [
            (0.0, w * 0.28),
            (h * 0.25, w * 0.50),
            (h * 0.65, w * 0.44),
            (h * 0.88, w * 0.20),
            (h, 0.002),
        ]
        rings = []
        for z, hw in levels:
            curve_y = (z / h) ** 2 * (h * math.sin(math.radians(tilt_deg)))
            r = [
                bm.verts.new((-hw, curve_y - t, z)),
                bm.verts.new((hw, curve_y - t, z)),
                bm.verts.new((hw, curve_y + t, z)),
                bm.verts.new((-hw, curve_y + t, z)),
            ]
            rings.append(r)
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for j in range(4):
                nj = (j + 1) % 4
                bm.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
        bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.location = base_pos
        obj.rotation_euler = (0.0, 0.0, math.radians(ang_deg))
        col.objects.link(obj)
        sr.smooth_object(obj)
        sr.assign_material(obj, mat)

    leaves = [
        (0.00, 0, 0.56, 0.068, 4, "leaf_green"),
        (0.025, 45, 0.52, 0.062, 10, "leaf_light"),
        (0.025, 160, 0.54, 0.064, 9, "leaf_green"),
        (0.025, 275, 0.50, 0.060, 11, "leaf_light"),
        (0.048, 15, 0.46, 0.056, 16, "leaf_green"),
        (0.048, 80, 0.48, 0.058, 15, "leaf_light"),
        (0.048, 130, 0.44, 0.054, 17, "leaf_green"),
        (0.048, 195, 0.47, 0.056, 16, "leaf_light"),
        (0.048, 245, 0.42, 0.052, 18, "leaf_green"),
        (0.048, 310, 0.46, 0.056, 15, "leaf_light"),
        (0.065, 55, 0.38, 0.050, 22, "leaf_green"),
        (0.065, 175, 0.40, 0.052, 20, "leaf_light"),
        (0.065, 290, 0.37, 0.048, 22, "leaf_green"),
        (0.065, 345, 0.39, 0.050, 21, "leaf_light"),
    ]
    for idx, (lr, ang_deg, lh, lw, tilt_deg, mkey) in enumerate(leaves):
        rad = math.radians(ang_deg)
        add_leaf(
            f"Leaf_{idx}",
            (math.cos(rad) * lr, math.sin(rad) * lr, 0.355),
            lh, lw, ang_deg, tilt_deg, pal[mkey],
        )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Vaso_Planta_Chao")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "vaso_planta_chao", elevation_deg=18.0)


if __name__ == "__main__":
    main()
