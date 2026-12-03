"""
11 — Smart TV 55" Ultrafina (1.23m x 0.24m x 0.77m)
Tela 16:9 com moldura ultrafina preta, display escuro reflexivo, LED de standby,
base central metálica elegante, carcaça traseira escalonada com furação VESA 4x
e painel lateral/traseiro de conexões HDMI e energia.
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
    W = 1.23
    screen_h = 0.695
    stand_h = 0.085
    screen_cz = stand_h + screen_h * 0.5

    # 1. Base central metálica em preto fosco + pescoço estrutural
    sc.add_box("Stand_Base", (0.0, 0.01, 0.008), (0.44, 0.24, 0.016), col, pal["black_metal"], bevel_width=0.004)
    sc.add_box("Stand_Neck", (0.0, 0.045, stand_h * 0.5 + 0.05), (0.14, 0.036, stand_h + 0.10), col, pal["black_metal"], bevel_width=0.004)

    # 2. Moldura ultrafina + tela reflexiva frontal (-Y)
    sc.add_box("TV_Bezel", (0.0, 0.0, screen_cz), (W, 0.018, screen_h), col, pal["black_metal"], bevel_width=0.003)
    sc.add_box("TV_Screen", (0.0, -0.009, screen_cz + 0.004), (W - 0.018, 0.004, screen_h - 0.024), col, pal["dark_glass"], bevel_width=0.001)
    # Queixo inferior com sensor IR e LED vermelho sutil
    sc.add_box("IR_Bar", (0.0, -0.010, stand_h + 0.006), (0.09, 0.008, 0.012), col, pal["black_plastic"], bevel_width=0.002)
    sc.add_cylinder("Standby_LED", (0.022, -0.0145, stand_h + 0.006), 0.0025, 0.002, col, pal["led_red"], rotation=(math.radians(90), 0.0, 0.0))

    # 3. Traseira realista (180°): caixa de eletrônica inferior + 4 pontos VESA + portas HDMI
    sc.add_box("Back_Housing", (0.0, 0.024, stand_h + 0.21), (W - 0.14, 0.032, 0.36), col, pal["black_plastic"], bevel_width=0.008)
    # 4 furos/buchas metálicas VESA (200x200mm)
    for vx in (-0.15, 0.15):
        for vz in (screen_cz - 0.12, screen_cz + 0.08):
            sc.add_cylinder(f"VESA_{vx:.2f}_{vz:.2f}", (vx, 0.041, vz), 0.008, 0.004, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))
    # Nicho lateral de entradas HDMI/USB
    sc.add_box("IO_Panel", (-0.36, 0.041, stand_h + 0.22), (0.09, 0.004, 0.16), col, pal["gray_plastic"], bevel_width=0.001)
    for p_idx in range(4):
        sc.add_box(f"HDMI_{p_idx}", (-0.36, 0.043, stand_h + 0.165 + p_idx * 0.032), (0.024, 0.003, 0.009), col, pal["black_metal"], bevel_width=0.0)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Smart_TV_55")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "smart_tv_55", elevation_deg=12.0)


if __name__ == "__main__":
    main()
