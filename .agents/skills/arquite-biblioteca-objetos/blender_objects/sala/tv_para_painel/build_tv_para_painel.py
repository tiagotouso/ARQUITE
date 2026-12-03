"""
TV para Painel 65" Ultrafina de Parede (1.45m x 0.06m x 0.83m)
Sem pés/base de mesa: projetada para instalação direta em painel ou parede.
Moldura ultrafina em alumínio preto, tela OLED escura reflexiva, barra de sensor IR,
traseira escalonada com grade de ventilação, suporte metálico VESA de painel acoplado
e painel lateral de entradas HDMI/USB/energia.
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
    W = 1.45
    H = 0.825
    cz = H * 0.5 + 0.02  # pequeno offset do chão (studio_render apoia em Z=0)

    # 1. Moldura ultrafina em alumínio preto escovado + filete metálico externo
    sc.add_box("TV_Frame", (0.0, 0.0, cz), (W, 0.016, H), col, pal["black_metal"], bevel_width=0.0025)
    # Queixo inferior discreto com acabamento metálico
    sc.add_box("TV_Chin", (0.0, -0.0085, cz - H * 0.5 + 0.007), (W - 0.004, 0.004, 0.014), col, pal["black_plastic"], bevel_width=0.001)
    # Tela OLED escura reflexiva frontal (-Y)
    sc.add_box("TV_Screen", (0.0, -0.0082, cz + 0.004), (W - 0.014, 0.003, H - 0.022), col, pal["dark_glass"], bevel_width=0.0008)

    # Sensor IR inferior central + LED standby
    sc.add_box("IR_Module", (0.0, -0.0095, cz - H * 0.5 - 0.004), (0.075, 0.010, 0.010), col, pal["black_plastic"], bevel_width=0.002)
    sc.add_cylinder(
        "Standby_LED",
        (0.020, -0.0148, cz - H * 0.5 - 0.004),
        0.0022,
        0.002,
        col,
        pal["led_red"],
        rotation=(math.radians(90), 0.0, 0.0),
    )

    # 2. Traseira realista (180°): painel metálico superior fino + caixa eletrônica inferior
    sc.add_box("Back_Upper_Plate", (0.0, 0.011, cz + 0.02), (W - 0.03, 0.008, H - 0.05), col, pal["black_metal"], bevel_width=0.002)
    sc.add_box("Back_Electronics", (0.0, 0.024, cz - 0.14), (W - 0.12, 0.026, 0.44), col, pal["black_plastic"], bevel_width=0.007)

    # Ranhuras de ventilação na parte superior da caixa traseira
    for i in range(14):
        vx = -0.48 + i * (0.96 / 13.0)
        sc.add_box(f"Vent_{i}", (vx, 0.0375, cz + 0.045), (0.042, 0.002, 0.007), col, pal["black_metal"], bevel_width=0.0)

    # 3. Suporte de Parede / Painel (VESA 400x300mm) montado na traseira
    # Duas hastes verticais fixadas na TV
    for sx in (-0.20, 0.20):
        sc.add_box(f"VESA_Rail_{sx:+.2f}", (sx, 0.045, cz - 0.04), (0.034, 0.016, 0.42), col, pal["black_metal"], bevel_width=0.002)
        # Parafusos cromados VESA
        for sz in (cz - 0.19, cz + 0.11):
            sc.add_cylinder(
                f"VESA_Bolt_{sx:+.2f}_{sz:.2f}",
                (sx, 0.054, sz),
                0.0075,
                0.005,
                col,
                pal["chrome"],
                rotation=(math.radians(90), 0.0, 0.0),
            )
    # Placa/trilho horizontal que encaixa no painel
    sc.add_box("Wall_Mount_Plate", (0.0, 0.055, cz - 0.02), (0.56, 0.010, 0.14), col, pal["black_metal"], bevel_width=0.002)
    # Parafusos de fixação do trilho no painel
    for wx in (-0.23, 0.0, 0.23):
        for wz in (cz - 0.06, cz + 0.02):
            sc.add_cylinder(
                f"Mount_Screw_{wx:+.2f}_{wz:.2f}",
                (wx, 0.061, wz),
                0.005,
                0.004,
                col,
                pal["chrome"],
                rotation=(math.radians(90), 0.0, 0.0),
            )

    # 4. Painel de conexões (HDMI, USB, Óptica, Energia)
    sc.add_box("IO_Recess", (-0.44, 0.0375, cz - 0.15), (0.10, 0.004, 0.22), col, pal["gray_plastic"], bevel_width=0.001)
    for idx in range(4):
        sc.add_box(f"HDMI_{idx}", (-0.44, 0.0398, cz - 0.22 + idx * 0.036), (0.026, 0.003, 0.009), col, pal["black_metal"], bevel_width=0.0)
    sc.add_box("USB_Port", (-0.44, 0.0398, cz - 0.075), (0.022, 0.003, 0.011), col, pal["chrome"], bevel_width=0.0)
    # Conector de energia no lado oposto
    sc.add_box("Power_Socket", (0.44, 0.038, cz - 0.22), (0.045, 0.005, 0.032), col, pal["gray_plastic"], bevel_width=0.001)
    sc.add_cylinder("Power_Pin_L", (0.432, 0.041, cz - 0.22), 0.003, 0.006, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))
    sc.add_cylinder("Power_Pin_R", (0.448, 0.041, cz - 0.22), 0.003, 0.006, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("TV_Para_Painel")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "tv_para_painel", elevation_deg=12.0)


if __name__ == "__main__":
    main()
