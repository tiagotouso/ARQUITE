"""
22 — Lava-louças 14 Serviços em Inox (0.60m x 0.60m x 0.85m)
Gabinete em aço inox escovado com tampo superior, rodapé frontal recuado, pés
niveladores, porta frontal com puxador horizontal em preto fosco, painel superior
em vidro escuro com display LED e botões de programas, e traseira com conexões
de entrada de água, saída de dreno e cabo de força.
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
    W, D, H = 0.60, 0.60, 0.85
    foot_h = 0.025
    kick_h = 0.095
    top_t = 0.028
    door_t = 0.042
    panel_h = 0.115
    y_front = -D * 0.5
    y_back = D * 0.5

    # 1. 4 Pés niveladores + rodapé frontal recuado
    for ix, fx in enumerate((-W * 0.5 + 0.06, W * 0.5 - 0.06)):
        for iy, fy in enumerate((-D * 0.5 + 0.07, D * 0.5 - 0.07)):
            kc.add_cylinder(f"Foot_{ix}_{iy}", (fx, fy, foot_h * 0.5), 0.018, foot_h, col, pal["rubber"])
    kc.add_box("Kick_Plate", (0.0, y_front + 0.055, foot_h + kick_h * 0.5), (W - 0.016, 0.03, kick_h), col, pal["black_plastic"], bevel_width=0.002)

    # 2. Gabinete principal + tampo superior
    body_h = H - foot_h - top_t
    kc.add_box("Cabinet_Body", (0.0, 0.02, foot_h + body_h * 0.5), (W, D - 0.04, body_h), col, pal["gray_plastic"], bevel_width=0.005)
    kc.add_box("Top_Lid", (0.0, 0.0, H - top_t * 0.5), (W + 0.004, D + 0.004, top_t), col, pal["inox"], bevel_width=0.004)

    # 3. Porta frontal em aço inox escovado (abaixo do painel de controle)
    door_z0 = foot_h + kick_h + 0.004
    door_z1 = H - top_t - panel_h - 0.004
    door_h = door_z1 - door_z0
    kc.add_box(
        "Front_Door",
        (0.0, y_front + door_t * 0.5, (door_z0 + door_z1) * 0.5),
        (W - 0.006, door_t, door_h),
        col,
        pal["inox"],
        bevel_width=0.006,
        bevel_segments=4,
    )
    # Puxador horizontal longo no topo da porta
    kc.add_bar_handle("Door_Handle", (0.0, y_front, door_z1 - 0.045), W - 0.12, "H", col, pal["black_metal"], standoff=0.032)

    # 4. Painel de controle superior frontal em vidro escuro + display LED + botões
    panel_cz = H - top_t - panel_h * 0.5
    kc.add_box("Control_Panel", (0.0, y_front + door_t * 0.5, panel_cz), (W - 0.006, door_t, panel_h), col, pal["dark_glass"], bevel_width=0.004)
    # Display central LED ciano
    kc.add_box("LED_Display", (0.0, y_front - 0.002, panel_cz), (0.095, 0.003, 0.034), col, pal["led_cyan"], bevel_width=0.0)
    # Botão liga/desliga à esquerda
    kc.add_cylinder("Power_Btn", (-0.22, y_front - 0.004, panel_cz), 0.014, 0.008, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))
    # 5 botões de programas à direita/esquerda do display
    for b_idx, bx in enumerate((-0.14, -0.09, 0.09, 0.14, 0.20)):
        kc.add_box(f"Prog_Btn_{b_idx}", (bx, y_front - 0.003, panel_cz), (0.026, 0.006, 0.018), col, pal["inox"], bevel_width=0.0015)

    # 5. Traseira realista (180°): chapa + entrada de água + saída de dreno + cabo
    kc.add_box("Back_Panel", (0.0, y_back + 0.004, foot_h + body_h * 0.5), (W - 0.04, 0.008, body_h - 0.04), col, pal["gray_plastic"], bevel_width=0.001)
    kc.add_cylinder("Water_Inlet", (-0.16, y_back + 0.024, foot_h + 0.14), 0.014, 0.042, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))
    kc.add_cylinder("Drain_Outlet", (-0.08, y_back + 0.026, foot_h + 0.14), 0.016, 0.048, col, pal["black_plastic"], rotation=(math.radians(90), 0.0, 0.0))
    kc.add_cylinder("Power_Cord", (0.16, y_back + 0.018, foot_h + 0.12), 0.010, 0.030, col, pal["rubber"], rotation=(math.radians(90), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Lava_Loucas")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "lava_loucas", elevation_deg=16.0)


if __name__ == "__main__":
    main()
