"""
03 — Poltrona Decorativa em Madeira Freijó com Estofado Verde-Oliva (0.76m x 0.80m x 0.82m)
Estrutura aparente em madeira freijó com braços angulados, pernas inclinadas,
sapatas de borracha e almofadas macias de assento e encosto em tecido verde-oliva.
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
    W, D = 0.74, 0.78
    hw, hd = W * 0.5, D * 0.5
    arm_z = 0.58
    seat_z = 0.34

    # 1. Estrutura lateral em madeira freijó (2 quadros laterais com braços)
    for s_idx, side in enumerate((-1.0, 1.0)):
        sx = side * (hw - 0.028)
        # Perna frontal
        sc.add_box(f"Front_Leg_{s_idx}", (sx, -hd + 0.08, arm_z * 0.5), (0.044, 0.048, arm_z), col, pal["wood"], bevel_width=0.006, rotation=(math.radians(-4), 0.0, 0.0))
        # Perna traseira
        sc.add_box(f"Back_Leg_{s_idx}", (sx, hd - 0.08, arm_z * 0.48), (0.044, 0.048, arm_z * 0.96), col, pal["wood"], bevel_width=0.006, rotation=(math.radians(6), 0.0, 0.0))
        # Apoio de braço superior
        sc.add_box(f"Armrest_{s_idx}", (sx, 0.0, arm_z), (0.056, D - 0.10, 0.036), col, pal["wood"], bevel_width=0.008)
        # Travessa lateral sob o assento
        sc.add_box(f"Side_Rail_{s_idx}", (sx, 0.0, seat_z), (0.036, D - 0.16, 0.052), col, pal["wood"], bevel_width=0.004, rotation=(math.radians(6), 0.0, 0.0))
        # Sapatas
        sc.add_cylinder(f"Pad_F_{s_idx}", (sx, -hd + 0.06, 0.005), 0.018, 0.010, col, pal["rubber"])
        sc.add_cylinder(f"Pad_B_{s_idx}", (sx, hd - 0.05, 0.005), 0.018, 0.010, col, pal["rubber"])

    # 2. Travessas transversais (frente, trás e encosto em madeira)
    inner_w = W - 0.095
    sc.add_box("Cross_Rail_F", (0.0, -hd + 0.12, seat_z + 0.02), (inner_w, 0.040, 0.046), col, pal["wood"])
    sc.add_box("Cross_Rail_B", (0.0, hd - 0.14, seat_z - 0.03), (inner_w, 0.040, 0.046), col, pal["wood"])
    # Suporte traseiro do encosto em madeira
    sc.add_box("Back_Wood_Bar", (0.0, hd - 0.11, 0.64), (inner_w, 0.030, 0.065), col, pal["wood"], bevel_width=0.005, rotation=(math.radians(-16), 0.0, 0.0))

    # 3. Almofada de assento e almofada de encosto em verde-oliva
    sc.add_box(
        "Seat_Cushion",
        (0.0, -0.02, seat_z + 0.085),
        (inner_w - 0.01, D - 0.18, 0.145),
        col,
        pal["accent_olive"],
        bevel_width=0.040,
        bevel_segments=5,
        rotation=(math.radians(6), 0.0, 0.0),
    )
    sc.add_box(
        "Back_Cushion",
        (0.0, hd - 0.21, 0.60),
        (inner_w - 0.01, 0.16, 0.44),
        col,
        pal["accent_olive"],
        bevel_width=0.048,
        bevel_segments=5,
        rotation=(math.radians(-16), 0.0, 0.0),
    )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Poltrona_Decorativa")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "poltrona_decorativa", elevation_deg=18.0)


if __name__ == "__main__":
    main()
