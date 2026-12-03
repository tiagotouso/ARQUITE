"""
Plantas Jardim 03 — Arbusto Buxinho Topiado em Vaso de Terracota (Ø 0.68m x 0.88m)
Vaso clássico de terracota com borda reforçada, tronco curto e copa esférica
densa com textura de folhagem verde.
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
    # 1. Vaso clássico de terracota com borda grossa
    pot_profile = [
        (0.0, 0.0),
        (0.145, 0.0),
        (0.205, 0.32),
        (0.222, 0.33),
        (0.222, 0.38),
        (0.200, 0.38),
        (0.190, 0.33),
        (0.0, 0.33),
    ]
    hc.create_lathe_mesh("Terracotta_Pot", pot_profile, 56, col, pal["terracotta"])
    hc.add_cylinder("Pot_Soil", (0.0, 0.0, 0.335), 0.19, 0.025, col, pal["soil"])

    # 2. Caule curto
    hc.add_cylinder("Stem", (0.0, 0.0, 0.42), 0.024, 0.18, col, pal["bark"])

    # 3. Copa topiada esférica densa (esfera central + 14 tufos periféricos orgânicos)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.28, location=(0.0, 0.0, 0.62))
    core = bpy.context.active_object
    core.name = "Boxwood_Core"
    sr.link_to_collection(core, col)
    sr.smooth_object(core)
    sr.assign_material(core, pal["leaf_green"])

    for i in range(14):
        phi = math.acos(1.0 - 2.0 * (i + 0.5) / 14.0)
        theta = math.pi * (1.0 + 5.0 ** 0.5) * i
        r_off = 0.165
        px = math.sin(phi) * math.cos(theta) * r_off
        py = math.sin(phi) * math.sin(theta) * r_off
        pz = 0.62 + math.cos(phi) * r_off
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.145, location=(px, py, pz))
        tuft = bpy.context.active_object
        tuft.name = f"Boxwood_Tuft_{i}"
        sr.link_to_collection(tuft, col)
        sr.smooth_object(tuft)
        sr.assign_material(tuft, pal["leaf_light"] if i % 3 == 0 else pal["leaf_green"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Arbusto_Buxinho")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "arbusto_buxinho", elevation_deg=20.0)


if __name__ == "__main__":
    main()
