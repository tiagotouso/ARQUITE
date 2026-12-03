"""
Banheiro 04 — Box de Chuveiro em Vidro com Perfil Preto (1.00m x 1.00m x 2.08m)
Base em pedra clara com ralo linear em inox, 2 painéis de vidro temperado com
perfis em alumínio preto fosco, puxador de porta, coluna de ducha com chuveiro
quadrado slim superior e registro misturador cromado.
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
    W, D, H = 1.00, 1.00, 2.05
    hw, hd = W * 0.5, D * 0.5
    base_h = 0.055

    # 1. Base de piso com borda + ralo linear em aço inox
    hc.add_box("Shower_Base", (0.0, 0.0, base_h * 0.5), (W, D, base_h), col, pal["marble_white"], bevel_width=0.004)
    hc.add_box("Linear_Drain", (0.0, hd - 0.14, base_h + 0.001), (0.68, 0.065, 0.004), col, pal["inox"], bevel_width=0.001)

    # 2. Vidros temperados em L (frente em -Y com porta, lateral direita em +X) + perfis pretos
    glass_h = H - base_h - 0.03
    glass_cz = base_h + glass_h * 0.5 + 0.015
    # Frente (-Y): painel fixo esquerdo + porta direita
    hc.add_box("Glass_Front_Fixed", (-hw * 0.5, -hd + 0.025, glass_cz), (hw - 0.03, 0.010, glass_h), col, pal["glass"], bevel_width=0.002)
    hc.add_box("Glass_Front_Door", (hw * 0.5, -hd + 0.042, glass_cz), (hw - 0.03, 0.010, glass_h), col, pal["glass"], bevel_width=0.002)
    # Lateral direita (+X)
    hc.add_box("Glass_Side_R", (hw - 0.025, 0.0, glass_cz), (0.010, D - 0.05, glass_h), col, pal["glass"], bevel_width=0.002)

    # Perfis estruturais em metal preto fosco (trilho superior, base e colunas)
    hc.add_box("Track_Top_F", (0.0, -hd + 0.032, H), (W, 0.042, 0.036), col, pal["black_metal"])
    hc.add_box("Track_Top_R", (hw - 0.025, 0.0, H), (0.036, D, 0.036), col, pal["black_metal"])
    hc.add_box("Post_FL", (-hw + 0.018, -hd + 0.025, glass_cz), (0.030, 0.030, glass_h + 0.03), col, pal["black_metal"])
    hc.add_box("Post_FR", (hw - 0.022, -hd + 0.025, glass_cz), (0.032, 0.032, glass_h + 0.03), col, pal["black_metal"])
    hc.add_box("Post_BR", (hw - 0.022, hd - 0.018, glass_cz), (0.030, 0.030, glass_h + 0.03), col, pal["black_metal"])
    # Puxador da porta de vidro
    hc.add_bar_handle("Door_Handle", (0.08, -hd + 0.036, 1.05), 0.24, "V", col, pal["black_metal"], standoff=0.032)

    # 3. Coluna de ducha na parede traseira (+Y) com chuveiro quadrado slim + registro
    hc.add_box("Shower_Column_Back", (0.0, hd - 0.02, 1.15), (0.14, 0.032, 1.85), col, pal["black_metal"], bevel_width=0.004)
    # Braço e ducha quadrada superior
    hc.add_box("Shower_Arm", (0.0, hd - 0.22, 1.98), (0.028, 0.40, 0.028), col, pal["chrome"])
    hc.add_box("Shower_Head", (0.0, hd - 0.40, 1.95), (0.24, 0.24, 0.014), col, pal["chrome"], bevel_width=0.003)
    # Registro misturador monocomando
    hc.add_cylinder("Mixer_Plate", (0.0, hd - 0.042, 1.08), 0.055, 0.016, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))
    hc.add_cylinder("Mixer_Knob", (0.0, hd - 0.072, 1.08), 0.016, 0.055, col, pal["chrome"], rotation=(math.radians(90), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Box_Chuveiro")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "box_chuveiro", elevation_deg=15.0)


if __name__ == "__main__":
    main()
