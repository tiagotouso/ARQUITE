"""
Área Gourmet 09 — Cadeira de Madeira Maciça Rústica (0.46m x 0.48m x 0.94m)
Cadeira rústica em madeira de demolição combinando com a mesa grande: pernas quadradas
robustas, travessas de reforço, assento maciço chanfrado e encosto em X característico.
Frente em -Y.
"""

from __future__ import annotations

import math
import os
import sys

from mathutils import Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build_rustic_chair(
    col,
    pal,
    prefix: str = "",
    offset: tuple[float, float, float] = (0.0, 0.0, 0.0),
    yaw_deg: float = 0.0,
) -> None:
    mat_rustic = sr.make_wood(
        "Rustic_Demolition_Wood",
        color_light=(0.38, 0.22, 0.11, 1.0),
        color_dark=(0.18, 0.09, 0.04, 1.0),
        roughness=0.66,
        grain_scale=6.5,
    )

    rot_m = Matrix.Translation(offset) @ Matrix.Rotation(math.radians(yaw_deg), 4, "Z")

    def xform(obj) -> None:
        obj.matrix_world = rot_m @ obj.matrix_world

    seat_z = 0.46
    W, D = 0.45, 0.44
    hw, hd = W * 0.5, D * 0.5

    # 1. Assento maciço chanfrado
    seat = hc.add_box(f"{prefix}Seat", (0.0, 0.0, seat_z), (W, D, 0.036), col, mat_rustic, bevel_width=0.006)
    xform(seat)

    # 2. 4 pernas robustas (dianteiras até o assento, traseiras sobem até o topo do encosto)
    for sx in (-hw + 0.04, hw - 0.04):
        fl = hc.add_box(f"{prefix}FLeg_{sx:+.2f}", (sx, -hd + 0.04, seat_z * 0.5), (0.044, 0.044, seat_z), col, mat_rustic, bevel_width=0.004)
        xform(fl)
        bl = hc.add_box(f"{prefix}BLeg_{sx:+.2f}", (sx, hd - 0.035, 0.47), (0.044, 0.044, 0.94), col, mat_rustic, bevel_width=0.004, rotation=(math.radians(-4.0), 0.0, 0.0))
        xform(bl)

    # Travessas laterais e frontal entre as pernas
    for sx in (-hw + 0.04, hw - 0.04):
        st = hc.add_box(f"{prefix}SideStr_{sx:+.2f}", (sx, 0.0, 0.18), (0.028, D - 0.09, 0.034), col, mat_rustic, bevel_width=0.003)
        xform(st)
    fs = hc.add_box(f"{prefix}FrontStr", (0.0, -hd + 0.04, 0.18), (W - 0.09, 0.028, 0.034), col, mat_rustic, bevel_width=0.003)
    xform(fs)
    bs = hc.add_box(f"{prefix}BackStr", (0.0, hd - 0.04, 0.18), (W - 0.09, 0.028, 0.034), col, mat_rustic, bevel_width=0.003)
    xform(bs)

    # 3. Encosto rústico com travessa superior larga + X central
    top_rail = hc.add_box(f"{prefix}TopRail", (0.0, hd - 0.005, 0.895), (W - 0.02, 0.032, 0.085), col, mat_rustic, bevel_width=0.005, rotation=(math.radians(-4.0), 0.0, 0.0))
    xform(top_rail)
    low_rail = hc.add_box(f"{prefix}LowRail", (0.0, hd - 0.030, 0.54), (W - 0.07, 0.028, 0.040), col, mat_rustic, bevel_width=0.004, rotation=(math.radians(-4.0), 0.0, 0.0))
    xform(low_rail)

    # Cruz em X no encosto
    p_bl = rot_m @ Vector((-hw + 0.055, hd - 0.028, 0.54))
    p_br = rot_m @ Vector((hw - 0.055, hd - 0.028, 0.54))
    p_tl = rot_m @ Vector((-hw + 0.055, hd - 0.008, 0.87))
    p_tr = rot_m @ Vector((hw - 0.055, hd - 0.008, 0.87))
    hc.add_tube(f"{prefix}BackX_1", p_bl, p_tr, 0.017, col, mat_rustic, vertices=4)
    hc.add_tube(f"{prefix}BackX_2", p_br, p_tl, 0.017, col, mat_rustic, vertices=4)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Cadeira_Madeira_Rustica")
    pal = hc.build_house_palette()
    build_rustic_chair(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "cadeira_madeira_rustica", elevation_deg=18.0)


if __name__ == "__main__":
    main()
