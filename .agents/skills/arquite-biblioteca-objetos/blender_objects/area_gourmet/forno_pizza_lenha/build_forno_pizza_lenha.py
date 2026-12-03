"""
Área Gourmet 03 — Forno de Pizza a Lenha com Bancada e Lenheiro (1.16m x 1.12m x 1.82m)
Bancada em alvenaria/concreto com vão inferior para lenha empilhada, tampo em granito escuro,
cúpula igloo em reboco claro com arco frontal em tijolo refratário, brasa interna sutil
e chaminé metálica preta com chapéu. Frente em -Y.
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
    W, D = 1.16, 1.10
    base_h = 0.86
    mat_plaster = sr.make_ceramic("Oven_Plaster", color=(0.88, 0.85, 0.80, 1.0), roughness=0.78, coat_weight=0.0)
    mat_brick = pal["brick_dark"]
    mat_granite = pal["black_metal"]
    mat_metal = pal["black_metal"]

    # 1. Base em alvenaria com vão inferior (lenheiro) + tampo de granito escuro
    hc.add_box("Base_Back", (0.0, D * 0.5 - 0.07, base_h * 0.5), (W, 0.14, base_h), col, pal["concrete"], bevel_width=0.006)
    for side in (-1.0, 1.0):
        hc.add_box(f"Base_Side_{side:+.0f}", (side * (W * 0.5 - 0.08), 0.0, base_h * 0.5), (0.16, D, base_h), col, pal["concrete"], bevel_width=0.006)
    hc.add_box("Base_Floor", (0.0, 0.0, 0.04), (W - 0.02, D - 0.02, 0.08), col, pal["concrete"], bevel_width=0.005)
    hc.add_box("Counter_Slab", (0.0, -0.02, base_h + 0.03), (W + 0.04, D + 0.04, 0.06), col, mat_granite, bevel_width=0.006)

    # Lenha empilhada no vão inferior
    for row in range(3):
        for col_i in range(6):
            lx = -0.34 + col_i * 0.135 + (row % 2) * 0.035
            lz = 0.13 + row * 0.105
            hc.add_cylinder(
                f"Log_{row}_{col_i}",
                (lx, -0.05, lz),
                0.050,
                0.76,
                col,
                pal["bark"],
                rotation=(math.radians(90), 0.0, math.radians((col_i - 2.5) * 1.5)),
                vertices=12,
            )

    # 2. Cúpula igloo (hemisfério puro via lathe — não vaza abaixo da laje!)
    dome_z = base_h + 0.06
    dome_profile = []
    n_arc = 14
    for i in range(n_arc + 1):
        ang = (math.pi * 0.5) * (i / n_arc)
        rr = math.cos(ang) * 0.49
        zz = dome_z + math.sin(ang) * 0.46
        dome_profile.append((rr, zz))
    dome = hc.create_lathe_mesh("Oven_Dome", dome_profile, 40, col, mat_plaster)
    dome.location = (0.0, 0.05, 0.0)
    hc.add_cylinder("Dome_Base_Ring", (0.0, 0.05, dome_z + 0.02), 0.50, 0.05, col, mat_brick, vertices=40, bevel_width=0.005)

    # 3. Túnel / boca arqueada frontal em tijolo refratário (-Y) + brasa interna
    hc.add_box("Mouth_Outer", (0.0, -0.38, dome_z + 0.16), (0.44, 0.24, 0.32), col, mat_brick, bevel_width=0.012)
    hc.add_cylinder("Mouth_Arch", (0.0, -0.38, dome_z + 0.30), 0.22, 0.24, col, mat_brick, rotation=(math.radians(90), 0.0, 0.0), vertices=28, bevel_width=0.008)
    # Abertura escura interna + brasa emissiva lá no fundo
    hc.add_box("Mouth_Void", (0.0, -0.495, dome_z + 0.13), (0.30, 0.04, 0.24), col, pal["black_plastic"], bevel_width=0.005)
    hc.add_cylinder("Mouth_Void_Arch", (0.0, -0.495, dome_z + 0.24), 0.15, 0.04, col, pal["black_plastic"], rotation=(math.radians(90), 0.0, 0.0), vertices=24)
    hc.add_box("Fire_Ember", (0.0, -0.46, dome_z + 0.06), (0.20, 0.05, 0.06), col, pal["ember"], bevel_width=0.015)

    # 4. Chaminé metálica preta saindo sobre a boca do forno + chapéu chinês
    hc.add_cylinder("Chimney_Pipe", (0.0, -0.32, dome_z + 0.58), 0.068, 0.56, col, mat_metal, vertices=24)
    hc.add_cylinder("Chimney_Collar", (0.0, -0.32, dome_z + 0.34), 0.088, 0.05, col, mat_metal, vertices=24, bevel_width=0.004)
    # Chapéu da chaminé apoiado em 3 hastes
    cap_z = dome_z + 0.90
    for i in range(3):
        a = math.radians(i * 120)
        hc.add_cylinder(f"Cap_Post_{i}", (math.cos(a) * 0.055, -0.32 + math.sin(a) * 0.055, cap_z - 0.03), 0.006, 0.07, col, mat_metal)
    hc.add_cylinder("Chimney_Cap", (0.0, -0.32, cap_z + 0.015), 0.125, 0.035, col, mat_metal, vertices=28, bevel_width=0.006)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Forno_Pizza_Lenha")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "forno_pizza_lenha", elevation_deg=18.0)


if __name__ == "__main__":
    main()
