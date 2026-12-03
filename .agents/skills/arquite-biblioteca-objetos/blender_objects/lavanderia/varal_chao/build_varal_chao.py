"""
Lavanderia 04 — Varal de Chão Dobrável com Abas Laterais (1.52m x 0.56m x 0.98m)
Estrutura tubular em aço branco fosco com pernas cruzadas em X e sapatas antiderrapantes,
quadro central horizontal com 8 varetas e 2 abas laterais inclinadas com 5 varetas cada,
conectadas por articulações plásticas escuras.
Frente em -Y.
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
    center_w = 0.88
    D = 0.54
    frame_z = 0.86
    wing_len = 0.38
    wing_ang = math.radians(24.0)

    mat_tube = sr.make_ceramic("Rack_White_Steel", color=(0.92, 0.93, 0.94, 1.0), roughness=0.28, coat_weight=0.25)
    mat_joint = pal["black_plastic"]
    mat_rubber = pal["rubber"]

    # 1. Quadro central horizontal (tubos longitudinais em ±Y e transversais em ±X)
    hw, hd = center_w * 0.5, D * 0.5
    hc.add_tube("Frame_Front", Vector((-hw, -hd, frame_z)), Vector((hw, -hd, frame_z)), 0.011, col, mat_tube, vertices=16)
    hc.add_tube("Frame_Back", Vector((-hw, hd, frame_z)), Vector((hw, hd, frame_z)), 0.011, col, mat_tube, vertices=16)
    hc.add_tube("Frame_Left", Vector((-hw, -hd, frame_z)), Vector((-hw, hd, frame_z)), 0.011, col, mat_tube, vertices=16)
    hc.add_tube("Frame_Right", Vector((hw, -hd, frame_z)), Vector((hw, hd, frame_z)), 0.011, col, mat_tube, vertices=16)

    # 7 varetas centrais paralelas a X
    for i in range(7):
        ry = -hd + 0.06 + i * ((D - 0.12) / 6.0)
        hc.add_tube(f"Center_Rod_{i}", Vector((-hw, ry, frame_z)), Vector((hw, ry, frame_z)), 0.0045, col, mat_tube, vertices=10)

    # 2. Duas abas laterais inclinadas para cima + articulações
    dx_wing = math.cos(wing_ang) * wing_len
    dz_wing = math.sin(wing_ang) * wing_len
    for side in (-1.0, 1.0):
        bx = side * hw
        ex = side * (hw + dx_wing)
        ez = frame_z + dz_wing

        # Articulações plásticas nos dois cantos
        for sy in (-hd, hd):
            hc.add_box(f"Hinge_{side:+.0f}_{sy:+.2f}", (bx, sy, frame_z), (0.032, 0.030, 0.030), col, mat_joint, bevel_width=0.004)
            hc.add_tube(f"Wing_Arm_{side:+.0f}_{sy:+.2f}", Vector((bx, sy, frame_z)), Vector((ex, sy, ez)), 0.0095, col, mat_tube, vertices=14)
        # Barra externa da aba
        hc.add_tube(f"Wing_End_{side:+.0f}", Vector((ex, -hd, ez)), Vector((ex, hd, ez)), 0.0095, col, mat_tube, vertices=14)
        # 5 varetas transversais na aba (paralelas a Y)
        for j in range(1, 6):
            t = j / 6.0
            rx = bx + side * dx_wing * t
            rz = frame_z + dz_wing * t
            hc.add_tube(f"Wing_Rod_{side:+.0f}_{j}", Vector((rx, -hd, rz)), Vector((rx, hd, rz)), 0.0042, col, mat_tube, vertices=10)

    # 3. Pernas dobráveis em X nos dois lados (conectadas ao quadro central e ao chão Z=0)
    leg_top_x = 0.34
    leg_bot_x = 0.42
    for sy in (-hd + 0.02, hd - 0.02):
        # Perna A: topo esquerdo -> base direita
        hc.add_tube(f"Leg_A_{sy:+.2f}", Vector((-leg_top_x, sy, frame_z)), Vector((leg_bot_x, sy, 0.012)), 0.010, col, mat_tube, vertices=14)
        # Perna B: topo direito -> base esquerda
        hc.add_tube(f"Leg_B_{sy:+.2f}", Vector((leg_top_x, sy, frame_z)), Vector((-leg_bot_x, sy, 0.012)), 0.010, col, mat_tube, vertices=14)
        # Pino de pivô no cruzamento central
        hc.add_cylinder(f"Pivot_{sy:+.2f}", (0.0, sy, frame_z * 0.46), 0.014, 0.024, col, mat_joint, rotation=(math.radians(90), 0.0, 0.0))

    # Travessas inferiores ligando as bases esquerda e direita (estabilidade no chão)
    for lx in (-leg_bot_x, leg_bot_x):
        hc.add_tube(f"Base_Bar_{lx:+.2f}", Vector((lx, -hd, 0.012)), Vector((lx, hd, 0.012)), 0.010, col, mat_tube, vertices=14)
        for sy in (-hd + 0.02, hd - 0.02):
            hc.add_box(f"Shoe_{lx:+.2f}_{sy:+.2f}", (lx, sy, 0.012), (0.036, 0.044, 0.024), col, mat_rubber, bevel_width=0.005)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Varal_Chao")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "varal_chao", elevation_deg=20.0)


if __name__ == "__main__":
    main()
