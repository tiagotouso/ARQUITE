"""
14 — Airfryer / Fritadeira Elétrica (0.28m x 0.32m x 0.33m)
Corpo arredondado preto fosco com anel decorativo em inox, painel digital touch
inclinado no topo frontal, cesto removível com puxador ergonômico e grade de
exaustão traseira.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COZINHA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if COZINHA_DIR not in sys.path:
    sys.path.insert(0, COZINHA_DIR)

import kitchen_common as kc  # noqa: E402
from kitchen_common import sr  # noqa: E402


def build(col, pal) -> None:
    # 1. Pés de borracha
    for i in range(4):
        ang = math.radians(45 + i * 90)
        kc.add_cylinder(f"Foot_{i}", (math.cos(ang) * 0.095, math.sin(ang) * 0.105, 0.006), 0.016, 0.012, col, pal["rubber"])

    # 2. Corpo principal arredondado (bloco quadrado bem chanfrado)
    kc.add_box("Body_Main", (0.0, 0.0, 0.168), (0.27, 0.29, 0.312), col, pal["black_plastic"], bevel_width=0.048, bevel_segments=6)

    # Faixa decorativa em inox no topo
    kc.add_box("Top_Inox_Accent", (0.0, -0.015, 0.318), (0.21, 0.22, 0.014), col, pal["inox"], bevel_width=0.006)

    # 3. Painel digital touch na parte frontal superior (-Y)
    kc.add_box(
        "Touch_Panel",
        (0.0, -0.136, 0.262),
        (0.16, 0.014, 0.072),
        col,
        pal["dark_glass"],
        bevel_width=0.004,
        rotation=(math.radians(-18), 0.0, 0.0),
    )
    kc.add_box(
        "Touch_LED",
        (0.0, -0.144, 0.266),
        (0.085, 0.003, 0.026),
        col,
        pal["led_cyan"],
        bevel_width=0.0,
        rotation=(math.radians(-18), 0.0, 0.0),
    )

    # 4. Gaveta / cesto frontal removível (linha de divisão + frente + puxador)
    kc.add_box("Basket_Front", (0.0, -0.146, 0.105), (0.21, 0.024, 0.155), col, pal["black_metal"], bevel_width=0.014, bevel_segments=4)
    kc.add_box("Basket_Inox_Strip", (0.0, -0.159, 0.172), (0.185, 0.006, 0.014), col, pal["inox"], bevel_width=0.002)
    # Puxador vertical robusto do cesto
    kc.add_bar_handle("Basket_Handle", (0.0, -0.156, 0.105), 0.115, "V", col, pal["black_plastic"], standoff=0.036)
    # Botão de destravar o cesto em cima do puxador
    kc.add_cylinder("Basket_Release_Btn", (0.0, -0.185, 0.152), 0.009, 0.008, col, pal["chrome"])

    # 5. Grade de exaustão de ar quente traseira (180°) + batente afastador
    kc.add_box("Back_Vent_Housing", (0.0, 0.148, 0.185), (0.14, 0.024, 0.095), col, pal["black_plastic"], bevel_width=0.006)
    for v_idx in range(5):
        kc.add_box(
            f"Back_Vent_Slot_{v_idx}",
            (0.0, 0.161, 0.155 + v_idx * 0.015),
            (0.11, 0.004, 0.006),
            col,
            pal["gray_plastic"],
            bevel_width=0.0,
        )
    kc.add_cylinder("Cord_Grommet", (0.0, 0.150, 0.048), 0.010, 0.022, col, pal["rubber"], rotation=(math.radians(90), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Airfryer")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "airfryer", elevation_deg=18.0)


if __name__ == "__main__":
    main()
