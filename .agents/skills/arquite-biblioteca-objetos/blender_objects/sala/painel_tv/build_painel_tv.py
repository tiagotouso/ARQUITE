"""
Painel de TV Planejado para Sala (2.20m x 0.34m x 1.65m)
Painel arquitetônico moderno sem TV acoplada: painel central claro acabamento travertino/off-white
com passa-fios central, abas laterais ripadas em madeira freijó com iluminação LED quente embutida,
prateleira superior fina e bancada inferior suspensa com 2 gavetas e nicho central.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if SALA_DIR not in sys.path:
    sys.path.insert(0, SALA_DIR)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402


def build(col, pal) -> None:
    W = 2.20
    H = 1.65
    back_y = 0.08
    back_t = 0.020

    # Materiais extras para o painel planejado
    mat_center = sr.make_ceramic("Painel_OffWhite_Matte", color=(0.89, 0.87, 0.83, 1.0), roughness=0.38, coat_weight=0.12)
    mat_wood = pal["wood"]
    mat_dark = pal["black_metal"]
    mat_led = pal["led_warm"]

    # 1. Estrutura traseira escura (base completa do painel)
    sc.add_box("Back_Frame", (0.0, back_y, H * 0.5), (W, back_t, H), col, mat_dark, bevel_width=0.002)

    # 2. Abas laterais ripadas em madeira freijó (esquerda e direita)
    wing_w = 0.44
    slat_w = 0.028
    slat_t = 0.024
    slat_y = back_y - back_t * 0.5 - slat_t * 0.5
    slats_per_side = 10

    for side in (-1, 1):
        start_x = side * (W * 0.5 - wing_w)
        step = wing_w / slats_per_side
        for i in range(slats_per_side):
            sx = start_x + side * ((i + 0.5) * step)
            sc.add_box(
                f"Slat_{'L' if side < 0 else 'R'}_{i}",
                (sx, slat_y, H * 0.5),
                (slat_w, slat_t, H - 0.006),
                col,
                mat_wood,
                bevel_width=0.002,
            )

    # 3. Painel central destacado em off-white fosco (onde vai a TV)
    center_w = W - 2 * wing_w - 0.04  # ~1.28 m
    center_t = 0.036
    center_y = back_y - back_t * 0.5 - center_t * 0.5
    sc.add_box("Center_Panel", (0.0, center_y, H * 0.5 + 0.04), (center_w, center_t, H - 0.14), col, mat_center, bevel_width=0.004)

    # Fitas LED verticais embutidas atrás das bordas do painel central
    for side in (-1, 1):
        sc.add_box(
            f"LED_Vertical_{'L' if side < 0 else 'R'}",
            (side * (center_w * 0.5 + 0.004), back_y - back_t * 0.5 - 0.006, H * 0.5 + 0.04),
            (0.008, 0.008, H - 0.20),
            col,
            mat_led,
            bevel_width=0.0,
        )

    # Passa-fios circular central para cabos da TV
    sc.add_cylinder(
        "Cable_Grommet_Outer",
        (0.0, center_y - center_t * 0.5 - 0.002, 0.88),
        0.032,
        0.006,
        col,
        mat_dark,
        rotation=(math.radians(90), 0.0, 0.0),
    )
    sc.add_cylinder(
        "Cable_Grommet_Inner",
        (0.0, center_y - center_t * 0.5 - 0.004, 0.88),
        0.022,
        0.005,
        col,
        pal["black_plastic"],
        rotation=(math.radians(90), 0.0, 0.0),
    )

    # 4. Prateleira superior decorativa em madeira + fita LED sob ela
    top_z = H - 0.11
    top_d = 0.20
    top_y = back_y - back_t * 0.5 - top_d * 0.5
    sc.add_box("Top_Shelf", (0.0, top_y, top_z), (W - 0.06, top_d, 0.028), col, mat_wood, bevel_width=0.003)
    sc.add_box("Top_Shelf_LED", (0.0, back_y - back_t * 0.5 - 0.045, top_z - 0.016), (center_w - 0.04, 0.008, 0.005), col, mat_led, bevel_width=0.0)

    # 5. Bancada inferior suspensa com 2 gavetas laterais + nicho central aberto
    bench_w = W - 0.04
    bench_d = 0.34
    bench_h = 0.24
    bench_z = 0.16
    bench_y = back_y - back_t * 0.5 - bench_d * 0.5

    # Tampo superior e base da bancada
    sc.add_box("Bench_Top", (0.0, bench_y, bench_z + bench_h * 0.5), (bench_w, bench_d, 0.026), col, mat_wood, bevel_width=0.003)
    sc.add_box("Bench_Bottom", (0.0, bench_y, bench_z - bench_h * 0.5), (bench_w, bench_d, 0.024), col, mat_wood, bevel_width=0.003)
    # Laterais da bancada e divisórias internas do nicho central
    for sx in (-bench_w * 0.5 + 0.012, -0.34, 0.34, bench_w * 0.5 - 0.012):
        sc.add_box(f"Bench_Div_{sx:+.2f}", (sx, bench_y, bench_z), (0.022, bench_d - 0.01, bench_h - 0.02), col, mat_wood, bevel_width=0.002)
    # Fundo do nicho central
    sc.add_box("Niche_Back", (0.0, back_y - back_t * 0.5 - 0.015, bench_z), (0.68, 0.016, bench_h - 0.02), col, mat_dark, bevel_width=0.001)

    # 2 frentes de gaveta laterais em off-white com friso cava superior
    drawer_w = (bench_w * 0.5 - 0.34) - 0.026
    for side in (-1, 1):
        dx = side * (0.34 + drawer_w * 0.5 + 0.012)
        sc.add_box(
            f"Drawer_Front_{'L' if side < 0 else 'R'}",
            (dx, bench_y - bench_d * 0.5 + 0.006, bench_z - 0.008),
            (drawer_w, 0.020, bench_h - 0.056),
            col,
            mat_center,
            bevel_width=0.003,
        )
        # Puxador cava metálico discreto no topo da gaveta
        sc.add_box(
            f"Drawer_Pull_{'L' if side < 0 else 'R'}",
            (dx, bench_y - bench_d * 0.5 + 0.010, bench_z + bench_h * 0.5 - 0.026),
            (drawer_w * 0.45, 0.008, 0.012),
            col,
            mat_dark,
            bevel_width=0.001,
        )

    # 6. Traseira realista (180°): réguas francesas de fixação + canaleta de cabos
    for idx, rz in enumerate((0.26, 0.85, H - 0.22)):
        sc.add_box(f"Wall_Cleat_{idx}", (0.0, back_y + back_t * 0.5 + 0.009, rz), (W - 0.14, 0.018, 0.070), col, mat_wood, bevel_width=0.0015)
    sc.add_box("Cable_Channel", (0.0, back_y + back_t * 0.5 + 0.008, 0.52), (0.075, 0.016, 0.76), col, pal["black_plastic"], bevel_width=0.002)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Painel_TV")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "painel_tv", elevation_deg=14.0)


if __name__ == "__main__":
    main()
