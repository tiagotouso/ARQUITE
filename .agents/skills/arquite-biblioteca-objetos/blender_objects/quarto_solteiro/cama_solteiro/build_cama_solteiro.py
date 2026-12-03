"""
Quarto Solteiro 01 — Cama de Solteiro em Madeira Freijó (0.98m x 2.00m x 1.04m)
Cabeceira ripada em madeira freijó, base com pés estruturais, colchão confortável,
lençol branco dobrado, edredom azul-acinzentado e travesseiro macio. Frente em -Y.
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
    W, L = 0.98, 2.00
    hw, hl = W * 0.5, L * 0.5
    leg_h = 0.22
    rail_h = 0.16
    head_h = 1.04

    # 1. Pés + Cabeceira ripada (+Y) + Peseira baixa (-Y) + Laterais
    for sx in (-hw + 0.03, hw - 0.03):
        # Colunas da cabeceira (+Y)
        hc.add_box(f"Head_Post_{sx:.2f}", (sx, hl - 0.03, head_h * 0.5), (0.055, 0.055, head_h), col, pal["wood"], bevel_width=0.004)
        # Pés frontais (-Y)
        hc.add_box(f"Foot_Post_{sx:.2f}", (sx, -hl + 0.03, (leg_h + rail_h + 0.05) * 0.5), (0.055, 0.055, leg_h + rail_h + 0.05), col, pal["wood"], bevel_width=0.004)
        # Laterais da cama
        hc.add_box(f"Side_Rail_{sx:.2f}", (sx, 0.0, leg_h + rail_h * 0.5), (0.028, L - 0.08, rail_h), col, pal["wood"], bevel_width=0.003)

    # Peseira frontal e travessa superior da cabeceira
    hc.add_box("Footboard", (0.0, -hl + 0.03, leg_h + rail_h * 0.5 + 0.02), (W - 0.06, 0.028, rail_h + 0.04), col, pal["wood"])
    hc.add_box("Head_Top_Rail", (0.0, hl - 0.03, head_h - 0.03), (W - 0.06, 0.042, 0.06), col, pal["wood"])
    hc.add_box("Head_Bot_Rail", (0.0, hl - 0.03, leg_h + rail_h * 0.5), (W - 0.06, 0.035, rail_h), col, pal["wood"])
    # Ripas verticais da cabeceira
    for i in range(9):
        rx = -hw + 0.11 + i * ((W - 0.22) / 8.0)
        hc.add_box(f"Head_Slat_{i}", (rx, hl - 0.03, (leg_h + rail_h + head_h - 0.06) * 0.5), (0.042, 0.018, head_h - leg_h - rail_h - 0.06), col, pal["wood"], bevel_width=0.002)

    # 2. Colchão branco + Edredom azul-acinzentado + Dobra do lençol + Travesseiro
    hc.add_box("Mattress", (0.0, 0.0, leg_h + rail_h + 0.07), (W - 0.08, L - 0.10, 0.22), col, pal["bed_white"], bevel_width=0.045, bevel_segments=5)
    # Edredom cobrindo 75% do comprimento (de -hl até +0.42)
    hc.add_box("Duvet", (0.0, -0.22, leg_h + rail_h + 0.105), (W - 0.02, L * 0.72, 0.19), col, pal["bed_blue"], bevel_width=0.055, bevel_segments=5)
    # Dobra branca do lençol no topo do edredom
    hc.add_box("Sheet_Fold", (0.0, 0.45, leg_h + rail_h + 0.185), (W - 0.04, 0.18, 0.055), col, pal["bed_white"], bevel_width=0.022, bevel_segments=4)
    # Travesseiro macio encostado na cabeceira
    hc.add_box("Pillow", (0.0, hl - 0.26, leg_h + rail_h + 0.24), (0.66, 0.36, 0.15), col, pal["bed_white"], bevel_width=0.055, bevel_segments=5, rotation=(math.radians(-14), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Cama_Solteiro")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "cama_solteiro", elevation_deg=20.0)


if __name__ == "__main__":
    main()
