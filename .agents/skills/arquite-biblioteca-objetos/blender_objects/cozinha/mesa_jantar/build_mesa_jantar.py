"""
09 — Mesa de Jantar 4 Lugares em Madeira (1.50m x 0.90m x 0.75m)
Tampo retangular em madeira freijó com borda chanfrada, quadro estrutural inferior
(saias) e 4 pés inclinados com sapatas de borracha.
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
    W, D, H = 1.50, 0.90, 0.75
    top_t = 0.036
    apron_h = 0.068
    leg_h = H - top_t

    # 1. Tampo principal em madeira com bevel suave
    kc.add_box(
        "Table_Top",
        (0.0, 0.0, H - top_t * 0.5),
        (W, D, top_t),
        col,
        pal["wood"],
        bevel_width=0.005,
        bevel_segments=4,
    )

    # 2. Quadro estrutural inferior (saias)
    ap_w = W - 0.18
    ap_d = D - 0.16
    ap_z = H - top_t - apron_h * 0.5
    kc.add_box("Apron_Front", (0.0, -ap_d * 0.5, ap_z), (ap_w, 0.024, apron_h), col, pal["wood"])
    kc.add_box("Apron_Back", (0.0, ap_d * 0.5, ap_z), (ap_w, 0.024, apron_h), col, pal["wood"])
    kc.add_box("Apron_Left", (-ap_w * 0.5, 0.0, ap_z), (0.024, ap_d, apron_h), col, pal["wood"])
    kc.add_box("Apron_Right", (ap_w * 0.5, 0.0, ap_z), (0.024, ap_d, apron_h), col, pal["wood"])
    # Travessa central de reforço
    kc.add_box("Center_Stretcher", (0.0, 0.0, ap_z), (0.030, ap_d - 0.02, apron_h * 0.8), col, pal["wood"])

    # 3. 4 Pernas robustas levemente inclinadas para fora + sapatas alinhadas
    lx = ap_w * 0.5 - 0.01
    ly = ap_d * 0.5 - 0.01
    tilt = math.radians(4.5)
    dx_bot = math.sin(tilt) * (leg_h * 0.5)
    for sx_i, sx in enumerate((-1.0, 1.0)):
        for sy_i, sy in enumerate((-1.0, 1.0)):
            px = sx * (lx + 0.018)
            py = sy * (ly + 0.016)
            kc.add_box(
                f"Leg_{sx_i}_{sy_i}",
                (px, py, leg_h * 0.5),
                (0.056, 0.056, leg_h + 0.01),
                col,
                pal["wood"],
                bevel_width=0.005,
                rotation=(sy * tilt, -sx * tilt, 0.0),
            )
            kc.add_cylinder(
                f"Leg_Pad_{sx_i}_{sy_i}",
                (px + sx * dx_bot, py + sy * dx_bot, 0.005),
                radius=0.022,
                depth=0.010,
                col=col,
                mat=pal["rubber"],
            )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Mesa_Jantar")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "mesa_jantar", elevation_deg=20.0)


if __name__ == "__main__":
    main()
