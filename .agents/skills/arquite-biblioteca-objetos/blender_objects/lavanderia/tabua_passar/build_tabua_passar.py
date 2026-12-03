"""
Lavanderia 05 — Tábua de Passar Roupa com Suporte para Ferro (1.30m x 0.38m x 0.88m)
Tampo anatômico com ponta afilada revestido em tecido acolchoado azul-acinzentado,
descanso metálico retrátil para ferro na extremidade (+X), estrutura em X com tubos
de aço branco, trava de regulagem inferior e sapatas antiderrapantes.
Frente em -Y.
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


def create_board_top(name: str, z_top: float, thickness: float, col, mat) -> None:
    """Cria tampo anatômico de tábua de passar (ponta afilada em -X, traseira reta em +X)."""
    # Contorno 2D no plano XY
    outline = [
        (0.46, -0.185),
        (0.46, 0.185),
        (-0.12, 0.185),
        (-0.34, 0.155),
        (-0.52, 0.095),
        (-0.62, 0.038),
        (-0.64, 0.0),
        (-0.62, -0.038),
        (-0.52, -0.095),
        (-0.34, -0.155),
        (-0.12, -0.185),
    ]
    bm = bmesh.new()
    bot_v = [bm.verts.new((x, y, z_top - thickness)) for x, y in outline]
    top_v = [bm.verts.new((x, y, z_top)) for x, y in outline]
    bm.faces.new(top_v)
    bm.faces.new(list(reversed(bot_v)))
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot_v[i], bot_v[j], top_v[j], top_v[i]))

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    sr.link_to_collection(obj, col)
    bev = obj.modifiers.new(name="Bevel", type="BEVEL")
    bev.width = 0.010
    bev.segments = 4
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)


def build(col, pal) -> None:
    board_z = 0.87
    mat_cover = pal["bed_blue"]
    mat_steel = sr.make_ceramic("Board_White_Steel", color=(0.91, 0.92, 0.93, 1.0), roughness=0.30, coat_weight=0.22)
    mat_dark = pal["black_metal"]
    mat_rubber = pal["rubber"]

    # 1. Tampo acolchoado + base metálica estrutural por baixo
    create_board_top("Board_Top_Cover", board_z, 0.030, col, mat_cover)
    hc.add_box("Under_Frame", (-0.04, 0.0, board_z - 0.038), (0.82, 0.24, 0.016), col, mat_steel, bevel_width=0.002)

    # 2. Suporte lateral para ferro de passar (+X)
    hc.add_box("Iron_Rest_Plate", (0.56, 0.0, board_z - 0.014), (0.21, 0.27, 0.012), col, mat_dark, bevel_width=0.003)
    # Hastes de fixação do suporte no tampo
    for sy in (-0.10, 0.10):
        hc.add_tube(f"Rest_Arm_{sy:+.2f}", Vector((0.40, sy, board_z - 0.036)), Vector((0.54, sy, board_z - 0.016)), 0.008, col, mat_steel, vertices=12)
    # Guardas laterais do suporte para o ferro não escorregar
    hc.add_box("Rest_Rail_Back", (0.66, 0.0, board_z + 0.006), (0.010, 0.27, 0.036), col, mat_dark, bevel_width=0.002)
    for sy in (-0.13, 0.13):
        hc.add_box(f"Rest_Rail_{sy:+.2f}", (0.56, sy, board_z + 0.002), (0.21, 0.010, 0.026), col, mat_dark, bevel_width=0.002)

    # 3. Pernas em X conectadas ao chassi inferior e ao chão Z=0
    # Perna 1 (Larga — 2 tubos saindo de x=-0.34 no topo até x=+0.38 no chão)
    for sy_top, sy_bot in ((-0.10, -0.18), (0.10, 0.18)):
        hc.add_tube(f"Leg_A_{sy_top:+.2f}", Vector((-0.34, sy_top, board_z - 0.040)), Vector((0.38, sy_bot, 0.014)), 0.013, col, mat_steel, vertices=16)
    # Perna 2 (Estreita — 2 tubos saindo de x=+0.34 no topo até x=-0.38 no chão)
    for sy_top, sy_bot in ((-0.075, -0.15), (0.075, 0.15)):
        hc.add_tube(f"Leg_B_{sy_top:+.2f}", Vector((0.34, sy_top, board_z - 0.040)), Vector((-0.38, sy_bot, 0.014)), 0.013, col, mat_steel, vertices=16)

    # Eixo de pivô central ligando os dois pares de pernas
    hc.add_cylinder("Pivot_Axle", (0.0, 0.0, (board_z - 0.040) * 0.5), 0.011, 0.31, col, mat_dark, rotation=(math.radians(90), 0.0, 0.0), vertices=16)

    # Barras de apoio no chão + 4 ponteiras antiderrapantes de borracha
    hc.add_tube("Floor_Bar_R", Vector((0.38, -0.20, 0.014)), Vector((0.38, 0.20, 0.014)), 0.014, col, mat_steel, vertices=16)
    hc.add_tube("Floor_Bar_L", Vector((-0.38, -0.17, 0.014)), Vector((-0.38, 0.17, 0.014)), 0.014, col, mat_steel, vertices=16)
    for fx, fy in ((0.38, -0.20), (0.38, 0.20), (-0.38, -0.17), (-0.38, 0.17)):
        hc.add_cylinder(f"Shoe_{fx:+.2f}_{fy:+.2f}", (fx, fy, 0.014), 0.017, 0.036, col, mat_rubber, rotation=(math.radians(90), 0.0, 0.0), vertices=16)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Tabua_Passar")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "tabua_passar", elevation_deg=18.0)


if __name__ == "__main__":
    main()
