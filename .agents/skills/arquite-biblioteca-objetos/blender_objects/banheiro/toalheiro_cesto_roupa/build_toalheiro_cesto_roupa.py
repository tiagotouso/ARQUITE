"""
Banheiro 06 — Cesto de Roupas em Madeira com Toalheiro (0.56m x 0.34m x 0.74m)
Cesto ripado em madeira freijó com tampa articulada, forro interno em tecido linho
claro e barra toalheiro lateral em metal preto fosco com toalha dobrada.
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
    W, D, H = 0.44, 0.32, 0.62
    hw, hd = W * 0.5, D * 0.5

    # 1. Cesto principal com 4 cantoneiras + ripas em madeira + saco de linho interno
    hc.add_box("Hamper_Base", (0.0, 0.0, 0.03), (W, D, 0.024), col, pal["wood"])
    hc.add_box("Liner_Bag", (0.0, 0.0, H * 0.5), (W - 0.04, D - 0.04, H - 0.08), col, pal["bed_white"], bevel_width=0.014)
    for sx in (-hw + 0.015, hw - 0.015):
        for sy in (-hd + 0.015, hd - 0.015):
            hc.add_box(f"Post_{sx:.2f}_{sy:.2f}", (sx, sy, H * 0.5), (0.026, 0.026, H), col, pal["wood"])

    # Ripas horizontais nas 4 faces
    for idx in range(7):
        rz = 0.08 + idx * 0.082
        hc.add_box(f"Slat_F_{idx}", (0.0, -hd + 0.008, rz), (W, 0.012, 0.048), col, pal["wood"])
        hc.add_box(f"Slat_B_{idx}", (0.0, hd - 0.008, rz), (W, 0.012, 0.048), col, pal["wood"])
        hc.add_box(f"Slat_L_{idx}", (-hw + 0.008, 0.0, rz), (0.012, D, 0.048), col, pal["wood"])
        hc.add_box(f"Slat_R_{idx}", (hw - 0.008, 0.0, rz), (0.012, D, 0.048), col, pal["wood"])

    # Tampa superior em madeira com recorte puxador
    hc.add_box("Hamper_Lid", (0.0, 0.0, H + 0.012), (W + 0.016, D + 0.016, 0.022), col, pal["wood"], bevel_width=0.004)
    hc.add_bar_handle("Lid_Handle", (0.0, -hd + 0.04, H + 0.024), 0.12, "H", col, pal["black_metal"], standoff=0.014)

    # 2. Suporte toalheiro lateral em metal preto (+X) + toalha dobrada bege
    tx = hw + 0.085
    hc.add_cylinder("Towel_Bar", (tx, 0.0, 0.54), 0.008, D - 0.04, col, pal["black_metal"], rotation=(math.radians(90), 0.0, 0.0))
    for sy in (-hd + 0.04, hd - 0.04):
        hc.add_cylinder(f"Towel_Arm_{sy:.2f}", (hw + 0.042, sy, 0.54), 0.007, 0.085, col, pal["black_metal"], rotation=(0.0, math.radians(90), 0.0))
    hc.add_box("Folded_Towel", (tx, 0.0, 0.42), (0.038, 0.22, 0.26), col, pal["bed_sand"], bevel_width=0.016, bevel_segments=4)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Toalheiro_Cesto_Roupa")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "toalheiro_cesto_roupa", elevation_deg=20.0)


if __name__ == "__main__":
    main()
