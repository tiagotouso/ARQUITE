"""
Área Externa 02 — Mesa de Jardim Ripada em Madeira e Metal (1.80m x 0.95m x 0.76m)
Tampo externo em 7 ripas largas de madeira tratada com folga para drenagem de chuva
e pés em U robustos em metal preto fosco.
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
    W, D, H = 1.80, 0.94, 0.76
    top_t = 0.032
    tube = 0.052

    # 1. Tampo ripado (7 tábuas de madeira com fresta de 1 cm entre elas)
    num_slats = 7
    gap = 0.012
    slat_d = (D - (num_slats - 1) * gap) / num_slats
    for i in range(num_slats):
        sy = -D * 0.5 + slat_d * 0.5 + i * (slat_d + gap)
        hc.add_box(f"Top_Slat_{i}", (0.0, sy, H - top_t * 0.5), (W, slat_d, top_t), col, pal["wood"], bevel_width=0.004)

    # 2. 2 Pés industriais em U (metal preto fosco) + travessas longitudinais conectadas
    leg_h = H - top_t
    beam_len = W - 0.32
    for side in (-1.0, 1.0):
        lx = side * (W * 0.5 - 0.16)
        hc.add_box(f"U_Top_{side}", (lx, 0.0, H - top_t - tube * 0.5), (tube, D - 0.08, tube), col, pal["black_metal"])
        hc.add_box(f"U_Bot_{side}", (lx, 0.0, tube * 0.5 + 0.008), (tube, D - 0.08, tube), col, pal["black_metal"])
        for sy in (-(D - 0.08) * 0.5 + tube * 0.5, (D - 0.08) * 0.5 - tube * 0.5):
            hc.add_box(f"U_Post_{side}_{sy:.2f}", (lx, sy, leg_h * 0.5 + 0.004), (tube, tube, leg_h), col, pal["black_metal"])
            hc.add_cylinder(f"Pad_{side}_{sy:.2f}", (lx, sy, 0.004), 0.022, 0.008, col, pal["rubber"])

    # Duas longarinas superiores sob o tampo ligando diretamente os dois U_Top
    for by in (-0.24, 0.24):
        hc.add_box(f"Top_Beam_{by:+.2f}", (0.0, by, H - top_t - tube * 0.5), (beam_len, 0.042, tube - 0.004), col, pal["black_metal"])
    # Travessa inferior central conectada diretamente nas barras inferiores U_Bot (sem flutuar)
    hc.add_box("Bottom_Beam", (0.0, 0.0, tube * 0.5 + 0.008), (beam_len, 0.044, tube - 0.004), col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Mesa_Jardim_Externa")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "mesa_jardim_externa", elevation_deg=20.0)


if __name__ == "__main__":
    main()
