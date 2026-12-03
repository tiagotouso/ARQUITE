"""
Lavanderia 03 — Armário Multiuso / Vassoureiro de Lavanderia (0.76m x 0.42m x 1.86m)
Armário alto em MDF branco fosco com tampo em madeira freijó, 2 portas com puxadores
metálicos cromados, pés elevados em aço (permite lavar o piso sem danificar o móvel)
e divisória interna estrutural.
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
    W, D, H = 0.76, 0.42, 1.86
    leg_h = 0.12
    body_h = H - leg_h
    mat_white = sr.make_ceramic("Laundry_MDF_White", color=(0.93, 0.93, 0.92, 1.0), roughness=0.35, coat_weight=0.12)
    mat_wood = pal["wood"]
    mat_metal = pal["chrome"]
    mat_dark = pal["black_metal"]

    # 1. 4 Pés elevados em metal preto com sapatas de borracha
    for sx in (-W * 0.5 + 0.055, W * 0.5 - 0.055):
        for sy in (-D * 0.5 + 0.055, D * 0.5 - 0.055):
            hc.add_cylinder(f"Leg_{sx:+.2f}_{sy:+.2f}", (sx, sy, leg_h * 0.5 + 0.004), 0.016, leg_h - 0.008, col, mat_dark, vertices=20)
            hc.add_cylinder(f"LegPad_{sx:+.2f}_{sy:+.2f}", (sx, sy, 0.004), 0.018, 0.008, col, pal["rubber"], vertices=16)

    # 2. Caixa principal do armário + tampo superior em madeira freijó
    hc.add_box("Cabinet_Box", (0.0, 0.01, leg_h + body_h * 0.5 - 0.014), (W, D - 0.02, body_h - 0.028), col, mat_white, bevel_width=0.004)
    hc.add_box("Top_Cap", (0.0, 0.0, H - 0.014), (W + 0.012, D + 0.012, 0.028), col, mat_wood, bevel_width=0.004)

    # 3. 2 Portas altas frontais (-Y) com folga central + puxadores barra verticais
    door_w = (W - 0.012) * 0.5
    door_h = body_h - 0.036
    door_z = leg_h + door_h * 0.5 + 0.004
    door_y = -D * 0.5 + 0.010

    for side in (-1.0, 1.0):
        dx = side * (door_w * 0.5 + 0.003)
        hc.add_box(f"Door_{side:+.0f}", (dx, door_y, door_z), (door_w, 0.020, door_h), col, mat_white, bevel_width=0.003)
        # Puxador vertical cromado próximo ao centro
        hx = side * 0.042
        hc.add_box(f"Handle_Bar_{side:+.0f}", (hx, door_y - 0.032, 1.06), (0.012, 0.010, 0.22), col, mat_metal, bevel_width=0.002)
        for pz in (1.06 - 0.085, 1.06 + 0.085):
            hc.add_box(f"Handle_Pin_{side:+.0f}_{pz:.2f}", (hx, door_y - 0.018, pz), (0.010, 0.022, 0.010), col, mat_metal, bevel_width=0.001)

    # 4. Fechadura/respiro discreto superior nas portas (detalhe funcional de armário de lavanderia)
    for side in (-1.0, 1.0):
        for v_i in range(3):
            hc.add_box(
                f"Vent_{side:+.0f}_{v_i}",
                (side * (door_w * 0.5 + 0.003), door_y - 0.0105, H - 0.14 - v_i * 0.018),
                (0.14, 0.003, 0.006),
                col,
                pal["gray_plastic"],
                bevel_width=0.0,
            )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Armario_Lavanderia")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "armario_lavanderia", elevation_deg=14.0)


if __name__ == "__main__":
    main()
