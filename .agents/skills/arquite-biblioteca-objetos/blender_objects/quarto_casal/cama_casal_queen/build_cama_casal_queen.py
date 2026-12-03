"""
Quarto Casal 01 — Cama Casal Queen Estofada e Madeira (1.68m x 2.08m x 1.18m)
Base em madeira freijó, cabeceira ampla estofada em linho bege com painéis verticais,
colchão alto, edredom branco, manta terracota dobrada nos pés, 4 travesseiros e
2 almofadas decorativas. Frente em -Y.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, L = 1.66, 2.08
    hw, hl = W * 0.5, L * 0.5
    leg_h = 0.14
    base_h = 0.22

    # 1. 6 Pés em madeira freijó + base estrutural em madeira
    for fx in (-hw + 0.08, 0.0, hw - 0.08):
        for fy in (-hl + 0.08, hl - 0.08):
            hc.add_cylinder(f"Leg_{fx:.2f}_{fy:.2f}", (fx, fy, leg_h * 0.5), 0.026, leg_h, col, pal["wood"], bevel_width=0.003)
    hc.add_box("Bed_Base", (0.0, 0.0, leg_h + base_h * 0.5), (W, L, base_h), col, pal["wood"], bevel_width=0.008)

    # 2. Cabeceira ampla estofada em linho bege (5 módulos verticais macios + moldura madeira)
    head_h = 1.18
    hc.add_box("Headboard_Back", (0.0, hl - 0.03, head_h * 0.5), (W + 0.14, 0.055, head_h), col, pal["wood"], bevel_width=0.006)
    mod_w = (W + 0.08) / 5.0
    for i in range(5):
        mx = -(W + 0.08) * 0.5 + (i + 0.5) * mod_w
        hc.add_box(f"Head_Pad_{i}", (mx, hl - 0.08, 0.72), (mod_w - 0.008, 0.075, 0.88), col, pal["bed_sand"], bevel_width=0.022, bevel_segments=4)

    # 3. Colchão alto + Edredom branco + Manta terracota dobrada nos pés (-Y)
    z_m = leg_h + base_h + 0.11
    hc.add_box("Mattress", (0.0, -0.02, z_m), (W - 0.06, L - 0.14, 0.25), col, pal["bed_white"], bevel_width=0.045, bevel_segments=5)
    hc.add_box("Duvet", (0.0, -0.18, z_m + 0.045), (W + 0.02, L * 0.72, 0.21), col, pal["bed_white"], bevel_width=0.055, bevel_segments=5)
    # Manta decorativa terracota dobrada na parte frontal da cama
    hc.add_box("Foot_Throw", (0.0, -hl + 0.34, z_m + 0.065), (W + 0.05, 0.46, 0.20), col, pal["pillow_terracotta"], bevel_width=0.045, bevel_segments=5)

    # 4. 4 Travesseiros (2 atrás + 2 na frente) + 2 almofadas decorativas
    for side in (-1.0, 1.0):
        hc.add_box(f"Pillow_Back_{side}", (side * 0.38, hl - 0.24, z_m + 0.24), (0.68, 0.18, 0.38), col, pal["bed_sand"], bevel_width=0.052, bevel_segments=5, rotation=(math.radians(-14), 0.0, 0.0))
        hc.add_box(f"Pillow_Front_{side}", (side * 0.38, hl - 0.38, z_m + 0.20), (0.64, 0.16, 0.34), col, pal["bed_white"], bevel_width=0.048, bevel_segments=5, rotation=(math.radians(-22), 0.0, 0.0))
        hc.add_box(f"Decor_Pillow_{side}", (side * 0.24, hl - 0.52, z_m + 0.17), (0.36, 0.12, 0.32), col, pal["pillow_terracotta"], bevel_width=0.042, bevel_segments=5, rotation=(math.radians(-26), 0.0, side * math.radians(10)))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Cama_Casal_Queen")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "cama_casal_queen", elevation_deg=20.0)


if __name__ == "__main__":
    main()
