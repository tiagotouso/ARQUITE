"""
17 — Fogão 5 Bocas Inox com Tripla Chama (0.76m x 0.64m x 0.92m)
Mesa larga em inox com 4 queimadores nos cantos + 1 queimador central tripla-chama,
trempes de ferro fundido, tampa de vidro temperado, painel frontal com 6 botões +
display timer LED, forno amplo com visor escuro e puxador cromado.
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
    W, D, H = 0.76, 0.64, 0.92
    foot_h = 0.065
    body_h = H - foot_h
    y_front = -D * 0.5
    y_back = D * 0.5

    # 1. 4 Pés estruturais
    for ix, fx in enumerate((-W * 0.5 + 0.06, W * 0.5 - 0.06)):
        for iy, fy in enumerate((-D * 0.5 + 0.06, D * 0.5 - 0.06)):
            kc.add_cylinder(f"Foot_{ix}_{iy}", (fx, fy, foot_h * 0.5), 0.022, foot_h, col, pal["black_plastic"], bevel_width=0.002)

    # 2. Corpo principal em inox + mesa superior
    kc.add_box("Stove_Body", (0.0, 0.0, foot_h + body_h * 0.5), (W, D, body_h), col, pal["inox"], bevel_width=0.005)
    kc.add_box("Cooktop_Rim", (0.0, 0.0, H + 0.009), (W + 0.008, D + 0.006, 0.018), col, pal["inox"], bevel_width=0.003)
    kc.add_box("Cooktop_Deck", (0.0, -0.01, H + 0.018), (W - 0.04, D - 0.07, 0.004), col, pal["black_metal"], bevel_width=0.001)

    # 3. 5 Queimadores (4 cantos + 1 tripla-chama central) e trempes de ferro fundido
    burners = [
        (-0.23, -0.13, 0.044, 0.21),  # frente esq
        (0.23, -0.13, 0.038, 0.21),   # frente dir
        (-0.23, 0.12, 0.038, 0.21),   # fundo esq
        (0.23, 0.12, 0.032, 0.21),    # fundo dir
        (0.0, -0.005, 0.062, 0.24),   # central tripla-chama
    ]
    for b_idx, (bx, by, br, gw) in enumerate(burners):
        kc.add_cylinder(f"Burner_Base_{b_idx}", (bx, by, H + 0.027), br * 0.86, 0.014, col, pal["chrome"])
        kc.add_cylinder(f"Burner_Cap_{b_idx}", (bx, by, H + 0.036), br, 0.006, col, pal["cast_iron"], bevel_width=0.0015)
        if b_idx == 4:
            # Coroa interna da tripla-chama
            kc.add_cylinder("Triple_Inner_Cap", (bx, by, H + 0.040), br * 0.42, 0.005, col, pal["chrome"])
        gz = H + 0.046
        for sy in (-gw * 0.5, gw * 0.5):
            kc.add_box(f"Grate_{b_idx}_H_{sy:.2f}", (bx, by + sy, gz), (gw, 0.010, 0.012), col, pal["cast_iron"], bevel_width=0.002)
        for sx in (-gw * 0.5, gw * 0.5):
            kc.add_box(f"Grate_{b_idx}_V_{sx:.2f}", (bx + sx, by, gz), (0.010, gw, 0.012), col, pal["cast_iron"], bevel_width=0.002)
        for ang_deg in (45, 135, 225, 315):
            rad = math.radians(ang_deg)
            kc.add_box(
                f"Grate_{b_idx}_Arm_{ang_deg}",
                (bx + math.cos(rad) * (gw * 0.30), by + math.sin(rad) * (gw * 0.30), gz),
                (gw * 0.40, 0.009, 0.012),
                col,
                pal["cast_iron"],
                bevel_width=0.0015,
                rotation=(0.0, 0.0, rad),
            )

    # 4. Tampa traseira de vidro temperado aberta
    lid_h = 0.54
    kc.add_box("Glass_Lid", (0.0, y_back - 0.015, H + 0.02 + lid_h * 0.5), (W - 0.01, 0.008, lid_h), col, pal["glass"], bevel_width=0.002)
    for hx in (-W * 0.5 + 0.06, W * 0.5 - 0.06):
        kc.add_box(f"Lid_Hinge_{hx:.2f}", (hx, y_back - 0.015, H + 0.025), (0.034, 0.028, 0.032), col, pal["black_plastic"], bevel_width=0.003)

    # 5. Painel frontal com 6 botões (3 esq + timer digital central + 3 dir)
    panel_z = H - 0.056
    kc.add_box("Control_Panel", (0.0, y_front - 0.008, panel_z), (W - 0.006, 0.024, 0.108), col, pal["black_metal"], bevel_width=0.003)
    kc.add_box("Timer_LED", (0.0, y_front - 0.021, panel_z), (0.095, 0.003, 0.032), col, pal["led_cyan"], bevel_width=0.0)
    knob_xs = (-0.30, -0.21, -0.12, 0.12, 0.21, 0.30)
    for k_idx, kx in enumerate(knob_xs):
        kc.add_cylinder(f"Knob_Base_{k_idx}", (kx, y_front - 0.024, panel_z), 0.021, 0.018, col, pal["black_plastic"], rotation=(math.radians(90), 0.0, 0.0), bevel_width=0.002)
        kc.add_box(f"Knob_Grip_{k_idx}", (kx, y_front - 0.036, panel_z), (0.010, 0.018, 0.036), col, pal["chrome"], bevel_width=0.0015)

    # 6. Porta larga do forno com visor escuro + puxador cromado
    door_z0, door_z1 = foot_h + 0.06, H - 0.128
    door_cz = (door_z0 + door_z1) * 0.5
    door_h = door_z1 - door_z0
    kc.add_box("Oven_Door_Frame", (0.0, y_front - 0.016, door_cz), (W - 0.016, 0.032, door_h), col, pal["inox"], bevel_width=0.004)
    kc.add_box("Oven_Door_Glass", (0.0, y_front - 0.033, door_cz - 0.02), (W - 0.10, 0.006, door_h - 0.15), col, pal["dark_glass"], bevel_width=0.002)
    kc.add_bar_handle("Oven_Handle", (0.0, y_front - 0.032, door_z1 - 0.048), W - 0.14, "H", col, pal["chrome"], standoff=0.036)

    # 7. Traseira (180°)
    kc.add_box("Back_Plate", (0.0, y_back + 0.004, foot_h + body_h * 0.5), (W - 0.04, 0.008, body_h - 0.04), col, pal["gray_plastic"], bevel_width=0.001)
    kc.add_cylinder("Gas_Inlet", (W * 0.5 - 0.10, y_back + 0.024, H - 0.14), 0.012, 0.042, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Fogao_5_Bocas")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "fogao_5_bocas", elevation_deg=18.0)


if __name__ == "__main__":
    main()
