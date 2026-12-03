"""
04 — Coifa de Parede Piramidal Inox (0.60m x 0.48m x 0.85m)
Base retangular em inox com painel frontal de botões, corpo piramidal chanfrado,
chaminé telescópica vertical, filtros metálicos inferiores com trava e 2 spots LED.
"""

from __future__ import annotations

import os
import sys

import bmesh
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COZINHA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if COZINHA_DIR not in sys.path:
    sys.path.insert(0, COZINHA_DIR)

import kitchen_common as kc  # noqa: E402
from kitchen_common import sr  # noqa: E402


def add_frustum(
    name: str,
    w_bot: float,
    d_bot: float,
    w_top: float,
    d_top: float,
    z0: float,
    z1: float,
    y_offset_top: float,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    hb_w, hb_d = w_bot * 0.5, d_bot * 0.5
    ht_w, ht_d = w_top * 0.5, d_top * 0.5

    v0 = bm.verts.new((-hb_w, -hb_d, z0))
    v1 = bm.verts.new((hb_w, -hb_d, z0))
    v2 = bm.verts.new((hb_w, hb_d, z0))
    v3 = bm.verts.new((-hb_w, hb_d, z0))

    v4 = bm.verts.new((-ht_w, y_offset_top - ht_d, z1))
    v5 = bm.verts.new((ht_w, y_offset_top - ht_d, z1))
    v6 = bm.verts.new((ht_w, y_offset_top + ht_d, z1))
    v7 = bm.verts.new((-ht_w, y_offset_top + ht_d, z1))

    bm.faces.new((v0, v3, v2, v1))
    bm.faces.new((v4, v5, v6, v7))
    bm.faces.new((v0, v1, v5, v4))
    bm.faces.new((v1, v2, v6, v5))
    bm.faces.new((v2, v3, v7, v6))
    bm.faces.new((v3, v0, v4, v7))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    sr.add_bevel(obj, width=0.004, segments=3)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)
    return obj


def build(col, pal) -> None:
    W, D = 0.60, 0.48
    base_h = 0.068
    pyr_h = 0.22
    chim_w, chim_d, chim_h = 0.23, 0.20, 0.56
    chim_y = D * 0.5 - chim_d * 0.5 - 0.01

    # 1. Base retangular da coifa
    kc.add_box(
        "Hood_Base",
        (0.0, 0.0, base_h * 0.5),
        (W, D, base_h),
        col,
        pal["inox"],
        bevel_width=0.003,
    )

    # 2. Corpo piramidal (tronco de pirâmide alinhado à parede traseira +Y)
    add_frustum(
        "Hood_Pyramid",
        w_bot=W - 0.004,
        d_bot=D - 0.004,
        w_top=chim_w + 0.012,
        d_top=chim_d + 0.012,
        z0=base_h,
        z1=base_h + pyr_h,
        y_offset_top=chim_y,
        col=col,
        mat=pal["inox"],
    )

    # 3. Chaminé telescópica em 2 estágios com fendas de exaustão laterais
    kc.add_box(
        "Chimney_Lower",
        (0.0, chim_y, base_h + pyr_h + chim_h * 0.30),
        (chim_w, chim_d, chim_h * 0.62),
        col,
        pal["inox"],
        bevel_width=0.003,
    )
    kc.add_box(
        "Chimney_Upper",
        (0.0, chim_y + 0.002, base_h + pyr_h + chim_h * 0.76),
        (chim_w - 0.010, chim_d - 0.008, chim_h * 0.48),
        col,
        pal["inox"],
        bevel_width=0.0025,
    )
    # Fendas de ventilação no topo das laterais da chaminé
    for side in (-1.0, 1.0):
        for s_idx in range(5):
            sz = base_h + pyr_h + chim_h - 0.10 + s_idx * 0.016
            kc.add_box(
                f"Chimney_Vent_{side}_{s_idx}",
                (side * ((chim_w - 0.010) * 0.5 + 0.001), chim_y, sz),
                (0.003, 0.11, 0.006),
                col,
                pal["black_plastic"],
                bevel_width=0.0,
            )

    # 4. Painel frontal de botões (em -Y)
    kc.add_box(
        "Front_Control_Strip",
        (0.0, -D * 0.5 - 0.002, base_h * 0.5),
        (0.24, 0.006, 0.032),
        col,
        pal["dark_glass"],
        bevel_width=0.0015,
    )
    for b_idx in range(5):
        bx = -0.08 + b_idx * 0.04
        kc.add_cylinder(
            f"Hood_Btn_{b_idx}",
            (bx, -D * 0.5 - 0.006, base_h * 0.5),
            radius=0.008,
            depth=0.006,
            col=col,
            mat=pal["chrome"],
            rotation=(1.5708, 0.0, 0.0),
        )

    # 5. Filtros metálicos inferiores + 2 spots de LED quente
    for f_idx, fx in enumerate((-0.14, 0.14)):
        kc.add_box(
            f"Grease_Filter_{f_idx}",
            (fx, 0.02, 0.004),
            (0.25, 0.34, 0.010),
            col,
            pal["gray_plastic"],
            bevel_width=0.0015,
        )
        kc.add_box(
            f"Filter_Latch_{f_idx}",
            (fx, -0.13, 0.001),
            (0.035, 0.014, 0.006),
            col,
            pal["black_plastic"],
            bevel_width=0.001,
        )
    for l_idx, lx in enumerate((-0.20, 0.20)):
        kc.add_cylinder(
            f"LED_Spot_{l_idx}",
            (lx, -D * 0.5 + 0.055, 0.002),
            radius=0.022,
            depth=0.006,
            col=col,
            mat=pal["led_warm"],
        )

    # 6. Suporte traseiro de fixação na parede (180°)
    kc.add_box(
        "Wall_Mount_Bracket",
        (0.0, D * 0.5 + 0.004, base_h + 0.06),
        (W - 0.12, 0.008, 0.045),
        col,
        pal["gray_plastic"],
        bevel_width=0.001,
    )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Coifa_Parede")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "coifa_parede", elevation_deg=16.0)


if __name__ == "__main__":
    main()
