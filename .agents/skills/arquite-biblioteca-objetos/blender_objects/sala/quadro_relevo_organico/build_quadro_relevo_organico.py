"""
Quadro Decorativo 06 — Relevo Escultórico Orgânico Wabi-Sabi (0.96m x 0.045m x 0.72m)
Formato horizontal contemporâneo com moldura caixa em madeira nogueira escura e
arte escultórica monocromática em gesso areia com arcos e ondas concêntricas em relevo 3D.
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
    W, H, D = 0.96, 0.72, 0.044
    fw = 0.032
    iw, ih = W - 2 * fw, H - 2 * fw

    mat_walnut = sr.make_wood("Frame_Walnut", color_light=(0.24, 0.14, 0.08, 1.0), color_dark=(0.12, 0.07, 0.04, 1.0), roughness=0.45, grain_scale=7.0)
    mat_plaster_1 = sr.make_ceramic("Plaster_Sand_Light", color=(0.88, 0.84, 0.78, 1.0), roughness=0.82, coat_weight=0.0)
    mat_plaster_2 = sr.make_ceramic("Plaster_Sand_Mid", color=(0.82, 0.77, 0.70, 1.0), roughness=0.84, coat_weight=0.0)
    mat_plaster_3 = sr.make_ceramic("Plaster_Sand_Warm", color=(0.75, 0.69, 0.61, 1.0), roughness=0.86, coat_weight=0.0)

    # 1. Moldura caixa em madeira nogueira escura
    sc.add_box("Frame_Top", (0.0, 0.0, H - fw * 0.5), (W, D, fw), col, mat_walnut, bevel_width=0.0025)
    sc.add_box("Frame_Bot", (0.0, 0.0, fw * 0.5), (W, D, fw), col, mat_walnut, bevel_width=0.0025)
    sc.add_box("Frame_L", (-W * 0.5 + fw * 0.5, 0.0, H * 0.5), (fw, D, ih + 0.002), col, mat_walnut, bevel_width=0.0025)
    sc.add_box("Frame_R", (W * 0.5 - fw * 0.5, 0.0, H * 0.5), (fw, D, ih + 0.002), col, mat_walnut, bevel_width=0.0025)

    # 2. Fundo MDF + 2 ganchos traseiros
    sc.add_box("Back_MDF", (0.0, D * 0.5 - 0.005, H * 0.5), (iw + 0.01, 0.008, ih + 0.01), col, pal["back_mdf"], bevel_width=0.001)
    for sx in (-0.30, 0.30):
        sc.add_box(f"Back_Hanger_{sx:+.2f}", (sx, D * 0.5 + 0.002, H - 0.08), (0.06, 0.006, 0.018), col, pal["chrome"], bevel_width=0.001)

    # 3. Base de gesso texturizado + camadas orgânicas escalonadas em relevo 3D (-Y)
    sc.add_box("Canvas_Plaster", (0.0, -0.002, H * 0.5), (iw, 0.006, ih), col, mat_plaster_1, bevel_width=0.001)

    # Arcos concêntricos em relevo esculpido (efeito textura gesso wabi-sabi)
    rings = [
        ((-0.18, -0.006, 0.30), 0.24, 0.008, mat_plaster_2),
        ((-0.18, -0.010, 0.30), 0.17, 0.008, mat_plaster_1),
        ((-0.18, -0.014, 0.30), 0.10, 0.008, mat_plaster_3),
        ((0.20, -0.007, 0.44), 0.21, 0.008, mat_plaster_3),
        ((0.20, -0.012, 0.44), 0.13, 0.008, mat_plaster_2),
        ((0.20, -0.016, 0.44), 0.065, 0.007, mat_plaster_1),
    ]
    for idx, (pos, rad, dep, r_mat) in enumerate(rings):
        sc.add_cylinder(
            f"Relief_Disc_{idx}",
            pos,
            rad,
            dep,
            col,
            r_mat,
            rotation=(math.radians(90), 0.0, 0.0),
            vertices=56,
            bevel_width=0.0025,
        )

    # Ripas verticais esculpidas sutis no centro criando jogo de luz e sombra
    for i in range(9):
        rx = -0.10 + i * 0.025
        rh = 0.26 + math.sin(i * 0.7) * 0.10
        sc.add_box(f"Relief_Rib_{i}", (rx, -0.010, H * 0.50), (0.012, 0.010, rh), col, mat_plaster_2, bevel_width=0.003)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Quadro_Relevo_Organico")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "quadro_relevo_organico", elevation_deg=10.0)


if __name__ == "__main__":
    main()
