"""
16 — Lixeira de Inox com Pedal (0.26m x 0.30m x 0.44m)
Corpo cilíndrico em inox escovado, base preta fosca, tampa articulada abaulada,
pedal frontal emborrachado e dobradiça/alça traseira.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COZINHA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if COZINHA_DIR not in sys.path:
    sys.path.insert(0, COZINHA_DIR)

import kitchen_common as kc  # noqa: E402
from kitchen_common import sr  # noqa: E402


def build(col, pal) -> None:
    r = 0.128
    H = 0.42

    # 1. Base inferior preta com anel de apoio
    kc.add_cylinder("Bin_Base", (0.0, 0.0, 0.016), r + 0.004, 0.032, col, pal["black_plastic"], vertices=48, bevel_width=0.004)

    # 2. Corpo cilíndrico em aço inox escovado + frisos sutis
    kc.add_cylinder("Bin_Body", (0.0, 0.0, 0.032 + (H - 0.065) * 0.5), r, H - 0.065, col, pal["inox"], vertices=56, bevel_width=0.002)
    kc.add_cylinder("Bin_Top_Collar", (0.0, 0.0, H - 0.025), r + 0.003, 0.022, col, pal["black_plastic"], vertices=56, bevel_width=0.003)

    # 3. Tampa abaulada em inox (lathe)
    lid_profile = [
        (0.0, H + 0.022),
        (0.06, H + 0.020),
        (0.105, H + 0.013),
        (r + 0.004, H - 0.004),
        (r + 0.004, H - 0.016),
        (r - 0.004, H - 0.016),
        (0.0, H - 0.010),
    ]
    kc.create_lathe_mesh("Bin_Lid", lid_profile, 56, col, pal["inox"], subsurf=True)

    # 4. Pedal frontal emborrachado em -Y
    kc.add_box("Pedal_Arm", (0.0, -r - 0.012, 0.020), (0.048, 0.045, 0.012), col, pal["chrome"], bevel_width=0.002)
    kc.add_box(
        "Pedal_Pad",
        (0.0, -r - 0.038, 0.026),
        (0.082, 0.036, 0.014),
        col,
        pal["rubber"],
        bevel_width=0.004,
        rotation=(math.radians(14), 0.0, 0.0),
    )

    # 5. Dobradiça traseira e alça de transporte em +Y (180°)
    kc.add_box("Back_Hinge", (0.0, r + 0.008, H - 0.025), (0.062, 0.024, 0.042), col, pal["black_plastic"], bevel_width=0.004)
    kc.add_cylinder("Back_Carry_Bar", (0.0, r + 0.024, H - 0.068), 0.005, 0.085, col, pal["chrome"], rotation=(0.0, math.radians(90), 0.0))
    for sx in (-0.040, 0.040):
        kc.add_cylinder(f"Back_Carry_Post_{sx:.2f}", (sx, r + 0.012, H - 0.068), 0.0045, 0.024, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Lixeira_Pedal")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "lixeira_pedal", elevation_deg=18.0)


if __name__ == "__main__":
    main()
