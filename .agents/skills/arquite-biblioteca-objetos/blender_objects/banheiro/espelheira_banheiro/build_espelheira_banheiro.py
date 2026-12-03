"""
Banheiro 03 — Armário Espelheira de Banheiro (0.88m x 0.16m x 0.72m)
Armário suspenso em madeira freijó com 2 portas espelhadas frontais, prateleira
inferior aberta para escovas/saboneteira e fita LED superior embutida.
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
    W, D, H = 0.88, 0.16, 0.72
    t = 0.018
    shelf_z = 0.13
    hw, hd = W * 0.5, D * 0.5

    # Carcaça + prateleira inferior aberta
    hc.add_box("Bottom", (0.0, 0.0, t * 0.5), (W, D, t), col, pal["wood"])
    hc.add_box("Top", (0.0, -0.004, H - t * 0.5), (W + 0.008, D + 0.008, t), col, pal["wood"])
    hc.add_box("Mid_Shelf", (0.0, 0.0, shelf_z), (W - 2 * t, D - 0.006, t), col, pal["wood"])
    hc.add_box("Side_L", (-hw + t * 0.5, 0.0, H * 0.5), (t, D, H - 2 * t), col, pal["wood"])
    hc.add_box("Side_R", (hw - t * 0.5, 0.0, H * 0.5), (t, D, H - 2 * t), col, pal["wood"])
    hc.add_box("Back", (0.0, hd - 0.006, H * 0.5), (W - 2 * t, 0.006, H - 2 * t), col, pal["back_mdf"], bevel_width=0.001)

    # 2 Portas espelhadas frontais (acima da prateleira)
    gap = 0.004
    pw = (W - 0.008 - gap) * 0.5
    z0, z1 = shelf_z + t * 0.5 + 0.002, H - t - 0.002
    y_front = -hd - 0.016
    for i, side in enumerate((-1.0, 1.0)):
        cx = side * (pw * 0.5 + gap * 0.5)
        hc.add_box(f"Door_Wood_{i}", (cx, y_front + 0.008, (z0 + z1) * 0.5), (pw, 0.016, z1 - z0), col, pal["wood"], bevel_width=0.002)
        hc.add_box(f"Door_Mirror_{i}", (cx, y_front - 0.002, (z0 + z1) * 0.5), (pw - 0.006, 0.004, (z1 - z0) - 0.006), col, pal["mirror"], bevel_width=0.001)

    # Faixa LED quente sob a prateleira superior
    hc.add_box("LED_Bar", (0.0, -hd + 0.02, shelf_z - t * 0.5 - 0.003), (W - 0.08, 0.012, 0.004), col, pal["led_warm"], bevel_width=0.0)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Espelheira_Banheiro")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "espelheira_banheiro", elevation_deg=14.0)


if __name__ == "__main__":
    main()
