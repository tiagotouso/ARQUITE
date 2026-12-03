"""
18 — Fogão Industrial 6 Bocas Alta Pressão (1.12m x 0.80m x 0.84m)
Estrutura tubular robusta em aço inox e ferro fundido, prateleira gradeada inferior,
6 queimadores industriais (3x2) com grelhas pesadas 30x30cm, bandeja coletora,
tubo coletor de gás frontal com 6 registros metálicos e entrada de gás traseira.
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
    W, D, H = 1.12, 0.78, 0.84
    hw, hd = W * 0.5, D * 0.5
    deck_h = 0.14
    deck_z = H - deck_h * 0.5
    leg_h = H - deck_h

    mat_brass = sr.make_metal("Industrial_Brass_Valve", color=(0.82, 0.62, 0.18, 1.0), roughness=0.26, brushed=False)

    # 1. 4 Pernas tubulares robustas com sapatas de borracha
    for ix, sx in enumerate((-1.0, 1.0)):
        for iy, sy in enumerate((-1.0, 1.0)):
            px, py = sx * (hw - 0.045), sy * (hd - 0.045)
            kc.add_box(f"Leg_{ix}_{iy}", (px, py, leg_h * 0.5 + 0.01), (0.048, 0.048, leg_h), col, pal["inox"], bevel_width=0.004)
            kc.add_cylinder(f"Foot_{ix}_{iy}", (px, py, 0.010), 0.026, 0.020, col, pal["rubber"])

    # 2. Prateleira gradeada inferior (z = 0.22) para panelões
    shelf_z = 0.22
    kc.add_box("Shelf_Frame_F", (0.0, -hd + 0.045, shelf_z), (W - 0.09, 0.032, 0.032), col, pal["inox"])
    kc.add_box("Shelf_Frame_B", (0.0, hd - 0.045, shelf_z), (W - 0.09, 0.032, 0.032), col, pal["inox"])
    kc.add_box("Shelf_Frame_L", (-hw + 0.045, 0.0, shelf_z), (0.032, D - 0.09, 0.032), col, pal["inox"])
    kc.add_box("Shelf_Frame_R", (hw - 0.045, 0.0, shelf_z), (0.032, D - 0.09, 0.032), col, pal["inox"])
    for i in range(9):
        sx = -hw + 0.12 + i * ((W - 0.24) / 8.0)
        kc.add_box(f"Shelf_Slat_{i}", (sx, 0.0, shelf_z + 0.008), (0.028, D - 0.11, 0.012), col, pal["inox"], bevel_width=0.001)

    # 3. Mesa superior robusta (quadro em aço inox + bandeja coletora inferior)
    kc.add_box("Upper_Frame", (0.0, 0.0, deck_z), (W, D, deck_h), col, pal["inox"], bevel_width=0.004)
    kc.add_box("Drip_Pan", (0.0, 0.0, H - 0.045), (W - 0.06, D - 0.06, 0.012), col, pal["gray_plastic"], bevel_width=0.002)

    # 4. 6 Queimadores industriais (3 colunas x 2 linhas) com grelhas pesadas 30x30cm
    b_xs = (-0.34, 0.0, 0.34)
    b_ys = (-0.18, 0.18)
    gw = 0.31
    gz = H + 0.016
    for ix, bx in enumerate(b_xs):
        for iy, by in enumerate(b_ys):
            # Queimador grande de ferro fundido (duplo anel)
            kc.add_cylinder(f"Burner_Outer_{ix}_{iy}", (bx, by, H - 0.015), 0.082, 0.024, col, pal["cast_iron"], bevel_width=0.002)
            kc.add_cylinder(f"Burner_Inner_{ix}_{iy}", (bx, by, H - 0.006), 0.042, 0.018, col, pal["cast_iron"], bevel_width=0.002)
            # Grelha quadrada pesada com 8 dedos
            for sy in (-gw * 0.5, gw * 0.5):
                kc.add_box(f"Grate_{ix}_{iy}_H_{sy:.2f}", (bx, by + sy, gz), (gw, 0.016, 0.022), col, pal["cast_iron"], bevel_width=0.003)
            for sx in (-gw * 0.5, gw * 0.5):
                kc.add_box(f"Grate_{ix}_{iy}_V_{sx:.2f}", (bx + sx, by, gz), (0.016, gw, 0.022), col, pal["cast_iron"], bevel_width=0.003)
            for ang_deg in (0, 45, 90, 135, 180, 225, 270, 315):
                rad = math.radians(ang_deg)
                kc.add_box(
                    f"Grate_{ix}_{iy}_F_{ang_deg}",
                    (bx + math.cos(rad) * 0.095, by + math.sin(rad) * 0.095, gz),
                    (0.11, 0.013, 0.020),
                    col,
                    pal["cast_iron"],
                    bevel_width=0.002,
                    rotation=(0.0, 0.0, rad),
                )

    # 5. Tubo coletor de gás frontal (gambiarra em -Y) + 6 registros de latão/metal
    pipe_y = -hd - 0.048
    pipe_z = deck_z
    kc.add_cylinder("Gas_Manifold_Pipe", (0.0, pipe_y, pipe_z), 0.016, W - 0.06, col, pal["chrome"], rotation=(0.0, math.radians(90), 0.0))
    for v_idx in range(6):
        vx = -0.42 + v_idx * 0.168
        # Conector até o fogão
        kc.add_cylinder(f"Valve_Neck_{v_idx}", (vx, -hd - 0.024, pipe_z), 0.010, 0.048, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))
        # Registro borboleta frontal em latão/preto
        kc.add_cylinder(f"Valve_Body_{v_idx}", (vx, pipe_y - 0.020, pipe_z), 0.012, 0.028, col, mat_brass, rotation=(math.radians(90), 0.0, 0.0))
        kc.add_box(f"Valve_Lever_{v_idx}", (vx, pipe_y - 0.036, pipe_z), (0.046, 0.012, 0.014), col, pal["black_plastic"], bevel_width=0.003)

    # 6. Protetor traseiro baixo (frontão inox) + entrada de gás traseira (180°)
    kc.add_box("Back_Guard", (0.0, hd - 0.010, H + 0.045), (W, 0.020, 0.09), col, pal["inox"], bevel_width=0.003)
    kc.add_cylinder("Gas_Inlet_Back", (hw - 0.12, hd + 0.030, deck_z), 0.016, 0.06, col, mat_brass, rotation=(math.radians(90), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Fogao_Industrial")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "fogao_industrial", elevation_deg=20.0)


if __name__ == "__main__":
    main()
