"""
11 — Banqueta Alta para Bancada/Ilha (0.40m x 0.42m x 0.94m, assento 0.68m)
Pernas inclinadas em madeira freijó, apoio para pés perimetral em metal preto fosco,
assento estofado arredondado em linho bege e encosto baixo curvo em madeira.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COZINHA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if COZINHA_DIR not in sys.path:
    sys.path.insert(0, COZINHA_DIR)

import kitchen_common as kc  # noqa: E402
from kitchen_common import sr  # noqa: E402


def build(col, pal) -> None:
    seat_z = 0.68
    seat_r = 0.185
    leg_tilt = math.radians(7.0)

    # 1. 4 Pernas inclinadas para fora em madeira freijó + sapatas alinhadas
    r_mid = 0.155
    for idx, ang_deg in enumerate((45, 135, 225, 315)):
        rad = math.radians(ang_deg)
        cx = math.cos(rad) * r_mid
        cy = math.sin(rad) * r_mid
        # Inclinação radial abrindo a base (-Z) para fora
        rx = math.sin(rad) * leg_tilt
        ry = -math.cos(rad) * leg_tilt
        kc.add_cylinder(
            f"Leg_{idx}",
            (cx, cy, seat_z * 0.5),
            radius=0.017,
            depth=seat_z + 0.01,
            col=col,
            mat=pal["wood"],
            rotation=(rx, ry, 0.0),
            bevel_width=0.002,
        )
        r_bot = r_mid + math.sin(leg_tilt) * (seat_z * 0.5)
        kc.add_cylinder(
            f"Leg_Pad_{idx}",
            (math.cos(rad) * r_bot, math.sin(rad) * r_bot, 0.005),
            radius=0.016,
            depth=0.010,
            col=col,
            mat=pal["rubber"],
        )

    # 2. Aro metálico preto de apoio para os pés (encaixado exatamente nas 4 pernas em z = 0.24)
    import bpy
    r_ring = r_mid + math.sin(leg_tilt) * (seat_z * 0.5 - 0.24)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=r_ring,
        minor_radius=0.009,
        major_segments=48,
        minor_segments=14,
        location=(0.0, 0.0, 0.24),
    )
    ring = bpy.context.active_object
    ring.name = "Footrest_Ring"
    sr.link_to_collection(ring, col)
    sr.smooth_object(ring)
    sr.assign_material(ring, pal["black_metal"])

    # 3. Base de madeira sob o assento + Assento estofado redondo
    kc.add_cylinder("Seat_Base_Wood", (0.0, 0.0, seat_z - 0.015), seat_r * 0.96, 0.026, col, pal["wood"], bevel_width=0.004)
    kc.add_cylinder("Seat_Cushion", (0.0, 0.0, seat_z + 0.024), seat_r, 0.056, col, pal["fabric"], vertices=40, bevel_width=0.018)

    # 4. Encosto baixo em madeira (2 suportes em metal preto + travessa curva traseira em +Y)
    back_tilt = math.radians(-10.0)
    for sx_i, sx in enumerate((-0.11, 0.11)):
        kc.add_box(
            f"Back_Support_{sx_i}",
            (sx, 0.165, seat_z + 0.11),
            (0.022, 0.018, 0.22),
            col,
            pal["black_metal"],
            bevel_width=0.002,
            rotation=(back_tilt, 0.0, 0.0),
        )
    kc.add_box(
        "Backrest_Wood",
        (0.0, 0.185, seat_z + 0.21),
        (0.36, 0.028, 0.105),
        col,
        pal["wood"],
        bevel_width=0.008,
        bevel_segments=4,
        rotation=(back_tilt, 0.0, 0.0),
    )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Banqueta_Alta")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "banqueta_alta", elevation_deg=18.0)


if __name__ == "__main__":
    main()
