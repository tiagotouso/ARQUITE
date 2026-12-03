"""
17 — Quadro Decorativo com Moldura em Madeira Freijó (0.72m x 0.04m x 0.92m)
Moldura caixa em madeira freijó, passe-partout branco, arte geométrica moderna em
relevo sutil (terracota, verde-oliva e preto fosco), vidro frontal e gancho traseiro.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if SALA_DIR not in sys.path:
    sys.path.insert(0, SALA_DIR)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, H, D = 0.72, 0.92, 0.038
    fw = 0.032

    # 1. Moldura perimetral em madeira freijó
    sc.add_box("Frame_Top", (0.0, 0.0, H - fw * 0.5), (W, D, fw), col, pal["wood"], bevel_width=0.002)
    sc.add_box("Frame_Bot", (0.0, 0.0, fw * 0.5), (W, D, fw), col, pal["wood"], bevel_width=0.002)
    sc.add_box("Frame_L", (-W * 0.5 + fw * 0.5, 0.0, H * 0.5), (fw, D, H - 2 * fw + 0.002), col, pal["wood"], bevel_width=0.002)
    sc.add_box("Frame_R", (W * 0.5 - fw * 0.5, 0.0, H * 0.5), (fw, D, H - 2 * fw + 0.002), col, pal["wood"], bevel_width=0.002)

    # 2. Fundo em MDF + gancho serrilhado traseiro (180°)
    sc.add_box("Back_MDF", (0.0, D * 0.5 - 0.005, H * 0.5), (W - 2 * fw + 0.01, 0.008, H - 2 * fw + 0.01), col, pal["back_mdf"], bevel_width=0.001)
    sc.add_box("Back_Hanger", (0.0, D * 0.5 + 0.002, H - 0.08), (0.065, 0.006, 0.018), col, pal["chrome"], bevel_width=0.001)

    # 3. Tela / passe-partout + composição geométrica minimalista em relevo (-Y)
    sc.add_box("Canvas_Base", (0.0, -0.002, H * 0.5), (W - 2 * fw, 0.006, H - 2 * fw), col, pal["canvas_white"], bevel_width=0.001)
    # Arco terracota
    sc.add_cylinder("Art_Sun_Terracotta", (-0.07, -0.006, H * 0.58), 0.145, 0.004, col, pal["pillow_terracotta"], rotation=(math.radians(90), 0.0, 0.0), vertices=48)
    # Bloco verde-oliva
    sc.add_box("Art_Block_Olive", (0.09, -0.007, H * 0.36), (0.24, 0.004, 0.30), col, pal["accent_olive"], bevel_width=0.001)
    # Linha/círculo preto fosco minimalista
    sc.add_box("Art_Line_Black", (-0.06, -0.008, H * 0.30), (0.26, 0.004, 0.022), col, pal["black_metal"], bevel_width=0.001)
    sc.add_cylinder("Art_Dot_Black", (0.14, -0.008, H * 0.68), 0.042, 0.004, col, pal["black_metal"], rotation=(math.radians(90), 0.0, 0.0), vertices=36)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Quadro_Decorativo")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "quadro_decorativo", elevation_deg=10.0)


if __name__ == "__main__":
    main()
