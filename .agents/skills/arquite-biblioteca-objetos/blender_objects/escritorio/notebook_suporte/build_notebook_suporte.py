"""
Escritório 05 — Notebook Ultrafino em Suporte Ergonômico de Alumínio (0.35m x 0.27m x 0.29m)
Suporte inclinado dobrável em alumínio escovado, notebook metálico aberto a 108°,
teclado escuro com teclas em relevo, trackpad central, tela escura reflexiva com
moldura fina e webcam superior. Frente em -Y.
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
    mat_alu = sr.make_metal("Laptop_Aluminum", color=(0.76, 0.78, 0.81, 1.0), roughness=0.22, brushed=True)
    mat_stand = sr.make_metal("Stand_Aluminum", color=(0.66, 0.68, 0.72, 1.0), roughness=0.28, brushed=True)
    mat_key = pal["black_plastic"]
    mat_screen = pal["dark_glass"]

    # 1. Suporte ergonômico em alumínio apoiado em Z=0
    hc.add_box("Stand_Base", (0.0, 0.0, 0.004), (0.24, 0.22, 0.008), col, mat_stand, bevel_width=0.002)
    for side in (-0.095, 0.095):
        hc.add_box(f"Stand_Leg_{side:+.3f}", (side, 0.04, 0.055), (0.024, 0.012, 0.11), col, mat_stand, bevel_width=0.002, rotation=(math.radians(22), 0.0, 0.0))
    tilt = math.radians(18.0)
    hc.add_box("Stand_Plate", (0.0, 0.0, 0.095), (0.26, 0.22, 0.008), col, mat_stand, bevel_width=0.002, rotation=(tilt, 0.0, 0.0))
    # Batente frontal para o notebook não deslizar
    hc.add_box("Stand_Lip", (0.0, -0.105, 0.068), (0.24, 0.010, 0.022), col, mat_stand, bevel_width=0.002, rotation=(tilt, 0.0, 0.0))

    # 2. Base do notebook apoiada sobre o suporte inclinado
    hc.add_box("Laptop_Base", (0.0, 0.0, 0.106), (0.34, 0.23, 0.012), col, mat_alu, bevel_width=0.003, rotation=(tilt, 0.0, 0.0))
    # Trackpad + área do teclado
    hc.add_box("Trackpad", (0.0, -0.068, 0.090), (0.105, 0.068, 0.003), col, mat_stand, bevel_width=0.001, rotation=(tilt, 0.0, 0.0))
    hc.add_box("Keyboard_Well", (0.0, 0.025, 0.120), (0.295, 0.105, 0.004), col, mat_key, bevel_width=0.001, rotation=(tilt, 0.0, 0.0))

    # 3. Dobradiça + Tela aberta inclinada para trás (+Y)
    hc.add_cylinder("Hinge", (0.0, 0.105, 0.142), 0.006, 0.24, col, mat_key, rotation=(0.0, math.radians(90), 0.0))
    lid_ang = math.radians(-14.0)
    hc.add_box("Laptop_Lid", (0.0, 0.132, 0.252), (0.34, 0.008, 0.225), col, mat_alu, bevel_width=0.002, rotation=(lid_ang, 0.0, 0.0))
    hc.add_box("Laptop_Screen", (0.0, 0.127, 0.252), (0.324, 0.003, 0.208), col, mat_screen, bevel_width=0.0005, rotation=(lid_ang, 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Notebook_Suporte")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "notebook_suporte", elevation_deg=20.0)


if __name__ == "__main__":
    main()
