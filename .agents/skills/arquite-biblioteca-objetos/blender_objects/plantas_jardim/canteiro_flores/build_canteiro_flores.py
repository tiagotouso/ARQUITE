"""
Plantas Jardim 05 — Canteiro / Floreira Retangular com Flores (1.35m x 0.44m x 0.62m)
Floreira em madeira freijó com cantoneiras em metal preto fosco, terra escura,
maciço denso de folhagem verde e flores coloridas (amarelo, rosa e roxo).
"""

from __future__ import annotations

import math
import os
import sys

import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, D, H = 1.35, 0.44, 0.38
    hw, hd = W * 0.5, D * 0.5

    # 1. Floreira retangular em madeira freijó + cantoneiras metálicas pretas + pés
    hc.add_box("Planter_Box", (0.0, 0.0, H * 0.5 + 0.02), (W, D, H), col, pal["wood"], bevel_width=0.004)
    hc.add_box("Planter_Soil", (0.0, 0.0, H + 0.015), (W - 0.06, D - 0.06, 0.03), col, pal["soil"], bevel_width=0.004)
    for sx in (-hw + 0.01, hw - 0.01):
        for sy in (-hd + 0.01, hd - 0.01):
            hc.add_box(f"Corner_{sx:.2f}_{sy:.2f}", (sx, sy, H * 0.5 + 0.015), (0.032, 0.032, H + 0.03), col, pal["black_metal"])

    # 2. Maciço de folhagem verde + flores coloridas ao longo do canteiro
    flower_mats = (pal["flower_pink"], pal["flower_yellow"], pal["flower_purple"])
    for i in range(9):
        fx = -hw + 0.14 + i * ((W - 0.28) / 8.0)
        fy = math.sin(i * 1.9) * 0.06
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.145, location=(fx, fy, H + 0.11))
        bush = bpy.context.active_object
        bush.name = f"Bush_{i}"
        bush.scale = (1.1, 1.0, 0.78)
        sr.link_to_collection(bush, col)
        sr.smooth_object(bush)
        sr.assign_material(bush, pal["leaf_green"] if i % 2 == 0 else pal["leaf_light"])

        # Flores coloridas brotando no topo do maciço
        for j in range(3):
            ang = math.radians(i * 47 + j * 120)
            bx = fx + math.cos(ang) * 0.075
            by = fy + math.sin(ang) * 0.065
            bz = H + 0.20 + (j % 2) * 0.045
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.034, location=(bx, by, bz))
            fl = bpy.context.active_object
            fl.name = f"Flower_{i}_{j}"
            sr.link_to_collection(fl, col)
            sr.smooth_object(fl)
            sr.assign_material(fl, flower_mats[(i + j) % 3])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Canteiro_Flores")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "canteiro_flores", elevation_deg=22.0)


if __name__ == "__main__":
    main()
