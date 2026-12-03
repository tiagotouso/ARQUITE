"""
Área Externa 05 — Banco de Jardim em Madeira e Ferro Fundido (1.55m x 0.60m x 0.84m)
Ripas de madeira tratada no assento e no encosto inclinado com laterais/braços
estruturais em ferro fundido preto fosco. Frente em -Y.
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
    W = 1.55
    seat_z = 0.44
    hw = W * 0.5

    # 1. Laterais estruturais em ferro fundido preto fosco (pernas + braço + suporte do encosto)
    for side in (-1.0, 1.0):
        sx = side * (hw - 0.08)
        # Perna frontal e traseira
        hc.add_box(f"Leg_F_{side}", (sx, -0.22, seat_z * 0.5 + 0.08), (0.036, 0.042, seat_z + 0.16), col, pal["cast_iron"], bevel_width=0.006)
        hc.add_box(f"Leg_B_{side}", (sx, 0.22, seat_z * 0.5), (0.036, 0.042, seat_z), col, pal["cast_iron"], bevel_width=0.006)
        # Suporte do assento e travessa inferior
        hc.add_box(f"Seat_Bar_{side}", (sx, 0.0, seat_z), (0.034, 0.48, 0.034), col, pal["cast_iron"], bevel_width=0.005)
        hc.add_box(f"Low_Bar_{side}", (sx, 0.0, 0.16), (0.026, 0.44, 0.026), col, pal["cast_iron"], bevel_width=0.004)
        # Apoio de braço superior
        hc.add_box(f"Arm_{side}", (sx, 0.01, seat_z + 0.18), (0.042, 0.48, 0.030), col, pal["cast_iron"], bevel_width=0.006)
        # Coluna inclinada do encosto
        hc.add_box(f"Back_Post_{side}", (sx, 0.26, seat_z + 0.21), (0.034, 0.038, 0.44), col, pal["cast_iron"], bevel_width=0.005, rotation=(math.radians(-14), 0.0, 0.0))

    # 2. 5 Ripas de madeira no assento
    for i in range(5):
        sy = -0.20 + i * 0.095
        hc.add_box(f"Seat_Slat_{i}", (0.0, sy, seat_z + 0.022), (W, 0.072, 0.024), col, pal["wood"], bevel_width=0.004)

    # 3. 4 Ripas de madeira no encosto inclinado
    for i in range(4):
        sz = seat_z + 0.12 + i * 0.095
        sy = 0.23 + math.sin(math.radians(14)) * (sz - seat_z)
        hc.add_box(f"Back_Slat_{i}", (0.0, sy, sz), (W, 0.024, 0.072), col, pal["wood"], bevel_width=0.004, rotation=(math.radians(-14), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Banco_Jardim")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "banco_jardim", elevation_deg=18.0)


if __name__ == "__main__":
    main()
