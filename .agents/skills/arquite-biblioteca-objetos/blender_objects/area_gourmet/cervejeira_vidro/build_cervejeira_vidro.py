"""
Área Gourmet 01 — Cervejeira Expositora Vertical com Porta de Vidro (0.58m x 0.60m x 1.56m)
Gabinete preto fosco, testeira iluminada superior com display digital, porta de vidro
com moldura inox e puxador vertical, 4 prateleiras metálicas internas com garrafas/latas
e pés niveladores. Frente em -Y.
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
    W, D, H = 0.58, 0.58, 1.56
    mat_black = pal["black_metal"]
    mat_chrome = pal["chrome"]
    mat_glass = pal["dark_glass"]
    mat_led = pal["led_warm"]
    mat_amber = sr.make_ceramic("Bottle_Amber", color=(0.42, 0.18, 0.04, 1.0), roughness=0.14, coat_weight=0.8)
    mat_green = sr.make_ceramic("Bottle_Green", color=(0.06, 0.30, 0.08, 1.0), roughness=0.14, coat_weight=0.8)

    # 1. Pés niveladores + gabinete principal
    for sx in (-W * 0.5 + 0.05, W * 0.5 - 0.05):
        for sy in (-D * 0.5 + 0.05, D * 0.5 - 0.05):
            hc.add_cylinder(f"Foot_{sx:+.2f}_{sy:+.2f}", (sx, sy, 0.015), 0.022, 0.030, col, pal["rubber"])

    # Caixote externo com recorte interno frontal (laterais, fundo, topo, base)
    wall = 0.038
    hc.add_box("Cab_Back", (0.0, D * 0.5 - 0.03, H * 0.5 + 0.015), (W, 0.06, H - 0.03), col, mat_black, bevel_width=0.005)
    hc.add_box("Cab_Top", (0.0, 0.0, H - 0.04), (W, D, 0.08), col, mat_black, bevel_width=0.005)
    hc.add_box("Cab_Base", (0.0, 0.0, 0.14), (W, D, 0.22), col, mat_black, bevel_width=0.005)
    for side in (-1.0, 1.0):
        hc.add_box(f"Cab_Side_{side:+.0f}", (side * (W * 0.5 - wall * 0.5), 0.0, H * 0.5 + 0.015), (wall, D, H - 0.03), col, mat_black, bevel_width=0.004)

    # Grade inferior frontal de ventilação do compressor
    for i in range(5):
        hc.add_box(f"Grill_{i}", (0.0, -D * 0.5 - 0.002, 0.075 + i * 0.024), (W - 0.08, 0.006, 0.010), col, pal["gray_plastic"])

    # Testeira superior com display digital de temperatura (-4°C)
    hc.add_box("Header_Display", (0.0, -D * 0.5 - 0.003, H - 0.042), (0.16, 0.008, 0.038), col, pal["black_plastic"], bevel_width=0.002)
    hc.add_box("Temp_LED", (0.0, -D * 0.5 - 0.0075, H - 0.042), (0.075, 0.002, 0.018), col, pal["led_red"], bevel_width=0.0)

    # 2. 4 Prateleiras internas + garrafas visíveis + faixa LED interna
    for p_idx in range(4):
        pz = 0.36 + p_idx * 0.28
        hc.add_box(f"Shelf_{p_idx}", (0.0, 0.02, pz), (W - 2 * wall - 0.01, D - 0.12, 0.012), col, mat_chrome, bevel_width=0.002)
        for b_i in range(4):
            bx = -0.16 + b_i * 0.105
            b_mat = mat_amber if (p_idx + b_i) % 2 == 0 else mat_green
            hc.add_cylinder(f"Bottle_B_{p_idx}_{b_i}", (bx, -0.06, pz + 0.065), 0.028, 0.12, col, b_mat, vertices=16)
            hc.add_cylinder(f"Bottle_N_{p_idx}_{b_i}", (bx, -0.06, pz + 0.155), 0.011, 0.07, col, b_mat, vertices=14)
    for side in (-1.0, 1.0):
        hc.add_box(f"Inner_LED_{side:+.0f}", (side * (W * 0.5 - wall - 0.008), -D * 0.5 + 0.06, 0.86), (0.010, 0.010, 1.12), col, mat_led)

    # 3. Porta frontal com moldura metálica, vidro e puxador vertical cromado
    door_h = H - 0.34
    door_z = 0.26 + door_h * 0.5
    dy = -D * 0.5 - 0.014
    fw = 0.038
    hc.add_box("Door_Top", (0.0, dy, door_z + door_h * 0.5 - fw * 0.5), (W - 0.01, 0.026, fw), col, mat_black, bevel_width=0.003)
    hc.add_box("Door_Bot", (0.0, dy, door_z - door_h * 0.5 + fw * 0.5), (W - 0.01, 0.026, fw), col, mat_black, bevel_width=0.003)
    for side in (-1.0, 1.0):
        hc.add_box(f"Door_Stile_{side:+.0f}", (side * (W * 0.5 - fw * 0.5 - 0.005), dy, door_z), (fw, 0.026, door_h - 2 * fw), col, mat_black, bevel_width=0.003)
    hc.add_box("Door_Glass", (0.0, dy, door_z), (W - 2 * fw - 0.01, 0.008, door_h - 2 * fw), col, mat_glass)

    # Puxador tubular vertical em inox à esquerda
    hx = -W * 0.5 + 0.028
    hc.add_cylinder("Handle_Bar", (hx, dy - 0.038, door_z + 0.06), 0.009, 0.42, col, mat_chrome, vertices=16)
    for pz in (door_z - 0.11, door_z + 0.23):
        hc.add_cylinder(f"Handle_Mount_{pz:.2f}", (hx, dy - 0.022, pz), 0.008, 0.034, col, mat_chrome, rotation=(math.radians(90), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Cervejeira_Vidro")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "cervejeira_vidro", elevation_deg=15.0)


if __name__ == "__main__":
    main()
