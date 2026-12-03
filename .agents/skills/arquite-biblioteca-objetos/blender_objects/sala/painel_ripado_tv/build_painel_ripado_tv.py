"""
06 — Painel Ripado de Parede para TV (1.80m x 0.08m x 1.35m)
Base traseira escura em contraste com 36 ripas verticais em madeira freijó,
prateleira superior em madeira com borda chanfrada, fita LED quente sutil e
trilhos traseiros de fixação em parede.
"""

from __future__ import annotations

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if SALA_DIR not in sys.path:
    sys.path.insert(0, SALA_DIR)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, H = 1.80, 1.35
    back_t = 0.018
    slat_t = 0.022
    slat_w = 0.032

    # 1. Placa de fundo escura (cria profundidade nos vãos entre as ripas)
    sc.add_box("Back_Board", (0.0, 0.015, H * 0.5), (W, back_t, H), col, pal["black_metal"], bevel_width=0.002)

    # 2. Ripas verticais em madeira freijó (em -Y)
    num_slats = 36
    step = (W - 0.024) / num_slats
    for i in range(num_slats):
        sx = -W * 0.5 + 0.012 + (i + 0.5) * step
        sc.add_box(
            f"Slat_{i}",
            (sx, 0.015 - back_t * 0.5 - slat_t * 0.5, H * 0.5),
            (slat_w, slat_t, H - 0.004),
            col,
            pal["wood"],
            bevel_width=0.002,
        )

    # 3. Prateleira superior decorativa em madeira + fita LED quente sob ela
    shelf_z = H - 0.16
    shelf_d = 0.18
    sc.add_box("Top_Shelf", (0.0, -shelf_d * 0.5, shelf_z), (W - 0.04, shelf_d, 0.028), col, pal["wood"], bevel_width=0.003)
    sc.add_box("LED_Strip", (0.0, -0.020, shelf_z - 0.016), (W - 0.14, 0.008, 0.005), col, pal["led_warm"], bevel_width=0.0)

    # 4. Réguas traseiras de fixação na parede + passagem de cabos (180°)
    for r_idx, rz in enumerate((0.22, H - 0.22)):
        sc.add_box(f"Mount_Cleat_{r_idx}", (0.0, 0.032, rz), (W - 0.12, 0.016, 0.065), col, pal["wood"], bevel_width=0.001)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Painel_Ripado_TV")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "painel_ripado_tv", elevation_deg=14.0)


if __name__ == "__main__":
    main()
