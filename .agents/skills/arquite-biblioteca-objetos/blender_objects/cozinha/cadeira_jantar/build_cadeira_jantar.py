"""
10 — Cadeira de Jantar em Madeira com Assento Estofado (0.46m x 0.50m x 0.86m)
Estrutura em madeira freijó, assento estofado em linho bege com bordas macias,
encosto anatômico levemente inclinado com travessas horizontais e sapatas de borracha.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COZINHA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if COZINHA_DIR not in sys.path:
    sys.path.insert(0, COZINHA_DIR)

import kitchen_common as kc  # noqa: E402
from kitchen_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, D, H = 0.45, 0.48, 0.86
    seat_z = 0.45
    hw, hd = W * 0.5, D * 0.5

    # 1. Pernas frontais verticais (em -Y)
    for sx_i, sx in enumerate((-1.0, 1.0)):
        kc.add_box(
            f"Front_Leg_{sx_i}",
            (sx * (hw - 0.032), -hd + 0.04, seat_z * 0.5),
            (0.036, 0.036, seat_z),
            col,
            pal["wood"],
            bevel_width=0.004,
            rotation=(math.radians(3), -sx * math.radians(2), 0.0),
        )
        kc.add_cylinder(
            f"Front_Pad_{sx_i}",
            (sx * (hw - 0.025), -hd + 0.030, 0.004),
            0.015, 0.008, col, pal["rubber"],
        )

    # 2. Montantes traseiros contínuos (perna traseira + coluna do encosto em +Y)
    back_tilt = math.radians(-8.0)
    for sx_i, sx in enumerate((-1.0, 1.0)):
        # Parte inferior (chão até assento)
        kc.add_box(
            f"Back_Leg_Low_{sx_i}",
            (sx * (hw - 0.036), hd - 0.05, seat_z * 0.5),
            (0.036, 0.038, seat_z + 0.01),
            col,
            pal["wood"],
            bevel_width=0.004,
            rotation=(math.radians(-4), 0.0, 0.0),
        )
        # Parte superior (assento até topo do encosto)
        up_h = H - seat_z
        kc.add_box(
            f"Back_Post_{sx_i}",
            (sx * (hw - 0.036), hd - 0.025 + math.sin(-back_tilt) * up_h * 0.5, seat_z + up_h * 0.5),
            (0.034, 0.034, up_h),
            col,
            pal["wood"],
            bevel_width=0.004,
            rotation=(back_tilt, 0.0, 0.0),
        )
        kc.add_cylinder(
            f"Back_Pad_{sx_i}",
            (sx * (hw - 0.036), hd - 0.035, 0.004),
            0.015, 0.008, col, pal["rubber"],
        )

    # 3. Quadro sob o assento + travessas laterais de reforço
    frame_z = seat_z - 0.032
    kc.add_box("Seat_Rail_F", (0.0, -hd + 0.045, frame_z), (W - 0.07, 0.024, 0.048), col, pal["wood"])
    kc.add_box("Seat_Rail_B", (0.0, hd - 0.055, frame_z), (W - 0.08, 0.024, 0.048), col, pal["wood"])
    for sx_i, sx in enumerate((-1.0, 1.0)):
        kc.add_box(f"Seat_Rail_S_{sx_i}", (sx * (hw - 0.034), 0.0, frame_z), (0.024, D - 0.10, 0.048), col, pal["wood"])
        kc.add_box(f"Stretcher_S_{sx_i}", (sx * (hw - 0.034), 0.0, 0.17), (0.020, D - 0.09, 0.026), col, pal["wood"])

    # 4. Assento estofado em linho bege com bordas arredondadas
    kc.add_box(
        "Seat_Cushion",
        (0.0, -0.008, seat_z + 0.022),
        (W - 0.01, D - 0.04, 0.052),
        col,
        pal["fabric"],
        bevel_width=0.016,
        bevel_segments=5,
    )

    # 5. Encosto anatômico (3 travessas horizontais largas em madeira)
    slat_zs = (seat_z + 0.14, seat_z + 0.25, H - 0.055)
    slat_hs = (0.060, 0.065, 0.095)
    for idx, (sz, sh) in enumerate(zip(slat_zs, slat_hs)):
        sy = hd - 0.028 + math.sin(-back_tilt) * (sz - seat_z)
        kc.add_box(
            f"Back_Slat_{idx}",
            (0.0, sy, sz),
            (W - 0.072, 0.022, sh),
            col,
            pal["wood"],
            bevel_width=0.004,
            rotation=(back_tilt, 0.0, 0.0),
        )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Cadeira_Jantar")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "cadeira_jantar", elevation_deg=18.0)


if __name__ == "__main__":
    main()
