"""
19 — Mesa de Centro Quadrada em Vidro Fumê (0.90m x 0.90m x 0.36m)
Tampo quadrado e prateleira inferior em vidro fumê temperado (12mm), estrutura
minimalista em metal preto fosco com detalhes em latão nos pés e calços cromados.
"""

from __future__ import annotations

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
from build_mesa_centro_vidro_redonda import make_smoked_glass  # noqa: E402


def build(col, pal) -> None:
    W, D, H = 0.90, 0.90, 0.36
    tube = 0.020
    glass_t = 0.012
    smoked = make_smoked_glass()
    hw, hd = W * 0.5, D * 0.5

    # 1. Tampo superior e prateleira inferior em vidro fumê
    sc.add_box("Glass_Top", (0.0, 0.0, H - glass_t * 0.5), (W - 0.008, D - 0.008, glass_t), col, smoked, bevel_width=0.0025)
    sc.add_box("Glass_Lower", (0.0, 0.0, 0.125), (W - 0.048, D - 0.048, glass_t * 0.85), col, smoked, bevel_width=0.002)

    # 2. Estrutura quadrada em metal preto fosco (4 pernas + quadros superior e inferior)
    for ix, sx in enumerate((-1.0, 1.0)):
        for iy, sy in enumerate((-1.0, 1.0)):
            px, py = sx * (hw - tube * 0.5), sy * (hd - tube * 0.5)
            sc.add_box(f"Leg_{ix}_{iy}", (px, py, (H - glass_t) * 0.5 + 0.004), (tube, tube, H - glass_t), col, pal["black_metal"], bevel_width=0.002)
            sc.add_box(f"Brass_Tip_{ix}_{iy}", (px, py, 0.032), (tube + 0.002, tube + 0.002, 0.042), col, pal["brass"], bevel_width=0.002)
            sc.add_cylinder(f"Pad_{ix}_{iy}", (px, py, 0.004), 0.012, 0.008, col, pal["rubber"])

    for z_idx, rz in enumerate((0.112, H - glass_t - tube * 0.5)):
        sc.add_box(f"Rail_F_{z_idx}", (0.0, -hd + tube * 0.5, rz), (W, tube, tube), col, pal["black_metal"])
        sc.add_box(f"Rail_B_{z_idx}", (0.0, hd - tube * 0.5, rz), (W, tube, tube), col, pal["black_metal"])
        sc.add_box(f"Rail_L_{z_idx}", (-hw + tube * 0.5, 0.0, rz), (tube, D, tube), col, pal["black_metal"])
        sc.add_box(f"Rail_R_{z_idx}", (hw - tube * 0.5, 0.0, rz), (tube, D, tube), col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Mesa_Centro_Vidro_Quadrada")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "mesa_centro_vidro_quadrada", elevation_deg=24.0)


if __name__ == "__main__":
    main()
