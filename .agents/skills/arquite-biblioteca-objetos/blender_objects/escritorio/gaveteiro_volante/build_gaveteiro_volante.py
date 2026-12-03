"""
Escritório 08 — Gaveteiro Volante de Escritório com 3 Gavetas e Rodinhas (0.44m x 0.48m x 0.62m)
Corpo em aço preto fosco com tampo em madeira freijó, 3 gavetas frontais (-Y)
com puxadores metálicos cromados, fechadura na gaveta superior e 4 rodinhas giratórias.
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
    W, D, H = 0.44, 0.48, 0.62
    mat_dark = pal["black_metal"]
    mat_wood = pal["wood"]
    mat_chrome = pal["chrome"]

    # 1. 4 Rodinhas apoiadas em Z=0
    for sx in (-W * 0.5 + 0.045, W * 0.5 - 0.045):
        for sy in (-D * 0.5 + 0.055, D * 0.5 - 0.055):
            hc.add_cylinder(f"Wheel_{sx:+.2f}_{sy:+.2f}", (sx, sy, 0.024), 0.024, 0.020, col, pal["rubber"], rotation=(0.0, math.radians(90), 0.0))
            hc.add_cylinder(f"WheelStem_{sx:+.2f}_{sy:+.2f}", (sx, sy, 0.048), 0.008, 0.022, col, mat_chrome)

    # 2. Caixa principal + tampo superior em madeira freijó
    hc.add_box("Cabinet_Body", (0.0, 0.008, 0.325), (W, D - 0.016, 0.54), col, mat_dark, bevel_width=0.004)
    hc.add_box("Top_Wood", (0.0, 0.0, H - 0.012), (W + 0.008, D + 0.008, 0.024), col, mat_wood, bevel_width=0.004)

    # 3. 3 Gavetas frontais (-Y) com puxadores barra cromados + fechadura no topo
    heights = [0.21, 0.145, 0.145]
    cur_z = 0.068
    for i, dh in enumerate(heights):
        zc = cur_z + dh * 0.5
        hc.add_box(f"Drawer_{i}", (0.0, -D * 0.5 + 0.010, zc), (W - 0.020, 0.020, dh - 0.008), col, mat_dark, bevel_width=0.003)
        hc.add_box(f"Handle_{i}", (0.0, -D * 0.5 - 0.008, zc + 0.02), (0.14, 0.012, 0.012), col, mat_chrome, bevel_width=0.002)
        cur_z += dh

    # Fechadura cromada na gaveta superior direita
    hc.add_cylinder("Lock_Cylinder", (W * 0.5 - 0.045, -D * 0.5 - 0.002, H - 0.058), 0.009, 0.006, col, mat_chrome, rotation=(math.radians(90), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Gaveteiro_Volante")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "gaveteiro_volante", elevation_deg=18.0)


if __name__ == "__main__":
    main()
