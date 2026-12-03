"""
15 — Tapete de Sala Retangular (2.40m x 1.70m x 0.018m)
Corpo retangular amplo em trama de tecido bege/areia com borda costurada escura
e franjas sutis nas extremidades laterais.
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
    W, D, H = 2.40, 1.70, 0.016
    border = 0.055

    # 1. Base antiderrapante inferior fina
    sc.add_box("Rug_Backing", (0.0, 0.0, 0.002), (W - 0.02, D - 0.02, 0.004), col, pal["rubber"], bevel_width=0.001)

    # 2. Tapete principal + moldura geométrica de borda
    sc.add_box("Rug_Border_Base", (0.0, 0.0, 0.009), (W, D, H), col, pal["rug_border"], bevel_width=0.006)
    sc.add_box("Rug_Inner_Field", (0.0, 0.0, 0.011), (W - 2 * border, D - 2 * border, H), col, pal["rug_fabric"], bevel_width=0.005)
    # Faixas geométricas sutis internas
    for sy in (-D * 0.25, D * 0.25):
        sc.add_box(f"Rug_Stripe_{sy:.2f}", (0.0, sy, 0.0125), (W - 2 * border - 0.08, 0.045, H - 0.001), col, pal["rug_border"], bevel_width=0.003)

    # 3. Franjas nas extremidades esquerda e direita (-X e +X)
    num_tassels = 26
    for side in (-1.0, 1.0):
        for i in range(num_tassels):
            ty = -D * 0.5 + 0.05 + i * ((D - 0.10) / (num_tassels - 1))
            sc.add_box(
                f"Tassel_{side}_{i}",
                (side * (W * 0.5 + 0.026), ty, 0.005),
                (0.052, 0.010, 0.006),
                col,
                pal["rug_fabric"],
                bevel_width=0.002,
            )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Tapete_Sala")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "tapete_sala", elevation_deg=35.0)


if __name__ == "__main__":
    main()
