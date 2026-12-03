"""
Quarto Casal 04 — Recamier Baú de Pé de Cama (1.50m x 0.46m x 0.48m)
Banco baú estofado em linho bege com tampa almofadada articulada, friso metálico
em latão e 4 pés altos em madeira freijó.
"""

from __future__ import annotations

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, D, H = 1.50, 0.46, 0.48
    leg_h = 0.15
    hw, hd = W * 0.5, D * 0.5

    for ix, fx in enumerate((-hw + 0.09, hw - 0.09)):
        for iy, fy in enumerate((-hd + 0.07, hd - 0.07)):
            hc.add_cylinder(f"Leg_{ix}_{iy}", (fx, fy, leg_h * 0.5 + 0.004), 0.020, leg_h, col, pal["wood"], bevel_width=0.003)
            hc.add_cylinder(f"Pad_{ix}_{iy}", (fx, fy, 0.004), 0.016, 0.008, col, pal["rubber"])

    hc.add_box("Base_Wood_Trim", (0.0, 0.0, leg_h + 0.016), (W - 0.02, D - 0.02, 0.032), col, pal["wood"], bevel_width=0.004)
    hc.add_box("Chest_Body", (0.0, 0.0, leg_h + 0.032 + 0.10), (W, D, 0.20), col, pal["pillow_beige"], bevel_width=0.014)
    # Friso fino em latão marcando a abertura do baú
    hc.add_box("Brass_Seam", (0.0, 0.0, leg_h + 0.236), (W + 0.004, D + 0.004, 0.008), col, pal["brass"], bevel_width=0.001)
    # Tampa estofada macia com 3 gomos sutis
    hc.add_box("Lid_Cushion", (0.0, 0.0, H - 0.045), (W + 0.01, D + 0.01, 0.095), col, pal["pillow_beige"], bevel_width=0.028, bevel_segments=5)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Recamier_Bau")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "recamier_bau", elevation_deg=20.0)


if __name__ == "__main__":
    main()
