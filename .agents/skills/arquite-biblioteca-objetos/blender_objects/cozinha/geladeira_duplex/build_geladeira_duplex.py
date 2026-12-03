"""
01 — Geladeira Duplex Inox (0.70m x 0.72m x 1.85m)
Duas portas com puxadores verticais, painel digital frontal, dispenser de água,
borrachas de vedação, dobradiça superior, pés niveladores e grade condensadora traseira.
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
    W, D, H = 0.70, 0.70, 1.85
    foot_h = 0.032
    door_t = 0.062
    gasket_t = 0.012
    body_d = D - door_t - gasket_t
    body_h = H - foot_h

    y_front_door = -D * 0.5
    y_gasket = y_front_door + door_t
    y_body_front = y_gasket + gasket_t
    y_body_center = y_body_front + body_d * 0.5
    y_back = D * 0.5

    # 1. Pés niveladores + rodapé ventilado frontal
    for ix, fx in enumerate((-W * 0.5 + 0.06, W * 0.5 - 0.06)):
        for iy, fy in enumerate((-D * 0.5 + 0.08, D * 0.5 - 0.08)):
            kc.add_cylinder(
                f"Foot_{ix}_{iy}",
                (fx, fy, foot_h * 0.5),
                radius=0.022,
                depth=foot_h,
                col=col,
                mat=pal["rubber"],
            )
    kc.add_box(
        "Front_Kick_Grille",
        (0.0, y_body_front + 0.02, foot_h * 0.55),
        (W - 0.04, 0.03, foot_h * 0.85),
        col,
        pal["black_plastic"],
        bevel_width=0.002,
    )

    # 2. Gabinete principal (laterais e topo em cinza escuro/inox fosco)
    kc.add_box(
        "Fridge_Cabinet",
        (0.0, y_body_center, foot_h + body_h * 0.5),
        (W, body_d, body_h),
        col,
        pal["gray_plastic"],
        bevel_width=0.008,
    )

    # 3. Borrachas de vedação (freezer superior + refrigerador inferior)
    split_z = 1.28
    gap = 0.014
    z_low_min, z_low_max = foot_h + 0.01, split_z - gap * 0.5
    z_top_min, z_top_max = split_z + gap * 0.5, H - 0.006

    for label, z0, z1 in (("Lower", z_low_min, z_low_max), ("Upper", z_top_min, z_top_max)):
        kc.add_box(
            f"Gasket_{label}",
            (0.0, y_gasket + gasket_t * 0.5, (z0 + z1) * 0.5),
            (W - 0.022, gasket_t + 0.004, (z1 - z0) - 0.018),
            col,
            pal["rubber"],
            bevel_width=0.002,
        )
        # Porta em inox escovado com bordas arredondadas
        kc.add_box(
            f"Door_{label}",
            (0.0, y_front_door + door_t * 0.5, (z0 + z1) * 0.5),
            (W - 0.004, door_t, z1 - z0),
            col,
            pal["inox"],
            bevel_width=0.010,
            bevel_segments=4,
        )

    # 4. Puxadores tubulares em inox/preto fosco (lado esquerdo das portas)
    hx = -W * 0.5 + 0.055
    kc.add_bar_handle("Handle_Upper", (hx, y_front_door, split_z + 0.17), 0.24, "V", col, pal["black_metal"], standoff=0.036)
    kc.add_bar_handle("Handle_Lower", (hx, y_front_door, split_z - 0.23), 0.34, "V", col, pal["black_metal"], standoff=0.036)

    # 5. Painel digital + Dispenser de água na porta inferior
    kc.add_box(
        "Digital_Panel",
        (0.0, y_front_door - 0.002, split_z + 0.24),
        (0.14, 0.006, 0.22),
        col,
        pal["dark_glass"],
        bevel_width=0.002,
    )
    kc.add_box(
        "Digital_Display_LED",
        (0.0, y_front_door - 0.0055, split_z + 0.29),
        (0.075, 0.002, 0.028),
        col,
        pal["led_cyan"],
        bevel_width=0.0,
    )
    # Nicho do dispenser de água
    disp_z = 1.02
    kc.add_box(
        "Dispenser_Frame",
        (0.0, y_front_door - 0.002, disp_z),
        (0.16, 0.010, 0.23),
        col,
        pal["black_plastic"],
        bevel_width=0.004,
    )
    kc.add_box(
        "Dispenser_Paddle",
        (0.0, y_front_door - 0.006, disp_z - 0.015),
        (0.08, 0.006, 0.10),
        col,
        pal["inox"],
        bevel_width=0.002,
    )
    kc.add_box(
        "Dispenser_Tray",
        (0.0, y_front_door - 0.015, disp_z - 0.105),
        (0.14, 0.028, 0.014),
        col,
        pal["chrome"],
        bevel_width=0.002,
    )

    # 6. Dobradiça superior direita com capa plástica
    kc.add_box(
        "Top_Hinge_Cover",
        (W * 0.5 - 0.055, y_front_door + 0.05, H + 0.008),
        (0.075, 0.09, 0.020),
        col,
        pal["black_plastic"],
        bevel_width=0.004,
    )

    # 7. Traseira realista (180°): nicho do compressor + grade condensadora + cabo
    # Grade condensadora preta (tubos horizontais + 2 verticais)
    for idx in range(16):
        gz = 0.52 + idx * 0.072
        kc.add_cylinder(
            f"Condenser_Tube_{idx}",
            (0.0, y_back + 0.016, gz),
            radius=0.004,
            depth=W - 0.14,
            col=col,
            mat=pal["black_metal"],
            rotation=(0.0, math.radians(90), 0.0),
            vertices=12,
        )
    for s_idx, sx in enumerate((-W * 0.5 + 0.10, W * 0.5 - 0.10)):
        kc.add_cylinder(
            f"Condenser_Rail_{s_idx}",
            (sx, y_back + 0.012, 1.06),
            radius=0.005,
            depth=1.14,
            col=col,
            mat=pal["black_metal"],
            vertices=12,
        )
    # Tampa/grade do compartimento do compressor embaixo
    kc.add_box(
        "Compressor_Bay",
        (0.0, y_back - 0.002, 0.22),
        (W - 0.08, 0.018, 0.30),
        col,
        pal["black_metal"],
        bevel_width=0.002,
    )
    # Compressor cilíndrico visível parcialmente
    kc.add_cylinder(
        "Compressor_Unit",
        (-0.10, y_back - 0.03, 0.18),
        radius=0.085,
        depth=0.18,
        col=col,
        mat=pal["cast_iron"],
    )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Geladeira_Duplex")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "geladeira_duplex", elevation_deg=14.0)


if __name__ == "__main__":
    main()
