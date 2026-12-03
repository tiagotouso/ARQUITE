"""
05 — Bicicleta Mountain Bike / Urbana (0.64m x 1.72m x 1.04m)
Quadro triangular em alumínio azul-petróleo, garfo dianteiro com suspensão,
2 rodas aro 29" com pneus, aros metálicos, discos de freio e raios, guidão largo
com manoplas, selim ergonômico, coroa, pedivela e pedais. Frente aponta para -Y.
"""

from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GARAGEM_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if GARAGEM_DIR not in sys.path:
    sys.path.insert(0, GARAGEM_DIR)

import garagem_common as gc  # noqa: E402
from garagem_common import sr  # noqa: E402


def add_tube(name: str, p1: Vector, p2: Vector, radius: float, col, mat) -> None:
    vec = p2 - p1
    length = vec.length
    mid = (p1 + p2) * 0.5
    rot = vec.to_track_quat("Z", "Y").to_euler()
    gc.add_cylinder(name, (mid.x, mid.y, mid.z), radius, length, col, mat, rotation=(rot.x, rot.y, rot.z), vertices=20)


def add_bike_wheel(name_prefix: str, cy: float, radius: float, col, pal) -> None:
    # Pneu (torus orientado no plano YZ)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius - 0.026,
        minor_radius=0.026,
        major_segments=56,
        minor_segments=16,
        location=(0.0, cy, radius),
        rotation=(0.0, math.radians(90), 0.0),
    )
    tire = bpy.context.active_object
    tire.name = f"{name_prefix}_Tire"
    sr.link_to_collection(tire, col)
    sr.smooth_object(tire)
    sr.assign_material(tire, pal["tire"])

    # Aro metálico interno
    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius - 0.052,
        minor_radius=0.012,
        major_segments=56,
        minor_segments=12,
        location=(0.0, cy, radius),
        rotation=(0.0, math.radians(90), 0.0),
    )
    rim = bpy.context.active_object
    rim.name = f"{name_prefix}_Rim"
    sr.link_to_collection(rim, col)
    sr.smooth_object(rim)
    sr.assign_material(rim, pal["dark_alloy"])

    # Cubo central + disco de freio
    gc.add_cylinder(f"{name_prefix}_Hub", (0.0, cy, radius), 0.020, 0.11, col, pal["black_metal"], rotation=(0.0, math.radians(90), 0.0))
    gc.add_cylinder(f"{name_prefix}_Disc", (-0.042, cy, radius), 0.085, 0.004, col, pal["brake_disc"], rotation=(0.0, math.radians(90), 0.0))

    # 12 raios finos
    for i in range(12):
        ang = math.radians(i * 30)
        p_out = Vector((0.0, cy + math.cos(ang) * (radius - 0.056), radius + math.sin(ang) * (radius - 0.056)))
        add_tube(f"{name_prefix}_Spoke_{i}", Vector((0.0, cy, radius)), p_out, 0.0022, col, pal["chrome"])


def build(col, pal) -> None:
    R = 0.34  # raio da roda
    y_front = -0.54
    y_rear = 0.54
    paint = pal["paint_bike_teal"]

    # 1. Rodas dianteira (-Y) e traseira (+Y)
    add_bike_wheel("Front_Wheel", y_front, R, col, pal)
    add_bike_wheel("Rear_Wheel", y_rear, R, col, pal)

    # 2. Pontos-chave do quadro
    p_bb = Vector((0.0, 0.06, 0.30))        # movimento central (pedivela)
    p_seat_top = Vector((0.0, 0.18, 0.74))  # topo do tubo do selim
    p_head_bot = Vector((0.0, -0.36, 0.62)) # base da caixa de direção
    p_head_top = Vector((0.0, -0.32, 0.78)) # topo da caixa de direção
    p_rear_axle = Vector((0.0, y_rear, R))
    p_front_axle = Vector((0.0, y_front, R))

    # Triângulo principal do quadro
    add_tube("Frame_SeatTube", p_bb, p_seat_top, 0.018, col, paint)
    add_tube("Frame_DownTube", p_bb, p_head_bot, 0.022, col, paint)
    add_tube("Frame_TopTube", p_seat_top, p_head_top, 0.017, col, paint)
    add_tube("Frame_HeadTube", p_head_bot, p_head_top, 0.022, col, paint)

    # Triângulo traseiro (chainstays + seatstays duplos)
    for side in (-1.0, 1.0):
        ax = Vector((side * 0.055, y_rear, R))
        add_tube(f"Chainstay_{side}", Vector((side * 0.025, p_bb.y, p_bb.z)), ax, 0.011, col, paint)
        add_tube(f"Seatstay_{side}", Vector((side * 0.020, p_seat_top.y, p_seat_top.z - 0.04)), ax, 0.010, col, paint)

    # 3. Garfo dianteiro duplo com suspensão
    for side in (-1.0, 1.0):
        top_f = Vector((side * 0.052, p_head_bot.y, p_head_bot.z))
        bot_f = Vector((side * 0.055, p_front_axle.y, p_front_axle.z))
        add_tube(f"Fork_Leg_{side}", top_f, bot_f, 0.015, col, pal["black_metal"])
    gc.add_box("Fork_Crown", (0.0, p_head_bot.y, p_head_bot.z), (0.125, 0.036, 0.032), col, pal["black_metal"], bevel_width=0.004)

    # 4. Mesa + Guidão largo + Manoplas pretas
    p_stem = Vector((0.0, -0.34, 0.88))
    add_tube("Steerer_Tube", p_head_top, p_stem, 0.014, col, pal["black_metal"])
    gc.add_cylinder("Handlebar", (0.0, p_stem.y, p_stem.z), 0.012, 0.62, col, pal["black_metal"], rotation=(0.0, math.radians(90), 0.0))
    for side in (-1.0, 1.0):
        gc.add_cylinder(f"Grip_{side}", (side * 0.25, p_stem.y, p_stem.z), 0.017, 0.13, col, pal["rubber"], rotation=(0.0, math.radians(90), 0.0), bevel_width=0.003)

    # 5. Canote + Selim ergonômico
    p_saddle = Vector((0.0, 0.22, 0.90))
    add_tube("Seatpost", p_seat_top, p_saddle, 0.013, col, pal["black_metal"])
    gc.add_box("Saddle", (0.0, 0.21, 0.92), (0.14, 0.27, 0.042), col, pal["black_plastic"], bevel_width=0.016, bevel_segments=4)

    # 6. Coroa + Pedivela + Pedais + Pezinho lateral
    gc.add_cylinder("Chainring", (0.048, p_bb.y, p_bb.z), 0.085, 0.008, col, pal["dark_alloy"], rotation=(0.0, math.radians(90), 0.0))
    for side, z_dir in ((-1.0, -1.0), (1.0, 1.0)):
        gc.add_box(f"Crank_{side}", (side * 0.068, p_bb.y, p_bb.z + z_dir * 0.075), (0.014, 0.024, 0.16), col, pal["black_metal"], bevel_width=0.002)
        gc.add_box(f"Pedal_{side}", (side * 0.115, p_bb.y, p_bb.z + z_dir * 0.15), (0.085, 0.075, 0.018), col, pal["black_plastic"], bevel_width=0.003)
    # Pezinho de apoio
    add_tube("Kickstand", Vector((-0.03, 0.16, 0.28)), Vector((-0.14, 0.22, 0.01)), 0.007, col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Bicicleta")
    pal = gc.build_garagem_palette()
    build(col, pal)
    gc.render_garagem_asset(col, SCRIPT_DIR, "bicicleta", elevation_deg=14.0)


if __name__ == "__main__":
    main()
