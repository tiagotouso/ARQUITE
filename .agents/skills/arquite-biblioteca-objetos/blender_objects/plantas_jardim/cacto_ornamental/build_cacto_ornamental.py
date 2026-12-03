"""
Plantas Jardim 06 — Cacto Mandacaru Ornamental em Vaso de Terracota (Ø 0.44m x 1.24m)
Vaso em terracota com cobertura de pedriscos claros e cacto colunar verde com
3 braços laterais arredondados e topo com pequenas flores amarelas.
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


def add_capsule(name: str, pos: tuple[float, float, float], r: float, h: float, col, mat, rot=(0.0, 0.0, 0.0)) -> None:
    hc.add_cylinder(name, pos, r, h, col, mat, rotation=rot, vertices=16, bevel_width=r * 0.85)


def build(col, pal) -> None:
    # 1. Vaso de terracota + pedriscos claros
    pot_profile = [
        (0.0, 0.0),
        (0.135, 0.0),
        (0.185, 0.30),
        (0.200, 0.31),
        (0.200, 0.35),
        (0.180, 0.35),
        (0.172, 0.30),
        (0.0, 0.30),
    ]
    hc.create_lathe_mesh("Terracotta_Pot", pot_profile, 56, col, pal["terracotta"])
    hc.add_cylinder("Pebble_Bed", (0.0, 0.0, 0.308), 0.172, 0.025, col, pal["pebbles"])

    # 2. Tronco principal do cacto mandacaru (z = 0.28..1.20)
    add_capsule("Cactus_Main", (0.0, 0.0, 0.74), 0.068, 0.92, col, pal["cactus_green"])

    # 3. 3 Braços laterais clássicos (cotovelo horizontal + coluna vertical)
    arms = [
        (0.0, 0.62, 0.34, 0.052),
        (135.0, 0.72, 0.30, 0.048),
        (245.0, 0.54, 0.28, 0.046),
    ]
    for idx, (ang_deg, z_base, arm_h, arm_r) in enumerate(arms):
        rad = math.radians(ang_deg)
        # Cotovelo saindo do tronco
        ex, ey = math.cos(rad) * 0.09, math.sin(rad) * 0.09
        add_capsule(f"Arm_Elbow_{idx}", (ex, ey, z_base), arm_r * 0.92, 0.16, col, pal["cactus_green"], rot=(0.0, math.radians(90), rad))
        # Braço subindo na vertical
        ax, ay = math.cos(rad) * 0.155, math.sin(rad) * 0.155
        add_capsule(f"Arm_Up_{idx}", (ax, ay, z_base + arm_h * 0.5), arm_r, arm_h, col, pal["cactus_green"])

    # 4. Pequena flor amarela no topo do cacto
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.026, location=(0.0, 0.0, 1.21))
    fl = bpy.context.active_object
    fl.name = "Cactus_Flower"
    sr.link_to_collection(fl, col)
    sr.smooth_object(fl)
    sr.assign_material(fl, pal["flower_yellow"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Cacto_Ornamental")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "cacto_ornamental", elevation_deg=16.0)


if __name__ == "__main__":
    main()
