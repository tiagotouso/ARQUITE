"""
Tapete 03 — Tapete Quadrado Terracota Boho com Franjas (2.00m x 2.00m x 0.018m)
Tapete quadrado em tons terrosos (areia, terracota e bege claro) com blocos modernos
em relevo e franjas nas extremidades.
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
    S = 2.00
    H = 0.016
    mat_sand = sr.make_fabric("Rug_Boho_Sand", color=(0.86, 0.80, 0.72, 1.0), roughness=0.92)
    mat_terra = sr.make_fabric("Rug_Boho_Terra", color=(0.68, 0.28, 0.16, 1.0), roughness=0.90)
    mat_ochre = sr.make_fabric("Rug_Boho_Ochre", color=(0.78, 0.56, 0.26, 1.0), roughness=0.90)
    mat_fringe = sr.make_fabric("Rug_Fringe", color=(0.90, 0.87, 0.82, 1.0), roughness=0.94)

    sc.add_box("Rug_Base", (0.0, 0.0, H * 0.5), (S, S, H), col, mat_sand, bevel_width=0.006, bevel_segments=3)
    # Blocos abstratos terrosos em relevo
    sc.add_box("Block_Terra_1", (-0.38, -0.34, H + 0.0015), (0.95, 0.98, 0.004), col, mat_terra, bevel_width=0.002)
    sc.add_box("Block_Ochre_1", (0.42, 0.36, H + 0.0015), (0.86, 0.92, 0.004), col, mat_ochre, bevel_width=0.002)
    sc.add_cylinder("Disc_Center", (0.04, -0.04, H + 0.003), 0.36, 0.004, col, mat_sand, vertices=48)

    # Franjas nas duas extremidades (-X e +X)
    n_fr = 28
    for side in (-1.0, 1.0):
        fx = side * (S * 0.5 + 0.045)
        for i in range(n_fr):
            fy = -S * 0.47 + i * ((S * 0.94) / (n_fr - 1))
            sc.add_box(f"Fringe_{side:+.0f}_{i}", (fx, fy, 0.005), (0.09, 0.012, 0.006), col, mat_fringe, bevel_width=0.001)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Tapete_Quadrado_Terracota")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "tapete_quadrado_terracota", elevation_deg=34.0)


if __name__ == "__main__":
    main()
