"""
Quarto Solteiro 03 — Escrivaninha de Estudos (1.25m x 0.60m x 0.76m)
Tampo em madeira freijó, gaveteiro lateral direito com 2 gavetas, nicho esquerdo
aberto e estrutura tubular em metal preto fosco.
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
    W, D, H = 1.25, 0.60, 0.76
    top_t = 0.030
    tube = 0.025
    hw, hd = W * 0.5, D * 0.5

    # 1. Tampo em madeira freijó
    hc.add_box("Desk_Top", (0.0, 0.0, H - top_t * 0.5), (W, D, top_t), col, pal["wood"], bevel_width=0.004)

    # 2. Quadro lateral esquerdo metálico + pernas direitas metálicas
    leg_h = H - top_t
    for side in (-1.0, 1.0):
        lx = side * (hw - 0.035)
        for sy in (-hd + 0.04, hd - 0.04):
            hc.add_box(f"Leg_{side}_{sy:.2f}", (lx, sy, leg_h * 0.5 + 0.004), (tube, tube, leg_h), col, pal["black_metal"])
            hc.add_cylinder(f"Pad_{side}_{sy:.2f}", (lx, sy, 0.004), 0.014, 0.008, col, pal["rubber"])
        hc.add_box(f"Side_Bot_{side}", (lx, 0.0, 0.14), (tube, D - 0.08, tube), col, pal["black_metal"])
    # Travessa traseira metálica
    hc.add_box("Back_Bar", (0.0, hd - 0.04, H - top_t - 0.08), (W - 0.07, tube, 0.04), col, pal["black_metal"])

    # 3. Gaveteiro suspenso direito (2 gavetas) em madeira freijó
    gw = 0.38
    gh = 0.28
    gx = hw - 0.055 - gw * 0.5
    gz_top = H - top_t
    gz_bot = gz_top - gh
    hc.add_box("Pedestal_Box", (gx, 0.02, (gz_top + gz_bot) * 0.5), (gw, D - 0.06, gh), col, pal["wood"])
    dh = (gh - 0.016) * 0.5
    y_front = -hd + 0.015
    for g in range(2):
        cz = gz_bot + 0.006 + g * (dh + 0.004) + dh * 0.5
        hc.add_box(f"Drawer_{g}", (gx, y_front, cz), (gw - 0.008, 0.018, dh), col, pal["wood"])
        hc.add_bar_handle(f"Handle_{g}", (gx, y_front - 0.009, cz), 0.14, "H", col, pal["black_metal"])

    # 4. Bandeja/nicho fino à esquerda sob o tampo
    hc.add_box("Left_Shelf", (-0.22, 0.0, H - top_t - 0.095), (0.72, D - 0.08, 0.018), col, pal["wood"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Escrivaninha_Estudos")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "escrivaninha_estudos", elevation_deg=18.0)


if __name__ == "__main__":
    main()
