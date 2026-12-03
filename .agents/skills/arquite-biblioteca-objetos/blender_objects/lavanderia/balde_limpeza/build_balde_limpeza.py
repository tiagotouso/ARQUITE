"""
Lavanderia 08 — Balde de Limpeza 15L com Alça Metálica e Pegador (0.34m x 0.34m x 0.33m)
Balde cilíndrico cônico em polipropileno azul-petróleo com parede espessa, borda superior
reforçada com nervura, alça semicircular em aço cromado com empunhadura anatômica branca
e alças laterais de encaixe.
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
    mat_bucket = sr.make_ceramic("Bucket_Blue", color=(0.11, 0.44, 0.62, 1.0), roughness=0.28, coat_weight=0.35)
    mat_grip = pal["porcelain"]
    mat_wire = pal["chrome"]

    # 1. Corpo cônico do balde por revolução (lathe) com parede real e borda reforçada
    bucket_profile = [
        (0.0, 0.0),
        (0.118, 0.0),
        (0.122, 0.012),
        (0.158, 0.275),
        (0.168, 0.285),
        (0.172, 0.305),
        (0.160, 0.308),
        (0.152, 0.280),
        (0.114, 0.014),
        (0.0, 0.014),
    ]
    hc.create_lathe_mesh("Bucket_Body", bucket_profile, 56, col, mat_bucket)

    # 2. Suportes laterais da alça (-X e +X)
    lug_z = 0.286
    for side in (-1.0, 1.0):
        hc.add_box(f"Handle_Lug_{side:+.0f}", (side * 0.168, 0.0, lug_z), (0.022, 0.032, 0.026), col, mat_bucket, bevel_width=0.004)
        hc.add_cylinder(f"Handle_Pin_{side:+.0f}", (side * 0.176, 0.0, lug_z), 0.006, 0.010, col, mat_wire, rotation=(0.0, math.radians(90), 0.0))

    # 3. Alça metálica semicircular inclinada levemente para frente (-Y) + empunhadura branca
    arc_r = 0.178
    tilt = math.radians(-22.0)  # levemente tombada para frente para visual natural
    n_seg = 20
    pts = []
    for i in range(n_seg + 1):
        ang = math.pi * (i / n_seg)  # 0 (+X) até pi (-X)
        x = math.cos(ang) * arc_r
        z_local = math.sin(ang) * arc_r
        y = math.sin(tilt) * z_local
        z = lug_z + math.cos(tilt) * z_local
        pts.append(Vector((x, y, z)))

    for i in range(n_seg):
        hc.add_tube(f"Bail_Seg_{i}", pts[i], pts[i + 1], 0.0042, col, mat_wire, vertices=12)

    # Empunhadura plástica branca no topo central da alça
    top_mid = pts[n_seg // 2]
    hc.add_cylinder(
        "Handle_Grip",
        (top_mid.x, top_mid.y, top_mid.z),
        0.011,
        0.095,
        col,
        mat_grip,
        rotation=(0.0, math.radians(90), 0.0),
        vertices=20,
        bevel_width=0.003,
    )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Balde_Limpeza")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "balde_limpeza", elevation_deg=22.0)


if __name__ == "__main__":
    main()
