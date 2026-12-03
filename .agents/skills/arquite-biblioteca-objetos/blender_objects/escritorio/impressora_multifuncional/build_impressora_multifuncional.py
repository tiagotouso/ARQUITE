"""
Escritório 06 — Impressora Multifuncional de Escritório (0.44m x 0.38m x 0.26m)
Corpo em branco/cinza moderno com tampa superior de scanner articulada, bandeja frontal
de saída com folhas de papel A4, alimentador superior traseiro, painel de controle
inclinado com visor digital e botões. Frente em -Y.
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
    W, D, H = 0.44, 0.36, 0.23
    mat_white = pal["porcelain"]
    mat_dark = pal["black_plastic"]
    mat_gray = pal["gray_plastic"]
    mat_paper = sr.make_ceramic("Paper_A4", color=(0.97, 0.97, 0.96, 1.0), roughness=0.82, coat_weight=0.0)

    # 1. Base e corpo principal da impressora
    hc.add_box("Printer_Base", (0.0, 0.0, 0.095), (W, D, 0.19), col, mat_white, bevel_width=0.010)
    # Faixa frontal escura onde fica a saída de papel
    hc.add_box("Front_Slot_Bg", (0.0, -D * 0.5 - 0.002, 0.085), (W - 0.08, 0.012, 0.075), col, mat_dark, bevel_width=0.003)
    # Gaveta inferior de papel + bandeja de saída estendida com folha A4
    hc.add_box("Paper_Cassette", (0.0, -D * 0.5 - 0.012, 0.032), (W - 0.10, 0.030, 0.044), col, mat_gray, bevel_width=0.003)
    hc.add_box("Output_Tray", (0.0, -D * 0.5 - 0.055, 0.068), (0.24, 0.11, 0.008), col, mat_dark, bevel_width=0.002)
    hc.add_box("Paper_Sheet", (0.0, -D * 0.5 - 0.052, 0.075), (0.21, 0.12, 0.004), col, mat_paper)

    # 2. Unidade de scanner superior + tampa branca chanfrada
    hc.add_box("Scanner_Base", (0.0, 0.0, 0.200), (W - 0.01, D - 0.01, 0.028), col, mat_gray, bevel_width=0.005)
    hc.add_box("Scanner_Lid", (0.0, 0.0, 0.224), (W - 0.014, D - 0.014, 0.022), col, mat_white, bevel_width=0.006)

    # 3. Painel de controle frontal inclinado com display LCD e botões
    hc.add_box("Control_Panel", (0.11, -D * 0.5 - 0.014, 0.165), (0.16, 0.024, 0.052), col, mat_dark, bevel_width=0.004, rotation=(math.radians(24), 0.0, 0.0))
    hc.add_box("Control_LCD", (0.08, -D * 0.5 - 0.025, 0.168), (0.058, 0.004, 0.030), col, pal["led_warm"], rotation=(math.radians(24), 0.0, 0.0))
    for i in range(3):
        hc.add_cylinder(f"Btn_{i}", (0.135 + i * 0.018, -D * 0.5 - 0.024, 0.165), 0.005, 0.006, col, pal["chrome"], rotation=(math.radians(114), 0.0, 0.0))

    # 4. Alimentador traseiro inclinado com resma de papel A4
    hc.add_box("Rear_Feeder", (0.0, D * 0.5 - 0.04, 0.265), (0.25, 0.018, 0.12), col, mat_dark, bevel_width=0.003, rotation=(math.radians(-18), 0.0, 0.0))
    hc.add_box("Rear_Paper", (0.0, D * 0.5 - 0.052, 0.275), (0.21, 0.008, 0.13), col, mat_paper, rotation=(math.radians(-18), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Impressora_Multifuncional")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "impressora_multifuncional", elevation_deg=20.0)


if __name__ == "__main__":
    main()
