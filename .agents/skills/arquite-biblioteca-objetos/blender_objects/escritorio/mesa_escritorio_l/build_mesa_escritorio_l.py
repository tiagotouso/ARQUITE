"""
Escritório 02 — Mesa de Escritório Executiva em L (1.65m x 1.38m x 0.75m)
Tampo em L em madeira freijó com passa-fios metálico, estrutura tubular em aço preto
fosco com pés niveladores e gaveteiro lateral integrado com 3 gavetas e puxadores metálicos.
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
    H = 0.75
    top_t = 0.032
    mat_wood = pal["wood"]
    mat_metal = pal["black_metal"]
    mat_chrome = pal["chrome"]

    # 1. Tampo em L (mesa principal 1.65x0.68 ao longo de X + extensão direita 0.58x0.70 em -Y)
    hc.add_box("Top_Main", (0.0, 0.34, H - top_t * 0.5), (1.65, 0.68, top_t), col, mat_wood, bevel_width=0.004)
    hc.add_box("Top_Return", (0.535, -0.35, H - top_t * 0.5), (0.58, 0.70, top_t), col, mat_wood, bevel_width=0.004)

    # Passa-fios circular metálico na mesa principal
    hc.add_cylinder("Cable_Grommet", (-0.35, 0.56, H + 0.001), 0.028, 0.006, col, mat_metal)

    # 2. Pés metálicos em quadro U na extremidade esquerda (-X) e na ponta da extensão (-Y)
    leg_h = H - top_t
    tube = 0.040
    # Pé esquerdo em U
    lx = -0.76
    hc.add_box("LegL_Top", (lx, 0.34, H - top_t - tube * 0.5), (tube, 0.62, tube), col, mat_metal)
    hc.add_box("LegL_Bot", (lx, 0.34, tube * 0.5 + 0.008), (tube, 0.62, tube), col, mat_metal)
    for sy in (0.05, 0.63):
        hc.add_box(f"LegL_P_{sy:.2f}", (lx, sy, leg_h * 0.5 + 0.004), (tube, tube, leg_h), col, mat_metal)
        hc.add_cylinder(f"PadL_{sy:.2f}", (lx, sy, 0.004), 0.018, 0.008, col, pal["rubber"])

    # Pé traseiro direito
    for px, py in ((0.78, 0.63), (0.78, -0.66), (0.28, -0.66)):
        hc.add_box(f"Post_{px:+.2f}_{py:+.2f}", (px, py, leg_h * 0.5 + 0.004), (tube, tube, leg_h), col, mat_metal)
        hc.add_cylinder(f"Pad_{px:+.2f}_{py:+.2f}", (px, py, 0.004), 0.018, 0.008, col, pal["rubber"])

    # Longarinas sob o tampo + painel de modéstia traseiro (+Y)
    hc.add_box("Beam_Main", (0.0, 0.54, H - top_t - 0.025), (1.52, 0.036, 0.044), col, mat_metal)
    hc.add_box("Modesty_Panel", (-0.18, 0.61, 0.52), (1.12, 0.018, 0.34), col, mat_metal, bevel_width=0.002)

    # 3. Gaveteiro integrado sob a extensão direita (3 gavetas voltadas para -X / centro)
    hc.add_box("Drawer_Unit", (0.535, -0.26, 0.37), (0.48, 0.52, 0.64), col, mat_metal, bevel_width=0.004)
    for i in range(3):
        dz = 0.17 + i * 0.205
        hc.add_box(f"Drawer_Front_{i}", (0.292, -0.26, dz), (0.018, 0.48, 0.185), col, mat_wood, bevel_width=0.003)
        hc.add_box(f"Drawer_Pull_{i}", (0.278, -0.26, dz + 0.03), (0.014, 0.14, 0.012), col, mat_chrome, bevel_width=0.002)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Mesa_Escritorio_L")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "mesa_escritorio_l", elevation_deg=20.0)


if __name__ == "__main__":
    main()
