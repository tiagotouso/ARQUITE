"""
12 — Soundbar + Subwoofer Sem Fio (conjunto: 1.15m x 0.30m x 0.36m)
Barra frontal alongada com grade acústica, faixa superior em aço escovado,
botões touch e display LED frontal + subwoofer vertical com duto de graves lateral.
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
    # 1. Soundbar principal (centralizada à esquerda, x = -0.14)
    sb_x = -0.14
    sb_w, sb_d, sb_h = 0.88, 0.105, 0.068
    sc.add_box("Soundbar_Body", (sb_x, -0.06, sb_h * 0.5 + 0.006), (sb_w, sb_d, sb_h), col, pal["black_plastic"], bevel_width=0.012, bevel_segments=4)
    # Grade acústica frontal
    sc.add_box("Soundbar_Grille", (sb_x, -0.06 - sb_d * 0.5 - 0.001, sb_h * 0.5 + 0.006), (sb_w - 0.04, 0.006, sb_h - 0.014), col, pal["black_metal"], bevel_width=0.003)
    # Faixa inox superior + 4 botões touch
    sc.add_box("Soundbar_Top_Trim", (sb_x, -0.06, sb_h + 0.006), (0.20, 0.042, 0.004), col, pal["inox"], bevel_width=0.001)
    # LED frontal discreto
    sc.add_box("Soundbar_LED", (sb_x, -0.06 - sb_d * 0.5 - 0.0045, sb_h * 0.5 + 0.006), (0.055, 0.002, 0.012), col, pal["led_cyan"], bevel_width=0.0)
    # Pés de borracha
    for sx in (sb_x - 0.34, sb_x + 0.34):
        sc.add_cylinder(f"SB_Foot_{sx:.2f}", (sx, -0.06, 0.003), 0.014, 0.006, col, pal["rubber"])

    # 2. Subwoofer vertical sem fio (à direita, x = +0.46)
    sw_x = 0.46
    sw_w, sw_d, sw_h = 0.21, 0.28, 0.36
    sc.add_box("Sub_Body", (sw_x, 0.0, sw_h * 0.5 + 0.012), (sw_w, sw_d, sw_h), col, pal["black_plastic"], bevel_width=0.014, bevel_segments=4)
    # Tecido acústico frontal
    sc.add_box("Sub_Front_Cloth", (sw_x, -sw_d * 0.5 - 0.001, sw_h * 0.5 + 0.012), (sw_w - 0.022, 0.006, sw_h - 0.024), col, pal["sofa_fabric"], bevel_width=0.003)
    # Cone/duto do woofer na lateral esquerda (-X do subwoofer)
    sc.add_cylinder("Sub_Driver_Ring", (sw_x - sw_w * 0.5 - 0.002, 0.0, 0.19), 0.075, 0.008, col, pal["black_metal"], rotation=(0.0, math.radians(90), 0.0))
    sc.add_cylinder("Sub_Driver_Dome", (sw_x - sw_w * 0.5 - 0.006, 0.0, 0.19), 0.032, 0.010, col, pal["gray_plastic"], rotation=(0.0, math.radians(90), 0.0))
    # Duto bass-reflex traseiro (180°)
    sc.add_cylinder("Sub_Bass_Port", (sw_x, sw_d * 0.5 + 0.001, 0.26), 0.030, 0.008, col, pal["black_metal"], rotation=(math.radians(90), 0.0, 0.0))
    # 4 pés do subwoofer
    for ix, fx in enumerate((sw_x - 0.075, sw_x + 0.075)):
        for iy, fy in enumerate((-0.10, 0.10)):
            sc.add_cylinder(f"Sub_Foot_{ix}_{iy}", (fx, fy, 0.006), 0.014, 0.012, col, pal["rubber"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Soundbar_Subwoofer")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "soundbar_subwoofer", elevation_deg=18.0)


if __name__ == "__main__":
    main()
