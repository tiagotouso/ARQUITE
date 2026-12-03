"""
Banheiro 05 — Banheira Freestanding de Imersão com Torneira de Piso (1.65m x 0.78m x 0.62m)
Corpo oval escultórico em porcelana/acrílico branco brilhante com bordas suaves,
ralo central cromado, ladrão lateral e misturador de piso alto cromado.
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
    # 1. Corpo oval da banheira (lathe escalado em X para ficar 1.65m x 0.78m)
    tub_profile = [
        (0.0, 0.02),
        (0.29, 0.02),
        (0.32, 0.00),
        (0.35, 0.14),
        (0.38, 0.42),
        (0.39, 0.58),
        (0.375, 0.595),
        (0.355, 0.58),
        (0.335, 0.40),
        (0.285, 0.10),
        (0.24, 0.075),
        (0.0, 0.075),
    ]
    tub = hc.create_lathe_mesh("Freestanding_Tub", tub_profile, 64, col, pal["porcelain"], subsurf=True)
    tub.scale = (2.10, 1.0, 1.0)

    # Ralo central cromado no fundo da banheira
    hc.add_cylinder("Tub_Drain", (0.0, 0.0, 0.078), 0.036, 0.006, col, pal["chrome"])

    # 2. Misturador de piso alto cromado posicionado atrás (+Y) da banheira
    fx, fy = 0.0, 0.47
    hc.add_cylinder("Faucet_Base", (fx, fy, 0.012), 0.068, 0.024, col, pal["chrome"], bevel_width=0.004)
    hc.add_cylinder("Faucet_Column", (fx, fy, 0.44), 0.022, 0.85, col, pal["chrome"])
    hc.add_box("Faucet_Spout", (fx, fy - 0.12, 0.84), (0.026, 0.24, 0.020), col, pal["chrome"], bevel_width=0.005)
    hc.add_cylinder("Faucet_Lever", (fx + 0.055, fy, 0.85), 0.008, 0.09, col, pal["chrome"], rotation=(0.0, math.radians(78), 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Banheira_Imersao")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "banheira_imersao", elevation_deg=24.0)


if __name__ == "__main__":
    main()
