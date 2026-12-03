"""
Lavanderia 06 — Ferro de Passar Roupa a Vapor (0.12m x 0.28m x 0.15m)
Base metálica antiaderente triangular com bico afilado voltado para -Y,
corpo aerodinâmico branco e azul-petróleo, reservatório translúcido,
seletor rotativo de temperatura, alça ergonômica com botões de vapor/spray
e protetor traseiro de cabo.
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


def create_iron_soleplate(name: str, z0: float, z1: float, scale_xy: float, col, mat) -> None:
    """Base triangular arredondada do ferro apontando para -Y."""
    pts = [
        (-0.056, 0.125),
        (0.056, 0.125),
        (0.062, 0.045),
        (0.050, -0.035),
        (0.025, -0.105),
        (0.0, -0.140),
        (-0.025, -0.105),
        (-0.050, -0.035),
        (-0.062, 0.045),
    ]
    bm = bmesh.new()
    bot = [bm.verts.new((x * scale_xy, y * scale_xy, z0)) for x, y in pts]
    top = [bm.verts.new((x * scale_xy * 0.94, y * scale_xy * 0.96, z1)) for x, y in pts]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    sr.link_to_collection(obj, col)
    bev = obj.modifiers.new(name="Bevel", type="BEVEL")
    bev.width = 0.004
    bev.segments = 3
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)


def build(col, pal) -> None:
    mat_sole = pal["chrome"]
    mat_white = pal["porcelain"]
    mat_teal = sr.make_ceramic("Iron_Body_Teal", color=(0.08, 0.42, 0.56, 1.0), roughness=0.22, coat_weight=0.45)
    mat_dark = pal["black_plastic"]
    mat_rubber = pal["rubber"]

    # 1. Base metálica de vapor + saia inferior de isolamento térmico
    create_iron_soleplate("Soleplate", 0.0, 0.012, 1.0, col, mat_sole)
    create_iron_soleplate("Body_Lower_White", 0.012, 0.052, 0.96, col, mat_white)
    create_iron_soleplate("Body_Upper_Teal", 0.048, 0.084, 0.82, col, mat_teal)

    # 2. Seletor giratório de temperatura sob a alça
    hc.add_cylinder("Temp_Dial", (0.0, 0.015, 0.086), 0.024, 0.014, col, mat_dark, vertices=28, bevel_width=0.002)

    # 3. Alça ergonômica arqueada (conecta frente ao calcanhar traseiro)
    p0 = Vector((0.0, -0.075, 0.072))
    p1 = Vector((0.0, -0.045, 0.132))
    p2 = Vector((0.0, 0.055, 0.138))
    p3 = Vector((0.0, 0.118, 0.105))
    p4 = Vector((0.0, 0.120, 0.035))
    hc.add_tube("Handle_Front", p0, p1, 0.019, col, mat_white, vertices=20)
    hc.add_tube("Handle_Top", p1, p2, 0.020, col, mat_teal, vertices=20)
    hc.add_tube("Handle_Back", p2, p3, 0.022, col, mat_white, vertices=20)
    hc.add_tube("Handle_Heel", p3, p4, 0.024, col, mat_white, vertices=20)

    # Botões de spray e jato de vapor no topo frontal da alça
    hc.add_box("Spray_Btn_L", (-0.011, -0.025, 0.152), (0.016, 0.026, 0.012), col, mat_dark, bevel_width=0.003)
    hc.add_box("Steam_Btn_R", (0.011, -0.025, 0.152), (0.016, 0.026, 0.012), col, mat_dark, bevel_width=0.003)
    # Bico pulverizador frontal (-Y)
    hc.add_cylinder("Spray_Nozzle", (0.0, -0.098, 0.078), 0.007, 0.014, col, mat_dark, rotation=(math.radians(90), 0.0, 0.0))

    # 4. Protetor flexível traseiro de saída do cabo (+Y)
    hc.add_cylinder("Cord_Boot", (0.0, 0.145, 0.088), 0.011, 0.055, col, mat_rubber, rotation=(math.radians(72), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Ferro_Passar")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "ferro_passar", elevation_deg=20.0)


if __name__ == "__main__":
    main()
