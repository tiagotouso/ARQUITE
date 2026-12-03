"""
19 — Freezer Horizontal 2 Tampas (1.35m x 0.68m x 0.92m)
Gabinete branco brilhante com 2 tampas superiores articuladas, puxadores frontais
ergonômicos, fechadura central, painel de termostato com LEDs verde/vermelho,
dreno frontal, grade de ventilação lateral do motor e 4 rodízios.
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
    W, D, H = 1.35, 0.68, 0.92
    wheel_h = 0.055
    lid_h = 0.068
    body_h = H - wheel_h - lid_h
    hw, hd = W * 0.5, D * 0.5
    y_front = -hd
    y_back = hd

    mat_white_enamel = sr.make_ceramic("Freezer_White_Enamel", color=(0.92, 0.93, 0.94, 1.0), roughness=0.18, coat_weight=0.55)
    mat_led_green = kc.make_emissive("Freezer_LED_Green", (0.15, 0.95, 0.25, 1.0), strength=3.0)

    # 1. 4 Rodízios (rodinhas pretas com garfo metálico)
    for ix, sx in enumerate((-1.0, 1.0)):
        for iy, sy in enumerate((-1.0, 1.0)):
            wx, wy = sx * (hw - 0.11), sy * (hd - 0.10)
            kc.add_cylinder(f"Wheel_{ix}_{iy}", (wx, wy, 0.022), 0.022, 0.020, col, pal["rubber"], rotation=(0.0, math.radians(90), 0.0))
            kc.add_box(f"Wheel_Fork_{ix}_{iy}", (wx, wy, 0.040), (0.032, 0.032, 0.032), col, pal["black_metal"], bevel_width=0.002)

    # 2. Gabinete principal branco esmaltado + rodapé inferior cinza
    kc.add_box("Cabinet_Base_Trim", (0.0, 0.0, wheel_h + 0.015), (W - 0.01, D - 0.01, 0.030), col, pal["gray_plastic"], bevel_width=0.003)
    kc.add_box("Cabinet_Body", (0.0, 0.0, wheel_h + body_h * 0.5), (W, D, body_h), col, mat_white_enamel, bevel_width=0.010, bevel_segments=4)

    # 3. Duas tampas superiores articuladas com borracha de vedação e puxadores
    gap = 0.012
    lid_w = (W - gap) * 0.5
    lid_z = H - lid_h * 0.5
    for idx, side in enumerate((-1.0, 1.0)):
        lcx = side * (lid_w * 0.5 + gap * 0.5)
        # Borracha cinza sob a tampa
        kc.add_box(f"Lid_Gasket_{idx}", (lcx, 0.0, H - lid_h - 0.004), (lid_w - 0.016, D - 0.016, 0.012), col, pal["gray_plastic"], bevel_width=0.002)
        # Tampa branca arredondada
        kc.add_box(f"Lid_{idx}", (lcx, 0.0, lid_z), (lid_w, D + 0.008, lid_h), col, mat_white_enamel, bevel_width=0.012, bevel_segments=4)
        # Puxador frontal ergonômico em -Y
        kc.add_bar_handle(f"Lid_Handle_{idx}", (lcx, y_front - 0.004, lid_z), 0.22, "H", col, pal["gray_plastic"], standoff=0.032)
        # 2 Dobradiças traseiras robustas por tampa (em +Y)
        for h_off in (-lid_w * 0.30, lid_w * 0.30):
            kc.add_box(f"Hinge_{idx}_{h_off:.2f}", (lcx + h_off, y_back + 0.010, H - lid_h - 0.015), (0.048, 0.024, 0.078), col, pal["gray_plastic"], bevel_width=0.004)

    # 4. Painel de controle inferior direito (termostato + LEDs) e dreno frontal esquerdo
    kc.add_box("Control_Bezel", (hw - 0.16, y_front - 0.004, wheel_h + 0.11), (0.18, 0.012, 0.085), col, pal["gray_plastic"], bevel_width=0.004)
    kc.add_cylinder("Thermostat_Dial", (hw - 0.19, y_front - 0.014, wheel_h + 0.11), 0.022, 0.016, col, pal["white_plastic"], rotation=(math.radians(90), 0.0, 0.0), bevel_width=0.002)
    kc.add_cylinder("LED_Power", (hw - 0.115, y_front - 0.011, wheel_h + 0.125), 0.007, 0.006, col, mat_led_green, rotation=(math.radians(90), 0.0, 0.0))
    kc.add_cylinder("LED_Alert", (hw - 0.115, y_front - 0.011, wheel_h + 0.095), 0.007, 0.006, col, pal["led_red"], rotation=(math.radians(90), 0.0, 0.0))
    # Tampão do dreno frontal
    kc.add_cylinder("Drain_Plug", (-hw + 0.12, y_front - 0.006, wheel_h + 0.085), 0.014, 0.012, col, pal["gray_plastic"], rotation=(math.radians(90), 0.0, 0.0))

    # 5. Grade de ventilação lateral do motor (em +X, 90°)
    kc.add_box("Motor_Vent_Frame", (hw + 0.003, 0.0, wheel_h + 0.16), (0.010, 0.34, 0.24), col, pal["gray_plastic"], bevel_width=0.003)
    for v_idx in range(7):
        kc.add_box(f"Motor_Vent_Slot_{v_idx}", (hw + 0.009, 0.0, wheel_h + 0.08 + v_idx * 0.026), (0.004, 0.28, 0.010), col, pal["black_plastic"], bevel_width=0.0)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Freezer_Horizontal")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "freezer_horizontal", elevation_deg=20.0)


if __name__ == "__main__":
    main()
