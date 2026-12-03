"""
15 — Escorredor de Louças em Aço Inox (0.44m x 0.32m x 0.17m)
Bandeja coletora preta com bico de drenagem, estrutura aramada em aço inox com
arcos divisores para pratos, alças laterais com revestimento em madeira e
porta-talheres lateral removível.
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
    W, D, H = 0.44, 0.32, 0.16
    hw, hd = W * 0.5, D * 0.5

    # 1. Bandeja coletora inferior preta com borda elevada e bico de drenagem
    kc.add_box("Drain_Tray_Base", (0.0, 0.0, 0.008), (W + 0.02, D + 0.02, 0.010), col, pal["black_plastic"], bevel_width=0.003)
    kc.add_box("Drain_Tray_Rim_F", (0.0, -hd - 0.008, 0.016), (W + 0.02, 0.012, 0.018), col, pal["black_plastic"], bevel_width=0.002)
    kc.add_box("Drain_Tray_Rim_B", (0.0, hd + 0.008, 0.016), (W + 0.02, 0.012, 0.018), col, pal["black_plastic"], bevel_width=0.002)
    kc.add_box("Drain_Tray_Rim_R", (hw + 0.008, 0.0, 0.016), (0.012, D + 0.02, 0.018), col, pal["black_plastic"], bevel_width=0.002)
    # Bico de drenagem em -X
    kc.add_box("Drain_Spout", (-hw - 0.032, 0.0, 0.010), (0.055, 0.065, 0.010), col, pal["black_plastic"], bevel_width=0.002)

    # 2. Estrutura aramada superior e inferior em aço inox
    wire_r = 0.0038
    z_bot = 0.032
    z_top = H - 0.015

    # 4 postes verticais nos cantos
    for ix, sx in enumerate((-1.0, 1.0)):
        for iy, sy in enumerate((-1.0, 1.0)):
            kc.add_cylinder(
                f"Corner_Post_{ix}_{iy}",
                (sx * (hw - 0.012), sy * (hd - 0.012), (z_bot + z_top) * 0.5),
                wire_r * 1.2,
                z_top - z_bot,
                col,
                pal["chrome"],
            )

    # Molduras horizontais (base e topo)
    for z_idx, zw in enumerate((z_bot, z_top)):
        for sy_i, sy in enumerate((-1.0, 1.0)):
            kc.add_cylinder(f"Rail_X_{z_idx}_{sy_i}", (0.0, sy * (hd - 0.012), zw), wire_r, W - 0.024, col, pal["chrome"], rotation=(0.0, math.radians(90), 0.0))
        for sx_i, sx in enumerate((-1.0, 1.0)):
            kc.add_cylinder(f"Rail_Y_{z_idx}_{sx_i}", (sx * (hw - 0.012), 0.0, zw), wire_r, D - 0.024, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))

    # Grelha do fundo (barras paralelas)
    for i in range(11):
        gx = -hw + 0.035 + i * ((W - 0.07) / 10.0)
        kc.add_cylinder(f"Floor_Wire_{i}", (gx, 0.0, z_bot), 0.0024, D - 0.024, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))

    # Divisórias verticais para pratos (metade esquerda)
    for p_idx in range(8):
        px = -hw + 0.045 + p_idx * 0.030
        kc.add_cylinder(f"Plate_Slot_{p_idx}", (px, 0.0, z_bot + 0.048), 0.0024, D - 0.06, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))
        for sy in (-hd + 0.045, hd - 0.045):
            kc.add_cylinder(f"Plate_Peg_{p_idx}_{sy:.2f}", (px, sy, z_bot + 0.025), 0.0024, 0.052, col, pal["chrome"])

    # Alças laterais em madeira freijó (combinando com a cozinha!)
    for sx_i, sx in enumerate((-1.0, 1.0)):
        kc.add_cylinder(
            f"Wood_Handle_{sx_i}",
            (sx * (hw + 0.010), 0.0, z_top + 0.012),
            0.0085,
            0.13,
            col,
            pal["wood"],
            rotation=(math.radians(90), 0.0, 0.0),
            bevel_width=0.002,
        )

    # 3. Porta-talheres lateral removível em +X (copo duplo com base furada)
    kc.add_box("Cutlery_Cup", (hw + 0.045, -0.02, 0.088), (0.068, 0.145, 0.118), col, pal["black_plastic"], bevel_width=0.008)
    kc.add_box("Cutlery_Divider", (hw + 0.045, -0.02, 0.115), (0.062, 0.006, 0.08), col, pal["gray_plastic"], bevel_width=0.001)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Escorredor_Loucas")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "escorredor_loucas", elevation_deg=24.0)


if __name__ == "__main__":
    main()
