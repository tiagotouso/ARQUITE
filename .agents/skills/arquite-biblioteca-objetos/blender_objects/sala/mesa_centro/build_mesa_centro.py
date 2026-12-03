"""
07 — Mesa de Centro Industrial/Madeira (1.10m x 0.60m x 0.38m)
Tampo superior em madeira freijó chanfrada, prateleira inferior vazada em ripas
de madeira para livros/revistas e estrutura tubular minimalista em metal preto fosco.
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
    W, D, H = 1.10, 0.60, 0.38
    top_t = 0.030
    hw, hd = W * 0.5, D * 0.5
    tube = 0.022

    # 1. Tampo superior em madeira freijó
    sc.add_box("Top_Wood", (0.0, 0.0, H - top_t * 0.5), (W, D, top_t), col, pal["wood"], bevel_width=0.005, bevel_segments=4)

    # 2. Estrutura metálica tubular em preto fosco (4 pernas + quadros superior e inferior)
    frame_w = W - 0.04
    frame_d = D - 0.04
    fw, fd = frame_w * 0.5, frame_d * 0.5
    leg_h = H - top_t
    for ix, sx in enumerate((-1.0, 1.0)):
        for iy, sy in enumerate((-1.0, 1.0)):
            sc.add_box(f"Leg_{ix}_{iy}", (sx * (fw - tube * 0.5), sy * (fd - tube * 0.5), leg_h * 0.5 + 0.006), (tube, tube, leg_h), col, pal["black_metal"], bevel_width=0.002)
            sc.add_cylinder(f"Pad_{ix}_{iy}", (sx * (fw - tube * 0.5), sy * (fd - tube * 0.5), 0.004), 0.012, 0.008, col, pal["rubber"])

    for z_idx, rz in enumerate((0.12, H - top_t - tube * 0.5)):
        sc.add_box(f"Rail_F_{z_idx}", (0.0, -fd + tube * 0.5, rz), (frame_w, tube, tube), col, pal["black_metal"])
        sc.add_box(f"Rail_B_{z_idx}", (0.0, fd - tube * 0.5, rz), (frame_w, tube, tube), col, pal["black_metal"])
        sc.add_box(f"Rail_L_{z_idx}", (-fw + tube * 0.5, 0.0, rz), (tube, frame_d, tube), col, pal["black_metal"])
        sc.add_box(f"Rail_R_{z_idx}", (fw - tube * 0.5, 0.0, rz), (tube, frame_d, tube), col, pal["black_metal"])

    # 3. Prateleira inferior ripada em madeira freijó (em z = 0.138)
    for i in range(6):
        sy = -fd + 0.065 + i * ((frame_d - 0.13) / 5.0)
        sc.add_box(f"Lower_Slat_{i}", (0.0, sy, 0.138), (frame_w - 0.04, 0.065, 0.016), col, pal["wood"], bevel_width=0.002)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Mesa_Centro")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "mesa_centro", elevation_deg=22.0)


if __name__ == "__main__":
    main()
