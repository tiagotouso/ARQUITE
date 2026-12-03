"""
Quadro Decorativo 03 — Arte Botânica Escandinava em Relevo (0.66m x 0.04m x 0.90m)
Formato vertical com moldura caixa em madeira freijó, passe-partout linho claro,
ramo botânico em relevo com folhas estilizadas em verde-sálvia, verde-musgo e detalhes dourados.
"""

from __future__ import annotations

import math
import os
import sys

from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
OBJS_DIR = os.path.abspath(os.path.join(SALA_DIR, ".."))
for p in (SALA_DIR, OBJS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import house_common as hc  # noqa: E402
import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, H, D = 0.66, 0.90, 0.038
    fw = 0.030
    iw, ih = W - 2 * fw, H - 2 * fw

    mat_bg = sr.make_ceramic("Art_Linen_Bg", color=(0.93, 0.91, 0.86, 1.0), roughness=0.78, coat_weight=0.0)
    mat_sage = sr.make_ceramic("Art_Leaf_Sage", color=(0.36, 0.48, 0.36, 1.0), roughness=0.62, coat_weight=0.04)
    mat_moss = sr.make_ceramic("Art_Leaf_Moss", color=(0.18, 0.32, 0.22, 1.0), roughness=0.60, coat_weight=0.04)
    mat_gold = sr.make_metal("Art_Gold_Accent", color=(0.86, 0.68, 0.26, 1.0), roughness=0.25, brushed=True)

    # 1. Moldura em madeira freijó
    sc.add_box("Frame_Top", (0.0, 0.0, H - fw * 0.5), (W, D, fw), col, pal["wood"], bevel_width=0.0025)
    sc.add_box("Frame_Bot", (0.0, 0.0, fw * 0.5), (W, D, fw), col, pal["wood"], bevel_width=0.0025)
    sc.add_box("Frame_L", (-W * 0.5 + fw * 0.5, 0.0, H * 0.5), (fw, D, ih + 0.002), col, pal["wood"], bevel_width=0.0025)
    sc.add_box("Frame_R", (W * 0.5 - fw * 0.5, 0.0, H * 0.5), (fw, D, ih + 0.002), col, pal["wood"], bevel_width=0.0025)

    # 2. Fundo MDF + gancho traseiro
    sc.add_box("Back_MDF", (0.0, D * 0.5 - 0.005, H * 0.5), (iw + 0.01, 0.008, ih + 0.01), col, pal["back_mdf"], bevel_width=0.001)
    sc.add_box("Back_Hanger", (0.0, D * 0.5 + 0.002, H - 0.08), (0.065, 0.006, 0.018), col, pal["chrome"], bevel_width=0.001)

    # 3. Base linho + arco bege suave + ramo botânico com folhas em relevo (-Y)
    sc.add_box("Canvas_Base", (0.0, -0.002, H * 0.5), (iw, 0.006, ih), col, mat_bg, bevel_width=0.001)
    sc.add_cylinder("Art_Halo", (0.0, -0.0055, H * 0.52), 0.20, 0.003, col, sr.make_ceramic("Art_Sand", color=(0.86, 0.80, 0.72, 1.0), roughness=0.75, coat_weight=0.0), rotation=(math.radians(90), 0.0, 0.0), vertices=48)

    # Haste principal arqueada
    stem_pts = [
        Vector((-0.04, -0.009, 0.14)),
        Vector((-0.02, -0.009, 0.34)),
        Vector((0.02, -0.009, 0.56)),
        Vector((0.05, -0.009, 0.76)),
    ]
    for i in range(len(stem_pts) - 1):
        hc.add_tube(f"Art_Stem_{i}", stem_pts[i], stem_pts[i + 1], 0.0055, col, mat_gold, vertices=10)

    # Folhas ovais alternadas em relevo
    leaves = [
        ((-0.09, -0.009, 0.28), 38, mat_moss, (0.085, 0.005, 0.042)),
        ((0.08, -0.009, 0.36), -36, mat_sage, (0.095, 0.005, 0.046)),
        ((-0.08, -0.009, 0.46), 34, mat_sage, (0.100, 0.005, 0.048)),
        ((0.10, -0.009, 0.54), -32, mat_moss, (0.092, 0.005, 0.044)),
        ((-0.05, -0.009, 0.63), 30, mat_moss, (0.082, 0.005, 0.040)),
        ((0.11, -0.009, 0.69), -26, mat_sage, (0.075, 0.005, 0.036)),
        ((0.06, -0.009, 0.79), 78, mat_moss, (0.070, 0.005, 0.034)),
    ]
    for idx, (pos, deg, l_mat, dims) in enumerate(leaves):
        obj_cyl = sc.add_cylinder(
            f"Art_Leaf_{idx}",
            pos,
            dims[0],
            dims[1],
            col,
            l_mat,
            rotation=(math.radians(90), math.radians(deg), 0.0),
            vertices=32,
        )
        obj_cyl.scale = (1.0, 0.48, 1.0)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Quadro_Botanico_Folhas")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "quadro_botanico_folhas", elevation_deg=10.0)


if __name__ == "__main__":
    main()
