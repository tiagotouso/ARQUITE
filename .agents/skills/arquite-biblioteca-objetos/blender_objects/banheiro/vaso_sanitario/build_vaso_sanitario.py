"""
Banheiro 01 — Vaso Sanitário com Caixa Acoplada (0.39m x 0.66m x 0.78m)
Porcelana branca brilhante, bacia ergonômica com pedestal, assento e tampa
arredondados com fechamento suave, caixa acoplada traseira e botão duplo cromado.
Frente em -Y.
"""

from __future__ import annotations

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    porc = pal["porcelain"]

    # 1. Base/pedestal + corpo bojudo da bacia (lathe esticado em Y)
    bowl_profile = [
        (0.0, 0.0),
        (0.135, 0.0),
        (0.132, 0.06),
        (0.120, 0.16),
        (0.165, 0.28),
        (0.185, 0.36),
        (0.188, 0.40),
        (0.165, 0.40),
        (0.145, 0.34),
        (0.095, 0.24),
        (0.0, 0.22),
    ]
    bowl = hc.create_lathe_mesh("Toilet_Bowl", bowl_profile, 56, col, porc, location=(0.0, -0.08, 0.0), subsurf=True)
    bowl.scale = (0.98, 1.28, 1.0)

    # Corpo traseiro de ligação até a parede (+Y)
    hc.add_box("Bowl_Rear_Neck", (0.0, 0.16, 0.20), (0.28, 0.26, 0.40), col, porc, bevel_width=0.035, bevel_segments=4)

    # 2. Assento + Tampa arredondada sobre a bacia
    seat = hc.add_cylinder("Toilet_Seat", (0.0, -0.08, 0.415), 0.184, 0.022, col, porc, vertices=48, bevel_width=0.008)
    seat.scale = (0.98, 1.26, 1.0)
    lid = hc.add_cylinder("Toilet_Lid", (0.0, -0.07, 0.436), 0.182, 0.020, col, porc, vertices=48, bevel_width=0.009)
    lid.scale = (0.98, 1.24, 1.0)

    # 3. Caixa acoplada traseira (+Y) + tampa + botão duplo cromado de descarga
    hc.add_box("Tank_Body", (0.0, 0.22, 0.57), (0.37, 0.175, 0.36), col, porc, bevel_width=0.028, bevel_segments=4)
    hc.add_box("Tank_Lid", (0.0, 0.22, 0.76), (0.388, 0.192, 0.030), col, porc, bevel_width=0.010, bevel_segments=4)
    # Botão duplo cromado no topo da caixa
    hc.add_cylinder("Flush_Rim", (0.0, 0.22, 0.778), 0.024, 0.010, col, pal["chrome"], vertices=32, bevel_width=0.002)
    hc.add_box("Flush_Split", (0.0, 0.22, 0.784), (0.003, 0.038, 0.004), col, pal["black_metal"], bevel_width=0.0)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Vaso_Sanitario")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "vaso_sanitario", elevation_deg=20.0)


if __name__ == "__main__":
    main()
