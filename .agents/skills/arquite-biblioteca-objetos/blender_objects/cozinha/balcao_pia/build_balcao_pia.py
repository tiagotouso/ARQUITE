"""
05 — Balcão de Pia com Cuba e Torneira Gourmet (1.60m x 0.60m x 0.88m)
Gabinete em madeira freijó (3 portas shaker + 3 gavetas à direita), pés com sapatas,
tampo em granito escuro com frontão traseiro, cuba de inox rebaixada com válvula e
torneira gourmet de bica alta curva com monocomando.
"""

from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COZINHA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if COZINHA_DIR not in sys.path:
    sys.path.insert(0, COZINHA_DIR)

import kitchen_common as kc  # noqa: E402
from kitchen_common import sr  # noqa: E402


def build(col, pal) -> None:
    W, D, H = 1.60, 0.58, 0.88
    foot_h = 0.10
    top_t = 0.032
    cab_h = H - foot_h - top_t
    t = 0.022
    y_front = -D * 0.5
    y_back = D * 0.5

    # 1. 6 Pés + rodapé recuado
    for ix, fx in enumerate((-W * 0.5 + 0.08, 0.0, W * 0.5 - 0.08)):
        for iy, fy in enumerate((-D * 0.5 + 0.07, D * 0.5 - 0.07)):
            kc.add_cylinder(f"Foot_Pad_{ix}_{iy}", (fx, fy, 0.004), 0.018, 0.008, col, pal["rubber"])
            kc.add_box(f"Foot_{ix}_{iy}", (fx, fy, 0.008 + (foot_h - 0.008) * 0.5), (0.04, 0.04, foot_h - 0.008), col, pal["black_metal"], bevel_width=0.002)
    kc.add_box("Plinth_Front", (0.0, y_front + 0.055, foot_h - 0.045), (W - 0.14, 0.02, 0.09), col, pal["wood"])

    # 2. Carcaça do gabinete
    kc.add_box("Cab_Bottom", (0.0, 0.0, foot_h + t * 0.5), (W, D, t), col, pal["wood"])
    side_h = cab_h - t
    side_cz = foot_h + t + side_h * 0.5
    kc.add_box("Cab_Side_L", (-W * 0.5 + t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    kc.add_box("Cab_Side_R", (W * 0.5 - t * 0.5, 0.0, side_cz), (t, D, side_h), col, pal["wood"])
    kc.add_box("Cab_Back", (0.0, y_back - 0.008, side_cz), (W - 2 * t, 0.008, side_h), col, pal["back_mdf"], bevel_width=0.001)
    kc.add_box("Cab_Back_Brace", (0.0, y_back - 0.003, foot_h + cab_h - 0.04), (W - 2 * t, 0.010, 0.06), col, pal["wood"])

    # 3. Portas (3 módulos à esquerda) + 3 Gavetas (módulo direito)
    door_t = 0.020
    gap = 0.004
    y_door_front = y_front - door_t
    z0 = foot_h + 0.004
    z1 = foot_h + cab_h - 0.004

    x_l, x_r = -W * 0.5 + 0.004, W * 0.5 - 0.004
    mod_w = (x_r - x_l - 3 * gap) / 4.0
    cols = [(x_l + i * (mod_w + gap), x_l + i * (mod_w + gap) + mod_w) for i in range(4)]

    for i in range(3):
        kc.add_shaker_door(f"Door_{i}", cols[i][0], cols[i][1], z0, z1, y_door_front, door_t, col, pal["wood"], frame_w=0.038)
    # Puxadores verticais nas 3 portas
    hz = z1 - 0.14
    kc.add_bar_handle("H_Door_0", (cols[0][1] - 0.022, y_door_front, hz), 0.18, "V", col, pal["black_metal"])
    kc.add_bar_handle("H_Door_1", (cols[1][0] + 0.022, y_door_front, hz), 0.18, "V", col, pal["black_metal"])
    kc.add_bar_handle("H_Door_2", (cols[2][0] + 0.022, y_door_front, hz), 0.18, "V", col, pal["black_metal"])

    # 3 Gavetas no 4º módulo (direita)
    dh = (z1 - z0 - 2 * gap) / 3.0
    gx0, gx1 = cols[3]
    gcx = (gx0 + gx1) * 0.5
    for g in range(3):
        gz0 = z0 + g * (dh + gap)
        gz1 = gz0 + dh
        kc.add_box(f"Drawer_{g}", (gcx, y_door_front + door_t * 0.5, (gz0 + gz1) * 0.5), (gx1 - gx0, door_t, dh), col, pal["wood"])
        kc.add_bar_handle(f"H_Drawer_{g}", (gcx, y_door_front, (gz0 + gz1) * 0.5), 0.16, "H", col, pal["black_metal"])

    # 4. Tampo em granito escuro com abertura real para a cuba (4 segmentos ao redor da cuba)
    top_w = W + 0.024
    top_d = D + 0.036
    top_y_front = -top_d * 0.5 - 0.010
    top_y_back = top_y_front + top_d
    top_cz = H - top_t * 0.5

    # Posição da cuba (centralizada na metade esquerda, x = -0.22)
    sink_cx = -0.22
    sink_cy = -0.01
    sink_w = 0.56
    sink_d = 0.38
    sx0, sx1 = sink_cx - sink_w * 0.5, sink_cx + sink_w * 0.5
    sy0, sy1 = sink_cy - sink_d * 0.5, sink_cy + sink_d * 0.5

    # Esquerda da cuba
    lx0, lx1 = -top_w * 0.5, sx0
    kc.add_box("Top_Left", ((lx0 + lx1) * 0.5, (top_y_front + top_y_back) * 0.5, top_cz), (lx1 - lx0, top_d, top_t), col, pal["granite"])
    # Direita da cuba
    rx0, rx1 = sx1, top_w * 0.5
    kc.add_box("Top_Right", ((rx0 + rx1) * 0.5, (top_y_front + top_y_back) * 0.5, top_cz), (rx1 - rx0, top_d, top_t), col, pal["granite"])
    # Frente da cuba
    kc.add_box("Top_Front", (sink_cx, (top_y_front + sy0) * 0.5, top_cz), (sink_w, sy0 - top_y_front, top_t), col, pal["granite"])
    # Traseira da cuba
    kc.add_box("Top_Back", (sink_cx, (sy1 + top_y_back) * 0.5, top_cz), (sink_w, top_y_back - sy1, top_t), col, pal["granite"])
    # Frontão traseiro em granito (rodabanca)
    kc.add_box("Backsplash", (0.0, top_y_back - 0.012, H + 0.045), (top_w, 0.022, 0.09), col, pal["granite"])

    # 5. Cuba de aço inox embutida + borda + válvula ralo
    basin_depth = 0.16
    bt = 0.008
    # Fundo e 4 paredes da cuba
    kc.add_box("Sink_Floor", (sink_cx, sink_cy, H - basin_depth), (sink_w, sink_d, bt), col, pal["inox"], bevel_width=0.001)
    kc.add_box("Sink_Wall_L", (sx0 + bt * 0.5, sink_cy, H - basin_depth * 0.5), (bt, sink_d, basin_depth), col, pal["inox"], bevel_width=0.001)
    kc.add_box("Sink_Wall_R", (sx1 - bt * 0.5, sink_cy, H - basin_depth * 0.5), (bt, sink_d, basin_depth), col, pal["inox"], bevel_width=0.001)
    kc.add_box("Sink_Wall_F", (sink_cx, sy0 + bt * 0.5, H - basin_depth * 0.5), (sink_w, bt, basin_depth), col, pal["inox"], bevel_width=0.001)
    kc.add_box("Sink_Wall_B", (sink_cx, sy1 - bt * 0.5, H - basin_depth * 0.5), (sink_w, bt, basin_depth), col, pal["inox"], bevel_width=0.001)
    # Borda superior de inox sobreposta
    rim_w = 0.018
    kc.add_box("Sink_Rim_F", (sink_cx, sy0 - rim_w * 0.3, H + 0.002), (sink_w + 2 * rim_w, rim_w, 0.004), col, pal["chrome"], bevel_width=0.001)
    kc.add_box("Sink_Rim_B", (sink_cx, sy1 + rim_w * 0.3, H + 0.002), (sink_w + 2 * rim_w, rim_w, 0.004), col, pal["chrome"], bevel_width=0.001)
    kc.add_box("Sink_Rim_L", (sx0 - rim_w * 0.3, sink_cy, H + 0.002), (rim_w, sink_d, 0.004), col, pal["chrome"], bevel_width=0.001)
    kc.add_box("Sink_Rim_R", (sx1 + rim_w * 0.3, sink_cy, H + 0.002), (rim_w, sink_d, 0.004), col, pal["chrome"], bevel_width=0.001)
    # Válvula/ralo central
    kc.add_cylinder("Sink_Drain", (sink_cx, sink_cy, H - basin_depth + 0.005), 0.042, 0.004, col, pal["chrome"])
    kc.add_cylinder("Sink_Drain_Hole", (sink_cx, sink_cy, H - basin_depth + 0.006), 0.022, 0.004, col, pal["black_metal"])

    # 6. Torneira gourmet de bica alta curva + alavanca monocomando
    fx, fy = sink_cx, sy1 + 0.048
    kc.add_cylinder("Faucet_Base", (fx, fy, H + 0.045), 0.022, 0.09, col, pal["chrome"], bevel_width=0.002)
    # Bica curva via Bezier
    curve_data = bpy.data.curves.new("Faucet_Spout_Curve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.resolution_u = 24
    curve_data.bevel_depth = 0.010
    curve_data.bevel_resolution = 10
    curve_data.use_fill_caps = True
    sp = curve_data.splines.new("BEZIER")
    pts = [
        (Vector((fx, fy, H + 0.08)), Vector((fx, fy, H + 0.04)), Vector((fx, fy, H + 0.24))),
        (Vector((fx, fy - 0.11, H + 0.34)), Vector((fx, fy, H + 0.35)), Vector((fx, fy - 0.21, H + 0.33))),
        (Vector((fx, fy - 0.21, H + 0.22)), Vector((fx, fy - 0.21, H + 0.28)), Vector((fx, fy - 0.21, H + 0.18))),
    ]
    sp.bezier_points.add(len(pts) - 1)
    for i, (co, hl, hr) in enumerate(pts):
        bp = sp.bezier_points[i]
        bp.co, bp.handle_left, bp.handle_right = co, hl, hr
    spout = bpy.data.objects.new("Faucet_Spout", curve_data)
    col.objects.link(spout)
    sr.assign_material(spout, pal["chrome"])
    # Arejador na ponta + alavanca lateral
    kc.add_cylinder("Faucet_Aerator", (fx, fy - 0.21, H + 0.215), 0.013, 0.018, col, pal["black_metal"])
    kc.add_cylinder("Faucet_Lever", (fx + 0.045, fy, H + 0.072), 0.006, 0.07, col, pal["chrome"], rotation=(0.0, math.radians(78), 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Balcao_Pia")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "balcao_pia", elevation_deg=20.0)


if __name__ == "__main__":
    main()
