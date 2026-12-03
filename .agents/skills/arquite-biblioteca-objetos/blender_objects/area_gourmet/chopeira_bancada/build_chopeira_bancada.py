"""
Área Gourmet 05 — Chopeira Elétrica de Bancada em Inox (0.28m x 0.44m x 0.48m)
Corpo compacto em aço inox escovado com grade lateral de ventilação, pingadeira frontal
perfurada, torre cromada e torneira italiana com alavanca preta. Frente em -Y.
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
    mat_inox = sr.make_metal("Tap_Inox_Brushed", color=(0.76, 0.78, 0.80, 1.0), roughness=0.22, brushed=True)
    mat_chrome = pal["chrome"]
    mat_black = pal["black_plastic"]

    # 1. Pés de borracha + corpo principal inox
    for sx in (-0.11, 0.11):
        for sy in (-0.08, 0.14):
            hc.add_cylinder(f"Foot_{sx:+.2f}_{sy:+.2f}", (sx, sy, 0.008), 0.016, 0.016, col, pal["rubber"])

    hc.add_box("Main_Unit", (0.0, 0.04, 0.195), (0.28, 0.34, 0.36), col, mat_inox, bevel_width=0.010)
    # Grade de ventilação lateral
    for side in (-1.0, 1.0):
        for i in range(6):
            hc.add_box(f"Vent_{side:+.0f}_{i}", (side * 0.141, 0.05, 0.11 + i * 0.028), (0.004, 0.20, 0.009), col, mat_black)

    # 2. Bandeja coletora (pingadeira) frontal (-Y)
    hc.add_box("Drip_Tray_Base", (0.0, -0.175, 0.032), (0.25, 0.12, 0.034), col, mat_black, bevel_width=0.004)
    hc.add_box("Drip_Tray_Grill", (0.0, -0.175, 0.050), (0.23, 0.10, 0.006), col, mat_chrome, bevel_width=0.001)

    # 3. Torre cromada + torneira italiana + alavanca preta
    hc.add_cylinder("Tap_Base_Collar", (0.0, -0.135, 0.28), 0.034, 0.022, col, mat_chrome, rotation=(math.radians(90), 0.0, 0.0))
    hc.add_cylinder("Tap_Body", (0.0, -0.175, 0.28), 0.018, 0.075, col, mat_chrome, rotation=(math.radians(90), 0.0, 0.0))
    hc.add_cylinder("Tap_Nozzle", (0.0, -0.202, 0.245), 0.009, 0.068, col, mat_chrome)
    # Alavanca superior da torneira
    hc.add_cylinder("Lever_Stem", (0.0, -0.185, 0.345), 0.006, 0.095, col, mat_chrome, rotation=(math.radians(-12), 0.0, 0.0))
    hc.add_cylinder("Lever_Handle", (0.0, -0.195, 0.415), 0.014, 0.075, col, mat_black, rotation=(math.radians(-12), 0.0, 0.0), bevel_width=0.005)
    # Medalhão frontal
    hc.add_cylinder("Tap_Badge", (0.0, -0.132, 0.16), 0.038, 0.006, col, pal["black_metal"], rotation=(math.radians(90), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Chopeira_Bancada")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "chopeira_bancada", elevation_deg=18.0)


if __name__ == "__main__":
    main()
