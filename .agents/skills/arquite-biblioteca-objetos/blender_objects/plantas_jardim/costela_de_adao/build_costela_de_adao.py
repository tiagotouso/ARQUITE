"""
Plantas Jardim 04 — Costela-de-Adão (Monstera) em Vaso de Cimento (Ø 0.85m x 1.08m)
Vaso cilíndrico moderno em cimento queimado com terra e pedriscos, 9 hastes
arqueadas com folhas tropicais grandes em formato de coração.
"""

from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    # 1. Vaso cilíndrico de cimento queimado + terra
    pot_profile = [
        (0.0, 0.0),
        (0.165, 0.0),
        (0.185, 0.36),
        (0.175, 0.37),
        (0.165, 0.36),
        (0.158, 0.32),
        (0.0, 0.32),
    ]
    hc.create_lathe_mesh("Cement_Pot", pot_profile, 56, col, pal["concrete"])
    hc.add_cylinder("Pot_Soil", (0.0, 0.0, 0.325), 0.16, 0.025, col, pal["soil"])

    # 2. 9 Hastes tropicais com folhas grandes arredondadas/cordiformes
    stems = [
        (0, 0.56, 0.24, 0.145, 25, "leaf_green"),
        (42, 0.48, 0.30, 0.135, 36, "leaf_light"),
        (85, 0.52, 0.28, 0.140, 32, "leaf_green"),
        (130, 0.44, 0.32, 0.130, 40, "leaf_light"),
        (175, 0.58, 0.22, 0.150, 22, "leaf_green"),
        (220, 0.46, 0.30, 0.135, 38, "leaf_light"),
        (265, 0.50, 0.26, 0.140, 30, "leaf_green"),
        (310, 0.42, 0.32, 0.125, 42, "leaf_light"),
        (350, 0.62, 0.14, 0.135, 16, "leaf_green"),
    ]
    for idx, (ang_deg, h, spread, leaf_r, tilt_deg, mkey) in enumerate(stems):
        rad = math.radians(ang_deg)
        p0 = Vector((math.cos(rad) * 0.03, math.sin(rad) * 0.03, 0.31))
        p1 = Vector((math.cos(rad) * spread, math.sin(rad) * spread, 0.31 + h))
        hc.add_tube(f"Stem_{idx}", p0, p1, 0.0085, col, pal["leaf_green"], vertices=12)

        # Folha tropical grande (disco oval levemente inclinado para fora)
        tilt = math.radians(tilt_deg)
        leaf = hc.add_cylinder(
            f"Leaf_{idx}",
            (p1.x + math.cos(rad) * leaf_r * 0.55, p1.y + math.sin(rad) * leaf_r * 0.55, p1.z + 0.01),
            radius=leaf_r,
            depth=0.008,
            col=col,
            mat=pal[mkey],
            rotation=(math.sin(rad) * tilt, -math.cos(rad) * tilt, rad),
            vertices=32,
            bevel_width=0.003,
        )
        leaf.scale = (1.18, 0.92, 1.0)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Costela_De_Adao")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "costela_de_adao", elevation_deg=20.0)


if __name__ == "__main__":
    main()
