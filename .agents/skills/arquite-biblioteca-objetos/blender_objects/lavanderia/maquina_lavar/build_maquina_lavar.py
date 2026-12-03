"""
Lavanderia 01 — Máquina de Lavar / Lava e Seca Frontal (0.60m x 0.62m x 0.85m)
Gabinete branco com tampo superior chanfrado, porta circular frontal com aro cromado
e vidro fumê revelando o cesto interno em inox, gaveta de sabão à esquerda,
seletor rotativo central, painel LED digital, pés niveladores e conexões traseiras.
Frente em -Y.
"""

from __future__ import annotations

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, D, H = 0.60, 0.60, 0.85
    foot_h = 0.022
    body_h = H - foot_h

    mat_white = pal["porcelain"]
    mat_panel_dark = pal["black_plastic"]
    mat_chrome = pal["chrome"]
    mat_inox = sr.make_metal("Washer_Drum_Inox", color=(0.76, 0.78, 0.80, 1.0), roughness=0.26, brushed=True)
    mat_glass = pal["dark_glass"]
    mat_rubber = pal["rubber"]

    # 1. 4 Pés niveladores de borracha
    for sx in (-W * 0.5 + 0.06, W * 0.5 - 0.06):
        for sy in (-D * 0.5 + 0.06, D * 0.5 - 0.06):
            hc.add_cylinder(f"Foot_{sx:+.2f}_{sy:+.2f}", (sx, sy, foot_h * 0.5), 0.024, foot_h, col, mat_rubber, vertices=20)

    # 2. Gabinete principal + tampo superior levemente destacado
    hc.add_box("Cabinet_Body", (0.0, 0.0, foot_h + body_h * 0.5 - 0.012), (W, D, body_h - 0.024), col, mat_white, bevel_width=0.008)
    hc.add_box("Top_Lid", (0.0, 0.004, H - 0.014), (W + 0.004, D + 0.008, 0.028), col, mat_white, bevel_width=0.006)
    # Rodapé inferior frontal recuado
    hc.add_box("Front_Kick", (0.0, -D * 0.5 + 0.012, foot_h + 0.045), (W - 0.03, 0.012, 0.075), col, pal["gray_plastic"], bevel_width=0.002)
    # Portinhola do filtro inferior direito
    hc.add_box("Filter_Door", (0.19, -D * 0.5 - 0.001, foot_h + 0.065), (0.095, 0.006, 0.075), col, mat_white, bevel_width=0.002)

    # 3. Painel superior frontal (-Y): gaveta de sabão + seletor rotativo + display digital
    panel_z = H - 0.095
    panel_y = -D * 0.5
    hc.add_box("Control_Fascia", (0.0, panel_y - 0.004, panel_z), (W - 0.012, 0.012, 0.125), col, mat_white, bevel_width=0.004)
    # Gaveta de sabão à esquerda
    hc.add_box("Detergent_Drawer", (-0.19, panel_y - 0.009, panel_z), (0.165, 0.010, 0.095), col, mat_white, bevel_width=0.004)
    hc.add_box("Drawer_Handle", (-0.19, panel_y - 0.014, panel_z - 0.024), (0.11, 0.008, 0.016), col, mat_chrome, bevel_width=0.002)
    # Seletor rotativo central
    hc.add_cylinder("Dial_Ring", (0.0, panel_y - 0.014, panel_z), 0.036, 0.014, col, mat_chrome, rotation=(math.radians(90), 0.0, 0.0), bevel_width=0.002)
    hc.add_cylinder("Dial_Knob", (0.0, panel_y - 0.024, panel_z), 0.029, 0.018, col, mat_panel_dark, rotation=(math.radians(90), 0.0, 0.0), bevel_width=0.003)
    # Display digital LED à direita
    hc.add_box("LED_Display_Bg", (0.17, panel_y - 0.010, panel_z), (0.175, 0.006, 0.075), col, mat_panel_dark, bevel_width=0.003)
    hc.add_box("LED_Readout", (0.145, panel_y - 0.0135, panel_z + 0.008), (0.065, 0.002, 0.022), col, pal["led_warm"], bevel_width=0.0)
    for b_i in range(3):
        hc.add_cylinder(
            f"Touch_Btn_{b_i}",
            (0.115 + b_i * 0.045, panel_y - 0.0135, panel_z - 0.018),
            0.008,
            0.003,
            col,
            mat_chrome,
            rotation=(math.radians(90), 0.0, 0.0),
        )

    # 4. Porta circular frontal (-Y) + aro cromado + vidro fumê + cesto interno
    door_z = 0.44
    door_y = -D * 0.5
    # Aro externo cromado
    hc.add_cylinder("Door_Outer_Rim", (0.0, door_y - 0.016, door_z), 0.215, 0.034, col, mat_chrome, rotation=(math.radians(90), 0.0, 0.0), vertices=56, bevel_width=0.006)
    # Aro interno escuro
    hc.add_cylinder("Door_Inner_Rim", (0.0, door_y - 0.022, door_z), 0.185, 0.026, col, mat_panel_dark, rotation=(math.radians(90), 0.0, 0.0), vertices=48, bevel_width=0.004)
    # Vidro fumê frontal
    hc.add_cylinder("Door_Glass", (0.0, door_y - 0.024, door_z), 0.162, 0.020, col, mat_glass, rotation=(math.radians(90), 0.0, 0.0), vertices=48, bevel_width=0.004)
    # Borda do tambor interno visível por dentro
    hc.add_cylinder("Inner_Drum", (0.0, door_y + 0.035, door_z), 0.145, 0.08, col, mat_inox, rotation=(math.radians(90), 0.0, 0.0), vertices=36)
    # Dobradiça esquerda e puxador direito
    hc.add_box("Door_Hinge", (-0.215, door_y - 0.014, door_z), (0.024, 0.024, 0.075), col, mat_chrome, bevel_width=0.003)
    hc.add_box("Door_Latch", (0.202, door_y - 0.028, door_z), (0.026, 0.018, 0.085), col, mat_panel_dark, bevel_width=0.004)

    # 5. Traseira realista (180°): tampa metálica + entradas de água e drenagem
    hc.add_box("Back_Service_Panel", (0.0, D * 0.5 + 0.003, 0.43), (W - 0.08, 0.008, 0.58), col, pal["gray_plastic"], bevel_width=0.002)
    hc.add_cylinder("Water_Inlet", (-0.16, D * 0.5 + 0.016, 0.74), 0.016, 0.026, col, mat_chrome, rotation=(math.radians(90), 0.0, 0.0))
    hc.add_cylinder("Drain_Outlet", (0.17, D * 0.5 + 0.018, 0.16), 0.020, 0.032, col, mat_rubber, rotation=(math.radians(90), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Maquina_Lavar")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "maquina_lavar", elevation_deg=16.0)


if __name__ == "__main__":
    main()
