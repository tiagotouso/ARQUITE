"""
20 — Mesa Lateral Redonda em Vidro Fumê (Ø 0.48m x 0.56m)
Tampo redondo em vidro fumê temperado (12mm), estrutura cilíndrica vazada em
metal preto fosco com 3 hastes verticais, aro inferior e ponteiras em latão.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
RED_DIR = os.path.join(SALA_DIR, "mesa_centro_vidro_redonda")
for p in (SALA_DIR, RED_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402
from build_mesa_centro_vidro_redonda import add_torus_ring, make_smoked_glass  # noqa: E402


def build(col, pal) -> None:
    R = 0.24
    H = 0.56
    glass_t = 0.012
    smoked = make_smoked_glass()

    # 1. Tampo redondo em vidro fumê temperado
    sc.add_cylinder("Glass_Top", (0.0, 0.0, H - glass_t * 0.5), R, glass_t, col, smoked, vertices=64, bevel_width=0.0025)

    # 2. Estrutura fina em metal preto fosco (aro superior + aro inferior + 3 hastes)
    r_frame = R - 0.025
    add_torus_ring("Top_Ring", r_frame, 0.008, H - glass_t - 0.010, col, pal["black_metal"])
    add_torus_ring("Bot_Ring", r_frame, 0.008, 0.085, col, pal["black_metal"])

    for i in range(3):
        rad = math.radians(90 + i * 120)
        lx, ly = math.cos(rad) * r_frame, math.sin(rad) * r_frame
        sc.add_cylinder(f"Leg_{i}", (lx, ly, (H - glass_t - 0.010) * 0.5 + 0.006), 0.008, H - glass_t - 0.016, col, pal["black_metal"], vertices=24)
        sc.add_cylinder(f"Brass_Tip_{i}", (lx, ly, 0.042), 0.009, 0.055, col, pal["brass"], vertices=24)
        sc.add_cylinder(f"Pad_{i}", (lx, ly, 0.004), 0.011, 0.008, col, pal["rubber"])
        sc.add_cylinder(f"Spacer_{i}", (lx, ly, H - glass_t - 0.002), 0.013, 0.004, col, pal["chrome"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Mesa_Lateral_Vidro_Redonda")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "mesa_lateral_vidro_redonda", elevation_deg=22.0)


if __name__ == "__main__":
    main()
