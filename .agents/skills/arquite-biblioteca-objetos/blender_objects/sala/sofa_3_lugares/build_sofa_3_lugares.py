"""
01 — Sofá 3 Lugares em Linho Cinza com Base de Madeira (2.15m x 0.90m x 0.84m)
Estrutura com base e pés inclinados em madeira freijó, braços estofados largos,
3 almofadas de assento e 3 de encosto macias, e 2 almofadas decorativas.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if SALA_DIR not in sys.path:
    sys.path.insert(0, SALA_DIR)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402


def build_sofa(col, pal, seats: int = 3) -> None:
    W = 2.16 if seats == 3 else 1.56
    D = 0.88
    leg_h = 0.14
    base_h = 0.14
    arm_w = 0.16
    arm_h = 0.44
    back_t = 0.16
    hw, hd = W * 0.5, D * 0.5

    # 1. Pés em madeira freijó com sapatas de borracha
    xs = (-hw + 0.10, 0.0, hw - 0.10) if seats == 3 else (-hw + 0.10, hw - 0.10)
    ys = (-hd + 0.10, hd - 0.10)
    for ix, fx in enumerate(xs):
        for iy, fy in enumerate(ys):
            sc.add_cylinder(f"Foot_Pad_{ix}_{iy}", (fx, fy, 0.005), 0.018, 0.010, col, pal["rubber"])
            sc.add_cylinder(f"Leg_{ix}_{iy}", (fx, fy, 0.010 + (leg_h - 0.010) * 0.5), 0.022, leg_h - 0.010, col, pal["wood"], bevel_width=0.003)

    # 2. Moldura inferior em madeira freijó aparente + caixa estofada da base
    sc.add_box("Wood_Base_Frame", (0.0, 0.0, leg_h + 0.022), (W - 0.02, D - 0.02, 0.044), col, pal["wood"], bevel_width=0.004)
    sc.add_box("Upholstered_Base", (0.0, 0.0, leg_h + 0.044 + base_h * 0.5), (W - 0.01, D - 0.01, base_h), col, pal["sofa_fabric"], bevel_width=0.018, bevel_segments=4)

    # 3. Braços laterais estofados e encosto estrutural traseiro (180° bem acabado)
    z_frame_bot = leg_h + 0.044 + base_h
    for s_idx, side in enumerate((-1.0, 1.0)):
        sc.add_box(
            f"Arm_{s_idx}",
            (side * (hw - arm_w * 0.5), 0.0, z_frame_bot + arm_h * 0.5 - 0.02),
            (arm_w, D - 0.01, arm_h),
            col,
            pal["sofa_fabric"],
            bevel_width=0.026,
            bevel_segments=5,
        )
    sc.add_box(
        "Back_Structure",
        (0.0, hd - back_t * 0.5, z_frame_bot + 0.25),
        (W - 0.01, back_t, 0.50),
        col,
        pal["sofa_fabric"],
        bevel_width=0.024,
        bevel_segments=4,
    )

    # 4. Almofadas de assento e encosto separadas com folga real
    inner_w = W - 2.0 * arm_w - 0.02
    gap = 0.010
    cush_w = (inner_w - (seats - 1) * gap) / seats
    cush_d = D - back_t - 0.02
    seat_h = 0.145
    seat_cz = z_frame_bot + seat_h * 0.5 - 0.01

    for i in range(seats):
        cx = -inner_w * 0.5 + cush_w * 0.5 + i * (cush_w + gap)
        # Almofada do assento
        sc.add_box(
            f"Seat_Cushion_{i}",
            (cx, -back_t * 0.5 - 0.01, seat_cz),
            (cush_w, cush_d, seat_h),
            col,
            pal["sofa_fabric"],
            bevel_width=0.036,
            bevel_segments=5,
        )
        # Almofada do encosto levemente inclinada
        sc.add_box(
            f"Back_Cushion_{i}",
            (cx, hd - back_t - 0.085, seat_cz + seat_h * 0.5 + 0.19),
            (cush_w - 0.008, 0.18, 0.40),
            col,
            pal["sofa_fabric"],
            bevel_width=0.048,
            bevel_segments=5,
            rotation=(math.radians(-12), 0.0, 0.0),
        )

    # 5. 2 Almofadas decorativas nos cantos (terracota e bege)
    p_mats = (pal["pillow_terracotta"], pal["pillow_beige"])
    for idx, (side, pmat) in enumerate(zip((-1.0, 1.0), p_mats)):
        px = side * (inner_w * 0.5 - 0.14)
        sc.add_box(
            f"Throw_Pillow_{idx}",
            (px, hd - back_t - 0.22, seat_cz + seat_h * 0.5 + 0.15),
            (0.36, 0.12, 0.34),
            col,
            pmat,
            bevel_width=0.042,
            bevel_segments=5,
            rotation=(math.radians(-18), 0.0, side * math.radians(-26)),
        )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Sofa_3_Lugares")
    pal = sc.build_sala_palette()
    build_sofa(col, pal, seats=3)
    sc.render_sala_asset(col, SCRIPT_DIR, "sofa_3_lugares", elevation_deg=18.0)


if __name__ == "__main__":
    main()
