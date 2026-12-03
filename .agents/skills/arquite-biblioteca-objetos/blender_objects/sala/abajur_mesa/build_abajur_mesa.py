"""
14 — Abajur de Mesa em Cerâmica e Madeira (Ø 0.26m x 0.44m)
Base orgânica em cerâmica clara com anel de madeira freijó, pescoço em latão,
lâmpada LED quente interna e cúpula cônica suave em tecido claro.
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
    # 1. Base de apoio em madeira freijó + corpo orgânico em cerâmica (lathe)
    sc.add_cylinder("Base_Wood_Foot", (0.0, 0.0, 0.012), 0.068, 0.024, col, pal["wood"], vertices=48, bevel_width=0.004)
    body_profile = [
        (0.0, 0.024),
        (0.062, 0.024),
        (0.088, 0.075),
        (0.094, 0.135),
        (0.078, 0.195),
        (0.042, 0.235),
        (0.026, 0.250),
        (0.0, 0.250),
    ]
    sc.create_lathe_mesh("Ceramic_Body", body_profile, 56, col, pal["ceramic_pot"], subsurf=True)

    # 2. Pescoço/soquete em latão + lâmpada LED quente
    sc.add_cylinder("Brass_Neck", (0.0, 0.0, 0.275), 0.016, 0.055, col, pal["brass"], vertices=32)
    sc.add_cylinder("Bulb_Glow", (0.0, 0.0, 0.325), 0.026, 0.055, col, pal["led_warm"], vertices=24, bevel_width=0.020)

    # 3. Cúpula cônica em tecido claro com espessura real
    r_bot, r_top = 0.135, 0.095
    z_bot, z_top = 0.255, 0.440
    t = 0.0035
    shade_profile = [
        (r_bot, z_bot),
        (r_top, z_top),
        (r_top - t, z_top),
        (r_bot - t, z_bot),
        (r_bot, z_bot),
    ]
    sc.create_lathe_mesh("Lamp_Shade", shade_profile, 64, col, pal["lampshade"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Abajur_Mesa")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "abajur_mesa", elevation_deg=18.0)


if __name__ == "__main__":
    main()
