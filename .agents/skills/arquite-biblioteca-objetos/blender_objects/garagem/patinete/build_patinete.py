"""
06 — Patinete Elétrico Dobrável (0.44m x 1.12m x 1.16m)
Plataforma antiderrapante com faixa vermelha, 2 rodas maciças de 8.5", para-lamas,
coluna dianteira inclinada, guidão com manoplas, painel LED central, farol branco
dianteiro, lanterna vermelha traseira e pezinho lateral. Frente aponta para -Y.
"""

from __future__ import annotations

import math
import os
import sys

from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GARAGEM_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if GARAGEM_DIR not in sys.path:
    sys.path.insert(0, GARAGEM_DIR)

import garagem_common as gc  # noqa: E402
from garagem_common import sr  # noqa: E402


def add_tube(name: str, p1: Vector, p2: Vector, radius: float, col, mat) -> None:
    vec = p2 - p1
    mid = (p1 + p2) * 0.5
    rot = vec.to_track_quat("Z", "Y").to_euler()
    gc.add_cylinder(name, (mid.x, mid.y, mid.z), radius, vec.length, col, mat, rotation=(rot.x, rot.y, rot.z), vertices=24)


def build(col, pal) -> None:
    R = 0.105  # raio das rodinhas 8.5"
    y_front = -0.44
    y_rear = 0.44

    # 1. Duas rodas com pneu + cubo motor/aro
    for label, wy in (("Front", y_front), ("Rear", y_rear)):
        gc.add_cylinder(f"{label}_Tire", (0.0, wy, R), R, 0.052, col, pal["tire"], rotation=(0.0, math.radians(90), 0.0), vertices=40, bevel_width=0.012)
        gc.add_cylinder(f"{label}_Hub", (0.0, wy, R), R * 0.58, 0.056, col, pal["dark_alloy"], rotation=(0.0, math.radians(90), 0.0), vertices=32)
        gc.add_cylinder(f"{label}_Accent", (0.0, wy, R), R * 0.44, 0.058, col, pal["caliper_red"], rotation=(0.0, math.radians(90), 0.0), vertices=32)

    # 2. Plataforma (Deck) com bateria integrada + tapete antiderrapante
    gc.add_box("Deck_Body", (0.0, 0.02, 0.135), (0.155, 0.72, 0.048), col, pal["black_metal"], bevel_width=0.012)
    gc.add_box("Deck_Grip", (0.0, 0.02, 0.161), (0.135, 0.66, 0.006), col, pal["rubber"], bevel_width=0.002)
    # Para-lama traseiro + lanterna LED vermelha
    gc.add_box("Rear_Fender", (0.0, y_rear + 0.02, R * 2.0 + 0.015), (0.072, 0.22, 0.024), col, pal["black_plastic"], bevel_width=0.008, rotation=(math.radians(18), 0.0, 0.0))
    gc.add_box("Rear_Taillight", (0.0, y_rear + 0.12, R * 2.0 - 0.01), (0.036, 0.012, 0.018), col, pal["taillight"], bevel_width=0.002)

    # 3. Pescoço de ligação + Garfo dianteiro + Coluna de direção inclinada
    p_neck_b = Vector((0.0, -0.32, 0.145))
    p_neck_t = Vector((0.0, -0.40, 0.26))
    add_tube("Deck_Neck", p_neck_b, p_neck_t, 0.022, col, pal["black_metal"])
    for side in (-1.0, 1.0):
        add_tube(f"Front_Fork_{side}", Vector((side * 0.042, y_front, R)), Vector((side * 0.036, -0.41, 0.26)), 0.012, col, pal["black_metal"])

    p_stem_bot = Vector((0.0, -0.41, 0.25))
    p_stem_top = Vector((0.0, -0.28, 1.12))
    add_tube("Main_Stem", p_stem_bot, p_stem_top, 0.020, col, pal["black_metal"])
    # Trava de dobragem vermelha na base da coluna
    gc.add_box("Fold_Latch", (0.0, -0.42, 0.30), (0.056, 0.045, 0.048), col, pal["caliper_red"], bevel_width=0.006)

    # 4. Guidão + Manoplas + Painel LED + Farol frontal branco
    gc.add_cylinder("Handlebar", (0.0, p_stem_top.y, p_stem_top.z), 0.013, 0.44, col, pal["black_metal"], rotation=(0.0, math.radians(90), 0.0))
    for side in (-1.0, 1.0):
        gc.add_cylinder(f"Grip_{side}", (side * 0.165, p_stem_top.y, p_stem_top.z), 0.018, 0.11, col, pal["rubber"], rotation=(0.0, math.radians(90), 0.0), bevel_width=0.004)
    gc.add_box("Dash_Housing", (0.0, p_stem_top.y, p_stem_top.z + 0.014), (0.068, 0.088, 0.024), col, pal["dark_glass"], bevel_width=0.006)
    gc.add_box("Dash_LED", (0.0, p_stem_top.y, p_stem_top.z + 0.027), (0.036, 0.048, 0.002), col, pal["led_cyan"], bevel_width=0.0)
    gc.add_box("Front_Headlight", (0.0, p_stem_top.y - 0.048, p_stem_top.z - 0.008), (0.036, 0.016, 0.022), col, pal["headlight"], bevel_width=0.003)

    # 5. Pezinho lateral
    add_tube("Kickstand", Vector((-0.07, 0.24, 0.12)), Vector((-0.14, 0.28, 0.01)), 0.006, col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Patinete_Eletrico")
    pal = gc.build_garagem_palette()
    build(col, pal)
    gc.render_garagem_asset(col, SCRIPT_DIR, "patinete", elevation_deg=16.0)


if __name__ == "__main__":
    main()
