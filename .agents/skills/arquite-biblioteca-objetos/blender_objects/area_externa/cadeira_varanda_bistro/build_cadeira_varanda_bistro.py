"""
Cadeira Varanda Bistrô (0.42m x 0.44m x 0.83m)
Cadeira bistrô individual voltada para -Y: assento redondo em madeira freijó,
aro estrutural metálico sob o assento, 4 pernas em aço preto fosco com travessas
inferiores e sapatas de borracha, e encosto em madeira apoiado em 2 hastes traseiras.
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
    seat_z = 0.45

    # 1. Assento redondo em madeira + aro estrutural metálico sob o assento
    hc.add_cylinder("Seat_Wood", (0.0, 0.0, seat_z), 0.195, 0.026, col, pal["wood"], vertices=48, bevel_width=0.005)
    hc.add_cylinder("Seat_Subframe", (0.0, 0.0, seat_z - 0.019), 0.155, 0.014, col, pal["black_metal"], vertices=36, bevel_width=0.002)

    # 2. 4 Pernas levemente abertas para fora + sapatas de borracha + travessas de reforço
    leg_specs = [
        ("FL", Vector((-0.125, -0.125, seat_z - 0.018)), Vector((-0.165, -0.165, 0.010))),
        ("FR", Vector((0.125, -0.125, seat_z - 0.018)), Vector((0.165, -0.165, 0.010))),
        ("BL", Vector((-0.125, 0.125, seat_z - 0.018)), Vector((-0.165, 0.165, 0.010))),
        ("BR", Vector((0.125, 0.125, seat_z - 0.018)), Vector((0.165, 0.165, 0.010))),
    ]
    mid_pts = {}
    for label, p_top, p_bot in leg_specs:
        hc.add_tube(f"Leg_{label}", p_top, p_bot, 0.011, col, pal["black_metal"], vertices=16)
        hc.add_cylinder(f"Leg_Pad_{label}", (p_bot.x, p_bot.y, 0.006), 0.013, 0.012, col, pal["rubber"], vertices=16)
        mid_pts[label] = p_bot.lerp(p_top, 0.34)

    # Travessas em H ligando as 4 pernas
    hc.add_tube("Stretcher_L", mid_pts["FL"], mid_pts["BL"], 0.0075, col, pal["black_metal"], vertices=12)
    hc.add_tube("Stretcher_R", mid_pts["FR"], mid_pts["BR"], 0.0075, col, pal["black_metal"], vertices=12)
    hc.add_tube("Stretcher_Cross", mid_pts["FL"].lerp(mid_pts["BL"], 0.5), mid_pts["FR"].lerp(mid_pts["BR"], 0.5), 0.0075, col, pal["black_metal"], vertices=12)

    # 3. 2 Hastes traseiras (+Y, pois a frente da cadeira é -Y) ligadas ao sub-quadro + encosto em madeira
    for side_lbl, sx in (("L", -0.115), ("R", 0.115)):
        p0 = Vector((sx, 0.135, seat_z - 0.018))
        p1 = Vector((sx, 0.178, seat_z + 0.02))
        p2 = Vector((sx, 0.198, seat_z + 0.37))
        hc.add_tube(f"BackPost_Low_{side_lbl}", p0, p1, 0.0095, col, pal["black_metal"], vertices=14)
        hc.add_tube(f"BackPost_Up_{side_lbl}", p1, p2, 0.0095, col, pal["black_metal"], vertices=14)

    # Encosto em madeira freijó (frente voltada para -Y)
    hc.add_box(
        "Backrest_Wood",
        (0.0, 0.188, seat_z + 0.31),
        (0.35, 0.024, 0.135),
        col,
        pal["wood"],
        bevel_width=0.006,
        rotation=(math.radians(4.0), 0.0, 0.0),
    )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Cadeira_Varanda_Bistro")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "cadeira_varanda_bistro", elevation_deg=20.0)


if __name__ == "__main__":
    main()
