"""
Quarto Casal 03 — Penteadeira com Espelho Redondo LED e Banquinho (1.15m x 0.46m x 1.42m)
Mesa em madeira freijó com 3 gavetas frontais, pernas em metal preto fosco,
espelho redondo grande com moldura dourada e anel LED quente + banquinho estofado.
"""

from __future__ import annotations

import math
import os
import sys

import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, D, H = 1.15, 0.45, 0.77
    hw, hd = W * 0.5, D * 0.5
    drawer_box_h = 0.15
    leg_h = H - drawer_box_h

    # 1. Pernas finas em metal preto + ponteiras douradas
    for ix, fx in enumerate((-hw + 0.04, hw - 0.04)):
        for iy, fy in enumerate((-hd + 0.04, hd - 0.04)):
            hc.add_cylinder(f"Leg_{ix}_{iy}", (fx, fy, leg_h * 0.5 + 0.004), 0.013, leg_h, col, pal["black_metal"])
            hc.add_cylinder(f"Brass_Tip_{ix}_{iy}", (fx, fy, 0.036), 0.014, 0.055, col, pal["brass"])
            hc.add_cylinder(f"Pad_{ix}_{iy}", (fx, fy, 0.004), 0.014, 0.008, col, pal["rubber"])

    # 2. Caixa superior em madeira freijó + 3 gavetas frontais com puxadores em latão
    hc.add_box("Vanity_Body", (0.0, 0.0, H - drawer_box_h * 0.5), (W, D, drawer_box_h), col, pal["wood"], bevel_width=0.003)
    gap = 0.004
    gw = (W - 0.012 - 2 * gap) / 3.0
    y_front = -hd - 0.018
    for i in range(3):
        gx = -W * 0.5 + 0.006 + gw * 0.5 + i * (gw + gap)
        cz = H - drawer_box_h * 0.5
        hc.add_box(f"Drawer_{i}", (gx, y_front + 0.009, cz), (gw, 0.018, drawer_box_h - 0.012), col, pal["wood"])
        hc.add_cylinder(f"Knob_{i}", (gx, y_front - 0.010, cz), 0.012, 0.020, col, pal["brass"], rotation=(math.radians(90), 0.0, 0.0), bevel_width=0.003)

    # 3. Espelho redondo grande montado no fundo (+Y) com aro dourado + anel LED quente
    mr = 0.29
    mz = H + mr + 0.06
    my = hd - 0.05
    hc.add_cylinder("Mirror_Stand", (0.0, my + 0.012, H + 0.06), 0.018, 0.14, col, pal["brass"])
    hc.add_cylinder("Mirror_Back", (0.0, my + 0.008, mz), mr + 0.012, 0.018, col, pal["brass"], rotation=(math.radians(90), 0.0, 0.0), vertices=64, bevel_width=0.004)
    hc.add_cylinder("Mirror_Glass", (0.0, my - 0.002, mz), mr, 0.006, col, pal["mirror"], rotation=(math.radians(90), 0.0, 0.0), vertices=64)
    # Anel LED quente sutil na borda do espelho
    bpy.ops.mesh.primitive_torus_add(
        major_radius=mr - 0.016,
        minor_radius=0.005,
        major_segments=64,
        minor_segments=12,
        location=(0.0, my - 0.006, mz),
        rotation=(math.radians(90), 0.0, 0.0),
    )
    led_ring = bpy.context.active_object
    led_ring.name = "Mirror_LED_Ring"
    sr.link_to_collection(led_ring, col)
    sr.smooth_object(led_ring)
    sr.assign_material(led_ring, pal["led_warm"])

    # 4. Banquinho estofado redondo posicionado à frente (encaixado parcialmente)
    sy = -0.26
    hc.add_cylinder("Stool_Seat", (0.0, sy, 0.42), 0.175, 0.072, col, pal["pillow_beige"], vertices=48, bevel_width=0.022)
    for i in range(4):
        ang = math.radians(45 + i * 90)
        hc.add_cylinder(f"Stool_Leg_{i}", (math.cos(ang) * 0.125, sy + math.sin(ang) * 0.125, 0.195), 0.011, 0.39, col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Penteadeira_Espelho")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "penteadeira_espelho", elevation_deg=16.0)


if __name__ == "__main__":
    main()
