"""
21 — Mesa de Jantar Redonda em Madeira (Ø 1.20m x 0.75m)
Tampo redondo em madeira freijó com borda chanfrada suave, aro estrutural inferior,
base central escultural com 4 pernas inclinadas em X, travessas cruzadas e sapatas
de borracha perfeitamente alinhadas.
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
    R = 0.60
    H = 0.75
    top_t = 0.036
    leg_h = H - top_t

    # 1. Tampo redondo em madeira freijó com borda chanfrada suave (lathe)
    top_profile = [
        (0.0, H),
        (R - 0.008, H),
        (R, H - 0.006),
        (R, H - 0.016),
        (R - 0.018, H - top_t),
        (0.0, H - top_t),
    ]
    kc.create_lathe_mesh("Round_Table_Top", top_profile, 72, col, pal["wood"])

    # 2. Sub-tampo / aro estrutural de fixação sob a mesa
    kc.add_cylinder(
        "Under_Ring",
        (0.0, 0.0, H - top_t - 0.020),
        radius=0.34,
        depth=0.040,
        col=col,
        mat=pal["wood"],
        vertices=48,
        bevel_width=0.004,
    )

    # 3. Base central com 4 pernas inclinadas radialmente + travessas cruzadas em X
    leg_tilt = math.radians(16.0)
    r_mid = 0.24
    for idx, ang_deg in enumerate((45, 135, 225, 315)):
        rad = math.radians(ang_deg)
        cx = math.cos(rad) * r_mid
        cy = math.sin(rad) * r_mid
        # +rx leva -Z para +Y; +ry leva -Z para -X -> abre a base (-Z) radialmente para fora
        rx = math.sin(rad) * leg_tilt
        ry = -math.cos(rad) * leg_tilt
        kc.add_box(
            f"Leg_{idx}",
            (cx, cy, leg_h * 0.5),
            (0.058, 0.058, leg_h + 0.025),
            col,
            pal["wood"],
            bevel_width=0.006,
            rotation=(rx, ry, 0.0),
        )
        r_bot = r_mid + math.sin(leg_tilt) * (leg_h * 0.5)
        kc.add_cylinder(
            f"Leg_Pad_{idx}",
            (math.cos(rad) * r_bot, math.sin(rad) * r_bot, 0.005),
            radius=0.024,
            depth=0.010,
            col=col,
            mat=pal["rubber"],
        )

    # Travessas cruzadas em X (duas barras diagonais unindo as pernas em z = 0.26)
    z_cross = 0.26
    r_cross = r_mid + math.sin(leg_tilt) * (leg_h * 0.5 - z_cross)
    for c_idx, ang_deg in enumerate((45, 135)):
        kc.add_box(
            f"Cross_Bar_{c_idx}",
            (0.0, 0.0, z_cross),
            (r_cross * 2.0, 0.042, 0.042),
            col,
            pal["wood"],
            bevel_width=0.004,
            rotation=(0.0, 0.0, math.radians(ang_deg)),
        )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Mesa_Jantar_Redonda")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "mesa_jantar_redonda", elevation_deg=20.0)


if __name__ == "__main__":
    main()
