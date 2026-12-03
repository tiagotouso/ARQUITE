"""
Área Gourmet 04 — Ilha / Balcão Gourmet Ripado com Tampo em Granito (1.80m x 0.76m x 1.05m)
Frente (-Y) em ripado vertical de madeira freijó com apoio de pés metálico inferior,
tampo amplo em granito preto polido com balcão elevado para banquetas e 3 portas traseiras (+Y).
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
    W, D, H = 1.80, 0.72, 1.04
    mat_granite = sr.make_ceramic("Gourmet_Granite_Black", color=(0.06, 0.065, 0.07, 1.0), roughness=0.10, coat_weight=0.75)
    mat_wood = pal["wood"]
    mat_dark = pal["black_metal"]
    mat_chrome = pal["chrome"]

    # 1. Rodapé recuado + caixa estrutural escura
    hc.add_box("Kick_Base", (0.0, 0.02, 0.05), (W - 0.08, D - 0.14, 0.10), col, mat_dark, bevel_width=0.003)
    hc.add_box("Cabinet_Core", (0.0, 0.03, 0.54), (W - 0.04, D - 0.12, 0.88), col, mat_dark, bevel_width=0.004)

    # 2. Ripado frontal (-Y) em madeira freijó
    n_slats = 32
    step = (W - 0.06) / n_slats
    for i in range(n_slats):
        sx = -(W - 0.06) * 0.5 + (i + 0.5) * step
        hc.add_box(f"Front_Slat_{i}", (sx, -D * 0.5 + 0.08, 0.54), (0.032, 0.022, 0.86), col, mat_wood, bevel_width=0.002)

    # Barra metálica de apoio para os pés na frente (-Y)
    hc.add_cylinder("Footrest_Bar", (0.0, -D * 0.5 - 0.02, 0.22), 0.014, W - 0.18, col, mat_dark, rotation=(0.0, 1.5708, 0.0))
    for sx in (-0.75, 0.0, 0.75):
        hc.add_cylinder(f"Footrest_Brk_{sx:+.2f}", (sx, -D * 0.5 + 0.03, 0.22), 0.010, 0.12, col, mat_dark, rotation=(1.5708, 0.0, 0.0))

    # 3. Tampo principal + cascata lateral em granito preto polido
    hc.add_box("Granite_Top", (0.0, -0.02, H - 0.025), (W + 0.04, D + 0.08, 0.050), col, mat_granite, bevel_width=0.005)
    for side in (-1.0, 1.0):
        hc.add_box(f"Granite_Side_{side:+.0f}", (side * (W * 0.5 + 0.005), 0.02, (H - 0.04) * 0.5), (0.045, D - 0.04, H - 0.04), col, mat_granite, bevel_width=0.004)

    # 4. 3 Portas traseiras (+Y, visíveis em 180°) com puxadores inox
    door_w = (W - 0.12) / 3.0
    for i in range(3):
        dx = -door_w + i * door_w
        hc.add_box(f"Back_Door_{i}", (dx, D * 0.5 - 0.02, 0.54), (door_w - 0.012, 0.020, 0.82), col, mat_wood, bevel_width=0.003)
        hc.add_box(f"Back_Handle_{i}", (dx, D * 0.5 - 0.002, 0.86), (0.14, 0.014, 0.012), col, mat_chrome, bevel_width=0.002)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Ilha_Balcao_Gourmet")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "ilha_balcao_gourmet", elevation_deg=18.0)


if __name__ == "__main__":
    main()
