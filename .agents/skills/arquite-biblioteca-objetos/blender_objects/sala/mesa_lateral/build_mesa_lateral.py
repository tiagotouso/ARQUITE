"""
08 — Mesa Lateral / de Canto Redonda (Ø 0.48m x 0.56m)
Tampo redondo em madeira freijó com borda elevada tipo bandeja, base tripé fina
em metal preto fosco com aro estabilizador inferior e sapatas de borracha.
"""

from __future__ import annotations

import math
import os
import sys

import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if SALA_DIR not in sys.path:
    sys.path.insert(0, SALA_DIR)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402


def build(col, pal) -> None:
    R = 0.24
    H = 0.56

    # 1. Tampo redondo tipo bandeja em madeira freijó (lathe)
    top_profile = [
        (0.0, H - 0.010),
        (R - 0.016, H - 0.010),
        (R - 0.010, H),
        (R, H),
        (R, H - 0.028),
        (R - 0.012, H - 0.032),
        (0.0, H - 0.032),
    ]
    sc.create_lathe_mesh("Tray_Top", top_profile, 64, col, pal["wood"])

    # 2. 3 Pernas finas em metal preto fosco inclinadas para fora + sapatas
    leg_h = H - 0.032
    tilt = math.radians(6.5)
    r_mid = 0.165
    for idx in range(3):
        rad = math.radians(90 + idx * 120)
        cx = math.cos(rad) * r_mid
        cy = math.sin(rad) * r_mid
        rx = math.sin(rad) * tilt
        ry = -math.cos(rad) * tilt
        sc.add_cylinder(f"Leg_{idx}", (cx, cy, leg_h * 0.5 + 0.005), 0.009, leg_h, col, pal["black_metal"], rotation=(rx, ry, 0.0))
        r_bot = r_mid + math.sin(tilt) * (leg_h * 0.5)
        sc.add_cylinder(f"Pad_{idx}", (math.cos(rad) * r_bot, math.sin(rad) * r_bot, 0.004), 0.011, 0.008, col, pal["rubber"])

    # 3. Aro estabilizador inferior encaixado exatamente nas 3 pernas (z = 0.16)
    r_ring = r_mid + math.sin(tilt) * (leg_h * 0.5 - 0.16)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=r_ring,
        minor_radius=0.0065,
        major_segments=48,
        minor_segments=14,
        location=(0.0, 0.0, 0.16),
    )
    ring = bpy.context.active_object
    ring.name = "Lower_Ring"
    sr.link_to_collection(ring, col)
    sr.smooth_object(ring)
    sr.assign_material(ring, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Mesa_Lateral")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "mesa_lateral", elevation_deg=20.0)


if __name__ == "__main__":
    main()
