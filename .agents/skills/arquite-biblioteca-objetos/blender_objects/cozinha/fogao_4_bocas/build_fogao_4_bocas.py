"""
02 — Fogão 4 Bocas com Forno (0.56m x 0.62m x 0.90m)
Mesa em inox com 4 queimadores e trempes de ferro fundido, tampa traseira de vidro
articulada, painel frontal inclinado com 5 botões, porta do forno com visor escuro,
puxador metálico, pés niveladores e traseira com entrada de gás e ventilação.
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
    W, D, H = 0.56, 0.62, 0.90
    foot_h = 0.065
    body_h = H - foot_h
    y_front = -D * 0.5
    y_back = D * 0.5

    # 1. 4 Pés estruturais
    for ix, fx in enumerate((-W * 0.5 + 0.05, W * 0.5 - 0.05)):
        for iy, fy in enumerate((-D * 0.5 + 0.06, D * 0.5 - 0.06)):
            kc.add_cylinder(
                f"Foot_{ix}_{iy}",
                (fx, fy, foot_h * 0.5),
                radius=0.020,
                depth=foot_h,
                col=col,
                mat=pal["black_plastic"],
                bevel_width=0.002,
            )

    # 2. Corpo principal em inox escovado
    kc.add_box(
        "Stove_Body",
        (0.0, 0.0, foot_h + body_h * 0.5),
        (W, D, body_h),
        col,
        pal["inox"],
        bevel_width=0.005,
    )

    # 3. Mesa superior em inox com rebaixo e borda elevada
    kc.add_box(
        "Cooktop_Rim",
        (0.0, 0.0, H + 0.008),
        (W + 0.006, D + 0.006, 0.018),
        col,
        pal["inox"],
        bevel_width=0.003,
    )
    kc.add_box(
        "Cooktop_Deck",
        (0.0, -0.01, H + 0.017),
        (W - 0.04, D - 0.07, 0.004),
        col,
        pal["black_metal"],
        bevel_width=0.001,
    )

    # 4. 4 Queimadores + Trempes individuais de ferro fundido
    burners = [
        (-0.135, -0.125, 0.048),  # frente esquerda (grande)
        (0.135, -0.125, 0.038),   # frente direita (médio)
        (-0.135, 0.115, 0.038),   # fundo esquerda (médio)
        (0.135, 0.115, 0.032),    # fundo direita (pequeno)
    ]
    for b_idx, (bx, by, br) in enumerate(burners):
        # Base de alumínio do queimador
        kc.add_cylinder(
            f"Burner_Base_{b_idx}",
            (bx, by, H + 0.026),
            radius=br * 0.85,
            depth=0.014,
            col=col,
            mat=pal["chrome"],
        )
        # Espalhador preto fosco
        kc.add_cylinder(
            f"Burner_Cap_{b_idx}",
            (bx, by, H + 0.035),
            radius=br,
            depth=0.006,
            col=col,
            mat=pal["cast_iron"],
            bevel_width=0.0015,
        )
        # Trempe quadrada de ferro fundido (4 hastes + moldura)
        gw = 0.21
        gz = H + 0.044
        for side_y in (-gw * 0.5, gw * 0.5):
            kc.add_box(f"Grate_{b_idx}_H_{side_y:.2f}", (bx, by + side_y, gz), (gw, 0.010, 0.012), col, pal["cast_iron"], bevel_width=0.002)
        for side_x in (-gw * 0.5, gw * 0.5):
            kc.add_box(f"Grate_{b_idx}_V_{side_x:.2f}", (bx + side_x, by, gz), (0.010, gw, 0.012), col, pal["cast_iron"], bevel_width=0.002)
        # 4 dedos apontando para o centro
        for ang_deg in (45, 135, 225, 315):
            rad = math.radians(ang_deg)
            kc.add_box(
                f"Grate_{b_idx}_Arm_{ang_deg}",
                (bx + math.cos(rad) * 0.068, by + math.sin(rad) * 0.068, gz),
                (0.085, 0.009, 0.012),
                col,
                pal["cast_iron"],
                bevel_width=0.0015,
                rotation=(0.0, 0.0, rad),
            )

    # 5. Tampa traseira de vidro temperado aberta (vertical em +Y)
    lid_h = 0.52
    kc.add_box(
        "Glass_Lid",
        (0.0, y_back - 0.015, H + 0.02 + lid_h * 0.5),
        (W - 0.01, 0.008, lid_h),
        col,
        pal["glass"],
        bevel_width=0.002,
    )
    # Dobradiças da tampa de vidro
    for hx in (-W * 0.5 + 0.05, W * 0.5 - 0.05):
        kc.add_box(
            f"Lid_Hinge_{hx:.2f}",
            (hx, y_back - 0.015, H + 0.025),
            (0.032, 0.028, 0.032),
            col,
            pal["black_plastic"],
            bevel_width=0.003,
        )

    # 6. Painel frontal com 5 manípulos (4 bocas + forno)
    panel_z = H - 0.055
    kc.add_box(
        "Control_Panel",
        (0.0, y_front - 0.008, panel_z),
        (W - 0.006, 0.024, 0.105),
        col,
        pal["black_metal"],
        bevel_width=0.003,
    )
    knob_xs = (-0.20, -0.10, 0.0, 0.10, 0.20)
    for k_idx, kx in enumerate(knob_xs):
        kc.add_cylinder(
            f"Knob_Base_{k_idx}",
            (kx, y_front - 0.024, panel_z),
            radius=0.022,
            depth=0.018,
            col=col,
            mat=pal["black_plastic"],
            rotation=(math.radians(90), 0.0, 0.0),
            bevel_width=0.002,
        )
        kc.add_box(
            f"Knob_Grip_{k_idx}",
            (kx, y_front - 0.036, panel_z),
            (0.010, 0.018, 0.038),
            col,
            pal["chrome"],
            bevel_width=0.0015,
        )

    # 7. Porta do forno com visor de vidro escuro + puxador horizontal
    door_z0, door_z1 = foot_h + 0.06, H - 0.125
    door_cz = (door_z0 + door_z1) * 0.5
    door_h = door_z1 - door_z0
    kc.add_box(
        "Oven_Door_Frame",
        (0.0, y_front - 0.016, door_cz),
        (W - 0.016, 0.032, door_h),
        col,
        pal["inox"],
        bevel_width=0.004,
    )
    kc.add_box(
        "Oven_Door_Glass",
        (0.0, y_front - 0.033, door_cz - 0.02),
        (W - 0.085, 0.006, door_h - 0.15),
        col,
        pal["dark_glass"],
        bevel_width=0.002,
    )
    kc.add_bar_handle(
        "Oven_Handle",
        (0.0, y_front - 0.032, door_z1 - 0.048),
        length=W - 0.12,
        orientation="H",
        col=col,
        mat=pal["chrome"],
        standoff=0.034,
    )

    # 8. Traseira realista (180°): chapa galvanizada + saída de gás + ventilação
    kc.add_box(
        "Back_Plate",
        (0.0, y_back + 0.004, foot_h + body_h * 0.5),
        (W - 0.04, 0.008, body_h - 0.04),
        col,
        pal["gray_plastic"],
        bevel_width=0.001,
    )
    kc.add_cylinder(
        "Gas_Inlet",
        (W * 0.5 - 0.09, y_back + 0.024, H - 0.14),
        radius=0.012,
        depth=0.042,
        col=col,
        mat=pal["chrome"],
        rotation=(math.radians(90), 0.0, 0.0),
    )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Fogao_4_Bocas")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "fogao_4_bocas", elevation_deg=18.0)


if __name__ == "__main__":
    main()
