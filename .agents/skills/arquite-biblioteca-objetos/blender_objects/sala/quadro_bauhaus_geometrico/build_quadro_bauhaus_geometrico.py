"""
Quadro Decorativo 05 — Composição Bauhaus Geométrica (0.70m x 0.04m x 0.94m)
Formato vertical com moldura preta fosca, fundo branco quente e composição modernista
estilo Bauhaus em relevo com blocos e círculos em vermelho-vermelhão, amarelo-mostarda,
azul-cobalto e preto.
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
    W, H, D = 0.70, 0.94, 0.038
    fw = 0.026
    iw, ih = W - 2 * fw, H - 2 * fw

    mat_bg = sr.make_ceramic("Bauhaus_Bg", color=(0.95, 0.93, 0.89, 1.0), roughness=0.72, coat_weight=0.0)
    mat_red = sr.make_ceramic("Bauhaus_Red", color=(0.80, 0.14, 0.12, 1.0), roughness=0.52, coat_weight=0.05)
    mat_yellow = sr.make_ceramic("Bauhaus_Yellow", color=(0.92, 0.72, 0.10, 1.0), roughness=0.52, coat_weight=0.05)
    mat_blue = sr.make_ceramic("Bauhaus_Blue", color=(0.10, 0.28, 0.58, 1.0), roughness=0.52, coat_weight=0.05)
    mat_black = pal["black_metal"]

    # 1. Moldura preta fosca
    sc.add_box("Frame_Top", (0.0, 0.0, H - fw * 0.5), (W, D, fw), col, mat_black, bevel_width=0.002)
    sc.add_box("Frame_Bot", (0.0, 0.0, fw * 0.5), (W, D, fw), col, mat_black, bevel_width=0.002)
    sc.add_box("Frame_L", (-W * 0.5 + fw * 0.5, 0.0, H * 0.5), (fw, D, ih + 0.002), col, mat_black, bevel_width=0.002)
    sc.add_box("Frame_R", (W * 0.5 - fw * 0.5, 0.0, H * 0.5), (fw, D, ih + 0.002), col, mat_black, bevel_width=0.002)

    # 2. Fundo MDF + gancho traseiro
    sc.add_box("Back_MDF", (0.0, D * 0.5 - 0.005, H * 0.5), (iw + 0.01, 0.008, ih + 0.01), col, pal["back_mdf"], bevel_width=0.001)
    sc.add_box("Back_Hanger", (0.0, D * 0.5 + 0.002, H - 0.08), (0.065, 0.006, 0.018), col, pal["chrome"], bevel_width=0.001)

    # 3. Composição Bauhaus geométrica em relevo (-Y)
    sc.add_box("Canvas_Base", (0.0, -0.002, H * 0.5), (iw, 0.006, ih), col, mat_bg, bevel_width=0.001)
    # Grande círculo vermelho superior esquerdo
    sc.add_cylinder("BH_Circle_Red", (-0.08, -0.006, 0.66), 0.16, 0.004, col, mat_red, rotation=(math.radians(90), 0.0, 0.0), vertices=48)
    # Retângulo azul vertical direito
    sc.add_box("BH_Rect_Blue", (0.14, -0.007, 0.48), (0.18, 0.004, 0.42), col, mat_blue, bevel_width=0.001)
    # Quadrado amarelo inferior esquerdo
    sc.add_box("BH_Square_Yellow", (-0.11, -0.008, 0.28), (0.22, 0.004, 0.22), col, mat_yellow, bevel_width=0.001)
    # Barras pretas estruturais + círculo preto menor
    sc.add_box("BH_Bar_H", (0.0, -0.010, 0.44), (0.48, 0.004, 0.022), col, mat_black, bevel_width=0.001)
    sc.add_box("BH_Bar_V", (-0.02, -0.010, 0.48), (0.020, 0.004, 0.62), col, mat_black, bevel_width=0.001)
    sc.add_cylinder("BH_Dot_Black", (0.13, -0.011, 0.72), 0.055, 0.004, col, mat_black, rotation=(math.radians(90), 0.0, 0.0), vertices=36)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Quadro_Bauhaus_Geometrico")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "quadro_bauhaus_geometrico", elevation_deg=10.0)


if __name__ == "__main__":
    main()
