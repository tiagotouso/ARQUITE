"""
Lavanderia 02 — Tanque de Lavanderia em Louça com Coluna e Torneira (0.58m x 0.54m x 0.94m)
Cuba retangular funda em cerâmica branca com bordas espessas, esfregador nervurado
interno inclinado, ralo cromado, coluna de apoio em louça branca com sifão atrás
e torneira metálica cromada de bica alta com volante de registro.
Frente em -Y.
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
    W, D = 0.58, 0.52
    top_z = 0.85
    basin_h = 0.28
    wall_t = 0.042
    basin_bot_z = top_z - basin_h

    mat_cer = pal["porcelain"]
    mat_chrome = pal["chrome"]
    mat_pipe = pal["gray_plastic"]

    # 1. Coluna cerâmica robusta apoiada no chão (Z = 0 até base da cuba)
    hc.add_box("Pedestal_Base", (0.0, 0.02, 0.025), (0.26, 0.26, 0.05), col, mat_cer, bevel_width=0.008)
    hc.add_box("Pedestal_Shaft", (0.0, 0.03, basin_bot_z * 0.5 + 0.015), (0.21, 0.21, basin_bot_z - 0.01), col, mat_cer, bevel_width=0.016)
    hc.add_box("Pedestal_Cap", (0.0, 0.02, basin_bot_z - 0.015), (0.27, 0.26, 0.04), col, mat_cer, bevel_width=0.008)

    # 2. Cuba funda do tanque (paredes com espessura real + fundo + borda superior)
    # Fundo da cuba
    hc.add_box("Basin_Bottom", (0.0, 0.0, basin_bot_z + 0.022), (W - 0.02, D - 0.02, 0.044), col, mat_cer, bevel_width=0.012)
    # Parede traseira (+Y) mais larga para apoiar sabão e torneira
    hc.add_box("Basin_BackWall", (0.0, D * 0.5 - 0.055, top_z - basin_h * 0.5), (W, 0.11, basin_h), col, mat_cer, bevel_width=0.008)
    # Parede frontal (-Y)
    hc.add_box("Basin_FrontWall", (0.0, -D * 0.5 + wall_t * 0.5, top_z - basin_h * 0.5), (W, wall_t, basin_h), col, mat_cer, bevel_width=0.008)
    # Paredes laterais encaixadas entre frente e trás (sem sobreposição/z-fighting nas quinas)
    side_len = D - 0.11 - wall_t + 0.004
    side_cy = (-D * 0.5 + wall_t + D * 0.5 - 0.11) * 0.5
    for side in (-1.0, 1.0):
        hc.add_box(f"Basin_Side_{side:+.0f}", (side * (W * 0.5 - wall_t * 0.5), side_cy, top_z - basin_h * 0.5), (wall_t, side_len, basin_h), col, mat_cer, bevel_width=0.006)

    # Esfregador nervurado inclinado na face interna frontal
    hc.add_box(
        "Scrub_Slope",
        (0.0, -D * 0.5 + 0.115, basin_bot_z + 0.135),
        (W - 2 * wall_t - 0.01, 0.14, 0.024),
        col,
        mat_cer,
        bevel_width=0.006,
        rotation=(math.radians(-48.0), 0.0, 0.0),
    )
    for i in range(6):
        rz = basin_bot_z + 0.090 + i * 0.022
        ry = -D * 0.5 + 0.155 - i * 0.019
        hc.add_cylinder(
            f"Scrub_Rib_{i}",
            (0.0, ry, rz),
            0.007,
            W - 2 * wall_t - 0.05,
            col,
            mat_cer,
            rotation=(0.0, math.radians(90), 0.0),
            vertices=12,
        )

    # Saboneteira moldada na borda traseira + ralo cromado no fundo
    hc.add_box("Soap_Tray", (0.17, D * 0.5 - 0.055, top_z + 0.004), (0.13, 0.075, 0.008), col, mat_cer, bevel_width=0.003)
    hc.add_cylinder("Drain_Ring", (0.0, 0.04, basin_bot_z + 0.045), 0.032, 0.006, col, mat_chrome, vertices=24)
    hc.add_cylinder("Drain_Center", (0.0, 0.04, basin_bot_z + 0.047), 0.018, 0.005, col, pal["black_metal"], vertices=16)

    # 3. Torneira cromada de bica alta na borda traseira central
    tap_y = D * 0.5 - 0.055
    hc.add_cylinder("Tap_Base", (0.0, tap_y, top_z + 0.012), 0.024, 0.024, col, mat_chrome, vertices=24, bevel_width=0.003)
    hc.add_cylinder("Tap_Stem", (0.0, tap_y, top_z + 0.075), 0.013, 0.12, col, mat_chrome, vertices=20)
    # Pescoço de ganso curvado apontando para dentro da cuba (-Y)
    p0 = Vector((0.0, tap_y, top_z + 0.13))
    p1 = Vector((0.0, tap_y - 0.04, top_z + 0.185))
    p2 = Vector((0.0, tap_y - 0.115, top_z + 0.195))
    p3 = Vector((0.0, tap_y - 0.155, top_z + 0.155))
    hc.add_tube("Tap_Arch_1", p0, p1, 0.010, col, mat_chrome, vertices=16)
    hc.add_tube("Tap_Arch_2", p1, p2, 0.010, col, mat_chrome, vertices=16)
    hc.add_tube("Tap_Arch_3", p2, p3, 0.010, col, mat_chrome, vertices=16)
    hc.add_cylinder("Tap_Aerator", (0.0, tap_y - 0.155, top_z + 0.145), 0.012, 0.016, col, mat_chrome, vertices=16)
    # Alavanca de registro lateral
    hc.add_cylinder("Tap_Valve", (0.028, tap_y, top_z + 0.065), 0.011, 0.032, col, mat_chrome, rotation=(0.0, math.radians(90), 0.0))
    hc.add_box("Tap_Lever", (0.044, tap_y - 0.022, top_z + 0.065), (0.012, 0.055, 0.010), col, mat_chrome, bevel_width=0.002)

    # 4. Sifão atrás da coluna (visível em 180°)
    hc.add_cylinder("Siphon_Vert", (0.0, 0.16, basin_bot_z - 0.08), 0.018, 0.18, col, mat_pipe, vertices=16)
    hc.add_cylinder("Siphon_Cup", (0.0, 0.16, basin_bot_z - 0.18), 0.028, 0.055, col, mat_pipe, vertices=16)
    hc.add_cylinder("Siphon_Out", (0.0, 0.21, basin_bot_z - 0.15), 0.018, 0.10, col, mat_pipe, rotation=(math.radians(90), 0.0, 0.0), vertices=16)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Tanque_Lavanderia")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "tanque_lavanderia", elevation_deg=18.0)


if __name__ == "__main__":
    main()
