"""
13 — Liquidificador (0.19m x 0.19m x 0.41m)
Base motorizada em inox e preto fosco, seletor giratório frontal de velocidades,
pés de borracha, copo transparente cônico com alça lateral, lâminas em inox e
tampa preta com dosador central.
"""

from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COZINHA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if COZINHA_DIR not in sys.path:
    sys.path.insert(0, COZINHA_DIR)

import kitchen_common as kc  # noqa: E402
from kitchen_common import sr  # noqa: E402


def build(col, pal) -> None:
    # 1. 4 Pés de borracha
    for i in range(4):
        ang = math.radians(45 + i * 90)
        kc.add_cylinder(f"Foot_{i}", (math.cos(ang) * 0.068, math.sin(ang) * 0.068, 0.006), 0.014, 0.012, col, pal["rubber"])

    # 2. Base motorizada por revolução (cônica suave em inox + colar preto)
    base_profile = [
        (0.0, 0.012),
        (0.088, 0.012),
        (0.092, 0.025),
        (0.086, 0.095),
        (0.076, 0.145),
        (0.070, 0.158),
        (0.0, 0.158),
    ]
    kc.create_lathe_mesh("Motor_Base", base_profile, 48, col, pal["inox"], subsurf=True)
    kc.add_cylinder("Motor_Collar", (0.0, 0.0, 0.168), 0.072, 0.026, col, pal["black_plastic"], bevel_width=0.004)

    # 3. Seletor giratório frontal em -Y
    kc.add_cylinder("Dial_Ring", (0.0, -0.086, 0.082), 0.028, 0.016, col, pal["black_plastic"], rotation=(math.radians(90), 0.0, 0.0), bevel_width=0.003)
    kc.add_cylinder("Dial_Knob", (0.0, -0.096, 0.082), 0.022, 0.016, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0), bevel_width=0.002)

    # 4. Copo transparente com espessura real
    jar_profile = [
        (0.0, 0.180),
        (0.062, 0.180),
        (0.068, 0.220),
        (0.080, 0.310),
        (0.086, 0.382),
        (0.083, 0.385),
        (0.080, 0.382),
        (0.074, 0.310),
        (0.062, 0.220),
        (0.056, 0.188),
        (0.0, 0.188),
    ]
    kc.create_lathe_mesh("Blender_Jar", jar_profile, 36, col, pal["glass"])

    # Lâminas internas em aço inox
    kc.add_cylinder("Blade_Hub", (0.0, 0.0, 0.200), 0.014, 0.024, col, pal["chrome"])
    for b_idx, ang in enumerate((0, 90)):
        kc.add_box(
            f"Blade_{b_idx}",
            (0.0, 0.0, 0.205 + b_idx * 0.006),
            (0.082, 0.012, 0.003),
            col,
            pal["chrome"],
            bevel_width=0.0005,
            rotation=(math.radians(15), 0.0, math.radians(ang)),
        )

    # 5. Alça lateral do copo em +X
    c_data = bpy.data.curves.new("Jar_Handle_Curve", type="CURVE")
    c_data.dimensions = "3D"
    c_data.bevel_depth = 0.009
    c_data.bevel_resolution = 8
    c_data.use_fill_caps = True
    sp = c_data.splines.new("BEZIER")
    pts = [
        (Vector((0.082, 0.0, 0.365)), Vector((0.072, 0.0, 0.366)), Vector((0.125, 0.0, 0.360))),
        (Vector((0.132, 0.0, 0.290)), Vector((0.136, 0.0, 0.325)), Vector((0.128, 0.0, 0.250))),
        (Vector((0.068, 0.0, 0.215)), Vector((0.105, 0.0, 0.215)), Vector((0.060, 0.0, 0.218))),
    ]
    sp.bezier_points.add(len(pts) - 1)
    for i, (co, hl, hr) in enumerate(pts):
        bp = sp.bezier_points[i]
        bp.co, bp.handle_left, bp.handle_right = co, hl, hr
    handle = bpy.data.objects.new("Jar_Handle", c_data)
    col.objects.link(handle)
    sr.assign_material(handle, pal["black_plastic"])

    # 6. Tampa preta + copo dosador central transparente
    kc.add_cylinder("Lid_Main", (0.0, 0.0, 0.390), 0.089, 0.022, col, pal["black_plastic"], vertices=40, bevel_width=0.005)
    kc.add_cylinder("Lid_Dosador", (0.0, 0.0, 0.408), 0.032, 0.024, col, pal["glass"], vertices=32, bevel_width=0.004)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Liquidificador")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "liquidificador", elevation_deg=18.0)


if __name__ == "__main__":
    main()
