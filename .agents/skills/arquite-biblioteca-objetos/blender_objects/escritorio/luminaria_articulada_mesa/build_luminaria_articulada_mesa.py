"""
Escritório 07 — Luminária Articulada de Mesa (Arquiteto) (0.20m x 0.36m x 0.54m)
Base circular pesada em metal preto fosco, braço duplo articulado com juntas em latão
dourado, cúpula cônica metálica inclinada para frente (-Y) com lâmpada LED quente interna.
"""

from __future__ import annotations

import math
import os
import sys

from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    mat_black = pal["black_metal"]
    mat_brass = sr.make_metal("Lamp_Brass", color=(0.86, 0.68, 0.28, 1.0), roughness=0.22, brushed=True)
    mat_bulb = pal["led_warm"]

    # 1. Base pesada circular + interruptor
    hc.add_cylinder("Lamp_Base", (0.0, 0.05, 0.014), 0.095, 0.028, col, mat_black, vertices=40, bevel_width=0.005)
    hc.add_cylinder("Base_Stem", (0.0, 0.05, 0.048), 0.014, 0.045, col, mat_brass, vertices=20)
    hc.add_cylinder("Switch_Btn", (0.0, -0.005, 0.030), 0.009, 0.008, col, mat_brass)

    # 2. Braço inferior articulado (inclinado para trás +Y) + braço superior (inclinado para frente -Y)
    p0 = Vector((0.0, 0.05, 0.068))
    p1 = Vector((0.0, 0.145, 0.30))
    p2 = Vector((0.0, -0.075, 0.49))

    for side in (-0.012, 0.012):
        hc.add_tube(f"Arm_Low_{side:+.3f}", p0 + Vector((side, 0, 0)), p1 + Vector((side, 0, 0)), 0.0055, col, mat_black, vertices=12)
        hc.add_tube(f"Arm_Up_{side:+.3f}", p1 + Vector((side, 0, 0)), p2 + Vector((side, 0, 0)), 0.0055, col, mat_black, vertices=12)

    # Juntas articuladas em latão dourado
    for idx, jp in enumerate((p0, p1, p2)):
        hc.add_cylinder(f"Joint_{idx}", (jp.x, jp.y, jp.z), 0.015, 0.034, col, mat_brass, rotation=(0.0, math.radians(90), 0.0), vertices=20)

    # 3. Cúpula cônica metálica inclinada para iluminar a mesa (-Y / -Z) + lâmpada interna
    shade_profile = [
        (0.0, 0.0),
        (0.024, 0.0),
        (0.032, 0.032),
        (0.082, 0.125),
        (0.085, 0.132),
        (0.078, 0.132),
        (0.028, 0.035),
        (0.0, 0.030),
    ]
    shade = hc.create_lathe_mesh("Lamp_Shade", shade_profile, 40, col, mat_black)
    shade.location = (0.0, -0.095, 0.485)
    shade.rotation_euler = (math.radians(150), 0.0, 0.0)

    # Lâmpada quente dentro da cúpula
    hc.add_cylinder("Lamp_Bulb", (0.0, -0.125, 0.425), 0.026, 0.032, col, mat_bulb, rotation=(math.radians(150), 0.0, 0.0), vertices=20)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Luminaria_Articulada_Mesa")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "luminaria_articulada_mesa", elevation_deg=18.0)


if __name__ == "__main__":
    main()
