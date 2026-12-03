"""
13 — Luminária de Piso / Abajur de Chão (Ø 0.38m x 1.62m)
Base circular pesada em metal preto fosco com detalhe em latão, haste vertical
esguia, braço/soquete interno com lâmpada LED quente acesa e cúpula cilíndrica
em tecido claro com espessura real.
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
    # 1. Base circular pesada + anel de latão
    sc.add_cylinder("Base_Plate", (0.0, 0.0, 0.014), 0.155, 0.028, col, pal["black_metal"], vertices=56, bevel_width=0.006)
    sc.add_cylinder("Base_Collar", (0.0, 0.0, 0.042), 0.024, 0.036, col, pal["brass"], vertices=32, bevel_width=0.003)

    # 2. Haste vertical alta em metal preto + detalhe em madeira freijó no meio
    sc.add_cylinder("Stem_Main", (0.0, 0.0, 0.72), 0.011, 1.38, col, pal["black_metal"], vertices=28)
    sc.add_cylinder("Stem_Wood_Grip", (0.0, 0.0, 0.92), 0.016, 0.24, col, pal["wood"], vertices=32, bevel_width=0.003)
    sc.add_cylinder("Socket_Brass", (0.0, 0.0, 1.41), 0.022, 0.055, col, pal["brass"], vertices=32)

    # Lâmpada LED quente dentro da cúpula
    sc.add_cylinder("Bulb_Glow", (0.0, 0.0, 1.47), 0.032, 0.068, col, pal["led_warm"], vertices=28, bevel_width=0.026)

    # 3. Cúpula cilíndrica em tecido claro com espessura real (lathe aberto em cima e embaixo)
    r_bot, r_top = 0.19, 0.165
    z_bot, z_top = 1.34, 1.62
    t = 0.004
    shade_profile = [
        (r_bot, z_bot),
        (r_top, z_top),
        (r_top - t, z_top),
        (r_bot - t, z_bot),
        (r_bot, z_bot),
    ]
    sc.create_lathe_mesh("Fabric_Shade", shade_profile, 64, col, pal["lampshade"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Luminaria_Piso")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "luminaria_piso", elevation_deg=14.0)


if __name__ == "__main__":
    main()
