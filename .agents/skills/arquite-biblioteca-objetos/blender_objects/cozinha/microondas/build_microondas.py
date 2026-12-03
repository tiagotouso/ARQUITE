"""
03 — Micro-ondas de Bancada (0.52m x 0.38m x 0.31m)
Carcaça em inox/preto, porta com visor escuro e puxador vertical, painel digital
com visor LED e teclado de membrana, pés de borracha e grade de ventilação traseira/lateral.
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
    W, D, H = 0.52, 0.38, 0.31
    foot_h = 0.014
    body_h = H - foot_h
    y_front = -D * 0.5
    y_back = D * 0.5

    # 1. 4 Pés de borracha
    for ix, fx in enumerate((-W * 0.5 + 0.05, W * 0.5 - 0.05)):
        for iy, fy in enumerate((-D * 0.5 + 0.05, D * 0.5 - 0.05)):
            kc.add_cylinder(
                f"Foot_{ix}_{iy}",
                (fx, fy, foot_h * 0.5),
                radius=0.018,
                depth=foot_h,
                col=col,
                mat=pal["rubber"],
            )

    # 2. Carcaça principal
    kc.add_box(
        "Microwave_Body",
        (0.0, 0.01, foot_h + body_h * 0.5),
        (W, D - 0.02, body_h),
        col,
        pal["inox"],
        bevel_width=0.006,
    )

    # 3. Porta frontal (lado esquerdo ~74% da largura)
    door_w = W * 0.72
    panel_w = W - door_w - 0.008
    door_cx = -W * 0.5 + door_w * 0.5 + 0.002
    panel_cx = W * 0.5 - panel_w * 0.5 - 0.002
    cz = foot_h + body_h * 0.5

    kc.add_box(
        "Door_Frame",
        (door_cx, y_front + 0.010, cz),
        (door_w, 0.022, body_h - 0.006),
        col,
        pal["inox"],
        bevel_width=0.004,
    )
    kc.add_box(
        "Door_Glass",
        (door_cx - 0.008, y_front - 0.001, cz),
        (door_w - 0.068, 0.006, body_h - 0.056),
        col,
        pal["dark_glass"],
        bevel_width=0.002,
    )
    # Puxador vertical em inox/preto na borda direita da porta
    kc.add_bar_handle(
        "Door_Handle",
        (door_cx + door_w * 0.5 - 0.020, y_front, cz),
        length=body_h - 0.075,
        orientation="V",
        col=col,
        mat=pal["black_metal"],
        standoff=0.026,
    )

    # 4. Painel de controle direito (display LED + botões numéricos + botão abrir)
    kc.add_box(
        "Control_Panel",
        (panel_cx, y_front + 0.010, cz),
        (panel_w, 0.020, body_h - 0.006),
        col,
        pal["dark_glass"],
        bevel_width=0.003,
    )
    kc.add_box(
        "LED_Screen",
        (panel_cx, y_front - 0.001, cz + 0.095),
        (panel_w - 0.032, 0.003, 0.032),
        col,
        pal["led_cyan"],
        bevel_width=0.0,
    )
    # Grade de botões do teclado (3x4)
    for row in range(4):
        for col_i in range(3):
            bx = panel_cx + (col_i - 1) * 0.030
            bz = cz + 0.040 - row * 0.028
            kc.add_box(
                f"Btn_{row}_{col_i}",
                (bx, y_front - 0.002, bz),
                (0.022, 0.003, 0.018),
                col,
                pal["gray_plastic"],
                bevel_width=0.001,
            )
    # Botão iniciar/cancelar inferior
    kc.add_box(
        "Btn_Start",
        (panel_cx, y_front - 0.002, cz - 0.095),
        (panel_w - 0.036, 0.005, 0.028),
        col,
        pal["inox"],
        bevel_width=0.002,
    )

    # 5. Ventilação lateral esquerda (270°) e traseira (180°)
    for s_idx in range(7):
        sz = cz - 0.07 + s_idx * 0.023
        kc.add_box(
            f"Vent_Left_{s_idx}",
            (-W * 0.5 - 0.001, 0.02, sz),
            (0.004, 0.14, 0.008),
            col,
            pal["black_plastic"],
            bevel_width=0.0005,
        )
    # Saliência traseira do magnetron + grade de exaustão + saída de cabo
    kc.add_box(
        "Back_Bumper",
        (0.0, y_back + 0.008, cz),
        (W - 0.08, 0.016, body_h - 0.06),
        col,
        pal["gray_plastic"],
        bevel_width=0.003,
    )
    for v_idx in range(6):
        kc.add_box(
            f"Back_Vent_{v_idx}",
            (0.09, y_back + 0.017, cz - 0.05 + v_idx * 0.020),
            (0.14, 0.003, 0.008),
            col,
            pal["black_plastic"],
            bevel_width=0.0,
        )
    kc.add_cylinder(
        "Power_Cord_Grommet",
        (-0.15, y_back + 0.022, foot_h + 0.05),
        radius=0.010,
        depth=0.024,
        col=col,
        mat=pal["rubber"],
        rotation=(math.radians(90), 0.0, 0.0),
    )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Microondas")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "microondas", elevation_deg=18.0)


if __name__ == "__main__":
    main()
