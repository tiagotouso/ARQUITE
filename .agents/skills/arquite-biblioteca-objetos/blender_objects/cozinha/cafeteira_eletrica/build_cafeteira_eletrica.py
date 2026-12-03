"""
12 — Cafeteira Elétrica de Bancada (0.20m x 0.24m x 0.32m)
Base com placa aquecedora em inox, torre do reservatório de água com visor de nível,
cabeçote porta-filtro, jarra de vidro com café, alça ergonômica e botão luminoso.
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
    # 1. Base inferior + placa aquecedora frontal (jarra em -Y, torre em +Y)
    kc.add_box("Base_Main", (0.0, 0.0, 0.022), (0.19, 0.24, 0.044), col, pal["black_plastic"], bevel_width=0.008)
    kc.add_cylinder("Warming_Plate", (0.0, -0.042, 0.046), 0.068, 0.008, col, pal["inox"], bevel_width=0.002)
    # Botão liga/desliga luminoso vermelho na lateral frontal da base
    kc.add_box("Power_Switch", (0.068, -0.118, 0.024), (0.022, 0.010, 0.014), col, pal["led_red"], bevel_width=0.002)

    # 2. Torre traseira do reservatório (em +Y)
    kc.add_box("Tower_Body", (0.0, 0.072, 0.175), (0.175, 0.092, 0.275), col, pal["black_plastic"], bevel_width=0.010)
    kc.add_box("Tower_Inox_Trim", (0.0, 0.026, 0.175), (0.145, 0.006, 0.24), col, pal["inox"], bevel_width=0.002)
    # Visor lateral de nível de água (em +X)
    kc.add_box("Water_Gauge", (0.088, 0.072, 0.18), (0.006, 0.022, 0.18), col, pal["glass"], bevel_width=0.001)

    # 3. Cabeçote superior / porta-filtro avançando sobre a jarra (-Y)
    kc.add_box("Brew_Head", (0.0, -0.022, 0.268), (0.175, 0.185, 0.095), col, pal["black_plastic"], bevel_width=0.010)
    kc.add_box("Brew_Head_Inox", (0.0, -0.114, 0.272), (0.155, 0.008, 0.055), col, pal["inox"], bevel_width=0.002)
    kc.add_cylinder("Filter_Basket_Rim", (0.0, -0.042, 0.215), 0.060, 0.026, col, pal["black_plastic"], bevel_width=0.003)

    # 4. Jarra de vidro com café dentro
    jar_y = -0.042
    jar_profile = [
        (0.0, 0.051),
        (0.056, 0.051),
        (0.068, 0.075),
        (0.072, 0.115),
        (0.064, 0.165),
        (0.056, 0.185),
        (0.053, 0.185),
        (0.060, 0.162),
        (0.067, 0.115),
        (0.063, 0.078),
        (0.052, 0.056),
        (0.0, 0.056),
    ]
    kc.create_lathe_mesh("Glass_Carafe", jar_profile, 48, col, pal["glass"], location=(0.0, jar_y, 0.0), subsurf=True)

    # Café escuro dentro da jarra
    mat_coffee = sr.make_ceramic("Coffee_Dark", color=(0.035, 0.015, 0.008, 1.0), roughness=0.05, coat_weight=0.9)
    coffee_profile = [
        (0.0, 0.057),
        (0.051, 0.057),
        (0.062, 0.078),
        (0.065, 0.115),
        (0.062, 0.135),
        (0.0, 0.135),
    ]
    kc.create_lathe_mesh("Carafe_Coffee", coffee_profile, 40, col, mat_coffee, location=(0.0, jar_y, 0.0))

    # Colar e tampa preta da jarra
    kc.add_cylinder("Carafe_Lid", (0.0, jar_y, 0.190), 0.059, 0.022, col, pal["black_plastic"], bevel_width=0.004)
    # Alça ergonômica da jarra (apontando para -Y)
    c_data = bpy.data.curves.new("Carafe_Handle_Curve", type="CURVE")
    c_data.dimensions = "3D"
    c_data.bevel_depth = 0.008
    c_data.bevel_resolution = 8
    c_data.use_fill_caps = True
    sp = c_data.splines.new("BEZIER")
    pts = [
        (Vector((0.0, jar_y - 0.055, 0.185)), Vector((0.0, jar_y - 0.045, 0.186)), Vector((0.0, jar_y - 0.095, 0.182))),
        (Vector((0.0, jar_y - 0.105, 0.125)), Vector((0.0, jar_y - 0.108, 0.155)), Vector((0.0, jar_y - 0.102, 0.095))),
        (Vector((0.0, jar_y - 0.065, 0.078)), Vector((0.0, jar_y - 0.092, 0.076)), Vector((0.0, jar_y - 0.055, 0.080))),
    ]
    sp.bezier_points.add(len(pts) - 1)
    for i, (co, hl, hr) in enumerate(pts):
        bp = sp.bezier_points[i]
        bp.co, bp.handle_left, bp.handle_right = co, hl, hr
    handle = bpy.data.objects.new("Carafe_Handle", c_data)
    col.objects.link(handle)
    sr.assign_material(handle, pal["black_plastic"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Cafeteira_Eletrica")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "cafeteira_eletrica", elevation_deg=18.0)


if __name__ == "__main__":
    main()
