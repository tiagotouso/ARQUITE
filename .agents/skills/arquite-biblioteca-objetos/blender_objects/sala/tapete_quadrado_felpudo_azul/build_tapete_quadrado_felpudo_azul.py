"""
Tapete 04 — Tapete Quadrado Felpudo Azul-Petróleo com Borda Dupla (2.20m x 2.20m x 0.024m)
Tapete quadrado alto/macio (shaggy) em azul-petróleo elegante com moldura interna
em azul-acinzentado claro e acabamento de costura dupla.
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
    S = 2.20
    H = 0.022
    mat_teal = sr.make_fabric("Rug_Shaggy_Teal", color=(0.14, 0.28, 0.36, 1.0), roughness=0.95)
    mat_light = sr.make_fabric("Rug_Shaggy_Light", color=(0.68, 0.75, 0.79, 1.0), roughness=0.93)
    mat_trim = sr.make_fabric("Rug_Shaggy_Trim", color=(0.09, 0.18, 0.24, 1.0), roughness=0.92)

    sc.add_box("Rug_Base", (0.0, 0.0, H * 0.5), (S, S, H), col, mat_teal, bevel_width=0.009, bevel_segments=4)
    # Filete de moldura interna em relevo claro
    for off in (-0.82, 0.82):
        sc.add_box(f"Frame_H_{off:+.2f}", (0.0, off, H + 0.0015), (1.70, 0.06, 0.004), col, mat_light, bevel_width=0.002)
        sc.add_box(f"Frame_V_{off:+.2f}", (off, 0.0, H + 0.0015), (0.06, 1.58, 0.004), col, mat_light, bevel_width=0.002)
    # Moldura externa escura fina
    for off in (-1.04, 1.04):
        sc.add_box(f"Trim_H_{off:+.2f}", (0.0, off, H + 0.001), (2.14, 0.05, 0.003), col, mat_trim, bevel_width=0.001)
        sc.add_box(f"Trim_V_{off:+.2f}", (off, 0.0, H + 0.001), (0.05, 2.04, 0.003), col, mat_trim, bevel_width=0.001)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Tapete_Quadrado_Felpudo_Azul")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "tapete_quadrado_felpudo_azul", elevation_deg=34.0)


if __name__ == "__main__":
    main()
