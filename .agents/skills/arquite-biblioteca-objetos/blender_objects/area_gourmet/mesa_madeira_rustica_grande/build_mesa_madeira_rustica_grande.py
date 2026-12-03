"""
Área Gourmet 08 — Mesa Grande de Madeira Maciça Rústica (2.40m x 1.05m x 0.78m)
Tampo espesso de pranchas de madeira de demolição/peroba com juntas marcadas,
pés robustos em cavalete X de madeira maciça com travessa central passante e cunhas.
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


def build_rustic_table(col, pal, prefix: str = "") -> None:
    W, D, H = 2.40, 1.04, 0.78
    top_t = 0.062

    mat_rustic = sr.make_wood(
        "Rustic_Demolition_Wood",
        color_light=(0.38, 0.22, 0.11, 1.0),
        color_dark=(0.18, 0.09, 0.04, 1.0),
        roughness=0.66,
        grain_scale=6.5,
    )
    mat_iron = pal["black_metal"]

    # 1. Tampo grosso em 4 pranchas maciças de madeira rústica com leve fresta entre pranchas
    n_planks = 4
    gap = 0.005
    pw = (D - (n_planks - 1) * gap) / n_planks
    for i in range(n_planks):
        py = -D * 0.5 + pw * 0.5 + i * (pw + gap)
        hc.add_box(f"{prefix}Plank_{i}", (0.0, py, H - top_t * 0.5), (W, pw, top_t), col, mat_rustic, bevel_width=0.006)

    # 2 travessas estruturais grossas sob o tampo (ligando as pranchas)
    for sx in (-0.82, 0.82):
        hc.add_box(f"{prefix}Apron_{sx:+.2f}", (sx, 0.0, H - top_t - 0.032), (0.11, D - 0.14, 0.064), col, mat_rustic, bevel_width=0.005)

    # 2. Pés robustos em cavalete X de madeira maciça nos dois lados
    leg_top_z = H - top_t - 0.03
    for side in (-1.0, 1.0):
        lx = side * 0.82
        # Sapata inferior de apoio no chão
        hc.add_box(f"{prefix}FootBeam_{side:+.0f}", (lx, 0.0, 0.042), (0.11, D - 0.16, 0.084), col, mat_rustic, bevel_width=0.006)
        # Duas vigas cruzadas em X ligando a sapata ao travessão superior
        hc.add_tube(f"{prefix}XLegA_{side:+.0f}", Vector((lx, -0.34, 0.065)), Vector((lx, 0.34, leg_top_z)), 0.052, col, mat_rustic, vertices=4)
        hc.add_tube(f"{prefix}XLegB_{side:+.0f}", Vector((lx, 0.34, 0.065)), Vector((lx, -0.34, leg_top_z)), 0.052, col, mat_rustic, vertices=4)
        # Chapa de ferro rústica no cruzamento do X
        hc.add_box(f"{prefix}IronBolt_{side:+.0f}", (lx, 0.0, (leg_top_z + 0.065) * 0.5), (0.115, 0.11, 0.11), col, mat_iron, bevel_width=0.004)

    # 3. Travessa longitudinal central maciça ligando os dois cavaletes + cunhas nas pontas
    beam_z = (leg_top_z + 0.065) * 0.5
    hc.add_box(f"{prefix}Center_Stretcher", (0.0, 0.0, beam_z), (1.88, 0.085, 0.095), col, mat_rustic, bevel_width=0.005)
    for side in (-1.0, 1.0):
        hc.add_box(f"{prefix}Wedge_{side:+.0f}", (side * 0.90, 0.0, beam_z), (0.028, 0.032, 0.16), col, mat_rustic, bevel_width=0.003, rotation=(0.0, math.radians(side * 8), 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Mesa_Madeira_Rustica_Grande")
    pal = hc.build_house_palette()
    build_rustic_table(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "mesa_madeira_rustica_grande", elevation_deg=18.0)


if __name__ == "__main__":
    main()
