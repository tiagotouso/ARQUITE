"""
Quadro Decorativo 04 — Abstrato Luxo Azul-Marinho e Dourado (0.84m x 0.04m x 0.84m)
Formato quadrado grande com moldura fina em latão dourado escovado, fundo azul-marinho
profundo e composição abstrata em relevo com discos e faixas em ouro escovado, off-white e terracota.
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
    W, H, D = 0.84, 0.84, 0.038
    fw = 0.022
    iw, ih = W - 2 * fw, H - 2 * fw

    mat_brass = sr.make_metal("Art_Brass_Frame", color=(0.86, 0.68, 0.28, 1.0), roughness=0.22, brushed=True)
    mat_navy = sr.make_ceramic("Art_Navy_Bg", color=(0.06, 0.11, 0.22, 1.0), roughness=0.68, coat_weight=0.05)
    mat_cream = sr.make_ceramic("Art_OffWhite", color=(0.93, 0.90, 0.84, 1.0), roughness=0.58, coat_weight=0.05)
    mat_terra = pal["pillow_terracotta"]

    # 1. Moldura fina dourada escovada
    sc.add_box("Frame_Top", (0.0, 0.0, H - fw * 0.5), (W, D, fw), col, mat_brass, bevel_width=0.002)
    sc.add_box("Frame_Bot", (0.0, 0.0, fw * 0.5), (W, D, fw), col, mat_brass, bevel_width=0.002)
    sc.add_box("Frame_L", (-W * 0.5 + fw * 0.5, 0.0, H * 0.5), (fw, D, ih + 0.002), col, mat_brass, bevel_width=0.002)
    sc.add_box("Frame_R", (W * 0.5 - fw * 0.5, 0.0, H * 0.5), (fw, D, ih + 0.002), col, mat_brass, bevel_width=0.002)

    # 2. Fundo MDF + gancho traseiro
    sc.add_box("Back_MDF", (0.0, D * 0.5 - 0.005, H * 0.5), (iw + 0.01, 0.008, ih + 0.01), col, pal["back_mdf"], bevel_width=0.001)
    sc.add_box("Back_Hanger", (0.0, D * 0.5 + 0.002, H - 0.08), (0.065, 0.006, 0.018), col, pal["chrome"], bevel_width=0.001)

    # 3. Tela azul-marinho + formas abstratas em ouro, creme e terracota (-Y)
    sc.add_box("Canvas_Navy", (0.0, -0.002, H * 0.5), (iw, 0.006, ih), col, mat_navy, bevel_width=0.001)
    # Grande arco/disco creme à esquerda
    sc.add_cylinder("Art_Disc_Cream", (-0.11, -0.006, H * 0.44), 0.21, 0.004, col, mat_cream, rotation=(math.radians(90), 0.0, 0.0), vertices=56)
    # Disco terracota superior direito
    sc.add_cylinder("Art_Disc_Terra", (0.14, -0.008, H * 0.62), 0.135, 0.004, col, mat_terra, rotation=(math.radians(90), 0.0, 0.0), vertices=48)
    # Disco dourado metálico central
    sc.add_cylinder("Art_Disc_Gold", (0.06, -0.011, H * 0.36), 0.115, 0.005, col, mat_brass, rotation=(math.radians(90), 0.0, 0.0), vertices=48)
    # Faixas diagonais douradas minimalistas
    sc.add_box("Art_Diag_Gold_1", (0.0, -0.013, H * 0.52), (0.56, 0.004, 0.014), col, mat_brass, bevel_width=0.001, rotation=(0.0, math.radians(-32), 0.0))
    sc.add_box("Art_Diag_Gold_2", (-0.06, -0.013, H * 0.46), (0.38, 0.004, 0.008), col, mat_brass, bevel_width=0.001, rotation=(0.0, math.radians(-32), 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Quadro_Abstrato_Dourado")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "quadro_abstrato_dourado", elevation_deg=10.0)


if __name__ == "__main__":
    main()
