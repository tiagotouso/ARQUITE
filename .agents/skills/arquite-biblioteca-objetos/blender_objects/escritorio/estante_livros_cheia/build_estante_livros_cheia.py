"""
Escritório 01 — Estante de Livros Executiva Cheia de Livros (1.12m x 0.34m x 1.94m)
Estrutura industrial em aço preto fosco com 5 prateleiras em madeira freijó,
gabinete inferior com 2 portas fechadas e dezenas de livros variados (verticais,
inclinados e pilhas horizontais) em capas coloridas sóbrias + lombadas realistas.
Frente em -Y.
"""

from __future__ import annotations

import math
import os
import random
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def build(col, pal) -> None:
    rng = random.Random(2026)
    W, D, H = 1.12, 0.34, 1.94
    hw, hd = W * 0.5, D * 0.5
    tube = 0.024

    mat_metal = pal["black_metal"]
    mat_wood = pal["wood"]
    mat_pages = sr.make_ceramic("Book_Pages_Cream", color=(0.93, 0.90, 0.83, 1.0), roughness=0.85, coat_weight=0.0)
    book_mats = [
        sr.make_ceramic("Book_Navy", color=(0.09, 0.17, 0.32, 1.0), roughness=0.58, coat_weight=0.06),
        sr.make_ceramic("Book_Burgundy", color=(0.48, 0.08, 0.12, 1.0), roughness=0.58, coat_weight=0.06),
        sr.make_ceramic("Book_Forest", color=(0.10, 0.28, 0.18, 1.0), roughness=0.58, coat_weight=0.06),
        sr.make_ceramic("Book_Mustard", color=(0.76, 0.56, 0.14, 1.0), roughness=0.58, coat_weight=0.06),
        sr.make_ceramic("Book_Slate", color=(0.24, 0.28, 0.34, 1.0), roughness=0.58, coat_weight=0.06),
        sr.make_ceramic("Book_Terra", color=(0.64, 0.28, 0.16, 1.0), roughness=0.58, coat_weight=0.06),
        sr.make_ceramic("Book_Cream", color=(0.84, 0.80, 0.72, 1.0), roughness=0.62, coat_weight=0.04),
    ]

    # 1. Estrutura metálica preta (4 colunas verticais + travessas laterais + X traseiro)
    for sx in (-hw + tube * 0.5, hw - tube * 0.5):
        for sy in (-hd + tube * 0.5, hd - tube * 0.5):
            hc.add_box(f"Post_{sx:+.2f}_{sy:+.2f}", (sx, sy, H * 0.5 + 0.004), (tube, tube, H - 0.008), col, mat_metal, bevel_width=0.002)
            hc.add_cylinder(f"Pad_{sx:+.2f}_{sy:+.2f}", (sx, sy, 0.004), 0.014, 0.008, col, pal["rubber"])

    # Gabinete inferior fechado (z = 0.08 até 0.46) com 2 portas
    hc.add_box("Lower_Box", (0.0, 0.008, 0.27), (W - 2 * tube, D - 0.025, 0.36), col, mat_wood, bevel_width=0.003)
    door_w = (W - 2 * tube - 0.012) * 0.5
    for side in (-1.0, 1.0):
        hc.add_box(f"Lower_Door_{side:+.0f}", (side * (door_w * 0.5 + 0.003), -hd + 0.014, 0.27), (door_w, 0.018, 0.34), col, mat_wood, bevel_width=0.003)
        hc.add_box(f"Lower_Handle_{side:+.0f}", (side * 0.045, -hd + 0.001, 0.37), (0.010, 0.014, 0.095), col, pal["chrome"], bevel_width=0.002)

    # 5 prateleiras abertas de madeira (topo do gabinete + 4 prateleiras + tampo superior)
    shelf_zs = [0.46, 0.82, 1.18, 1.54, 1.91]
    for idx, sz in enumerate(shelf_zs):
        hc.add_box(f"Shelf_{idx}", (0.0, 0.0, sz), (W - 2 * tube + 0.004, D - 0.01, 0.024), col, mat_wood, bevel_width=0.003)
        # Travessas laterais metálicas sob cada prateleira
        for sx in (-hw + tube * 0.5, hw - tube * 0.5):
            hc.add_box(f"SideBar_{idx}_{sx:+.2f}", (sx, 0.0, sz - 0.014), (tube * 0.85, D - 2 * tube, 0.018), col, mat_metal)

    # Fundo fino de contenção traseiro (+Y) nas prateleiras
    hc.add_box("Back_Panel", (0.0, hd - 0.008, 1.18), (W - 2 * tube, 0.010, 1.46), col, pal["black_plastic"], bevel_width=0.001)

    # 2. Preencher as 4 prateleiras abertas (z = 0.46, 0.82, 1.18, 1.54) com livros variados!
    inner_left = -hw + tube + 0.025
    inner_right = hw - tube - 0.025

    for s_idx, base_z in enumerate(shelf_zs[:-1]):
        top_surface = base_z + 0.012
        cur_x = inner_left
        b_i = 0

        # Em prateleiras alternadas, coloca uma pilha horizontal de 3 livros num canto
        if s_idx % 2 == 1:
            stack_x = inner_left + 0.115
            stack_z = top_surface
            for k in range(3):
                bh = rng.uniform(0.026, 0.038)
                bw = rng.uniform(0.20, 0.23)
                bd = rng.uniform(0.16, 0.19)
                b_mat = book_mats[(s_idx * 5 + k) % len(book_mats)]
                hc.add_box(f"Stack_{s_idx}_{k}", (stack_x, 0.01, stack_z + bh * 0.5), (bw, bd, bh), col, b_mat, bevel_width=0.002)
                hc.add_box(f"StackP_{s_idx}_{k}", (stack_x + 0.003, 0.01, stack_z + bh * 0.5), (bw - 0.006, bd - 0.012, bh - 0.006), col, mat_pages)
                stack_z += bh
            cur_x = inner_left + 0.26

        # Fileiras de livros verticais (com pequenas pausas e alguns levemente inclinados)
        while cur_x < inner_right - 0.05:
            # Pequena pausa decorativa ocasional
            if b_i > 0 and b_i % 9 == 0 and cur_x < inner_right - 0.18:
                cur_x += 0.065
            thick = rng.uniform(0.022, 0.044)
            if cur_x + thick > inner_right:
                break
            height = rng.uniform(0.21, 0.30)
            depth = rng.uniform(0.17, 0.23)
            b_mat = book_mats[rng.randrange(len(book_mats))]
            by = -hd + 0.05 + depth * 0.5 + rng.uniform(-0.01, 0.015)

            # Capa do livro + miolo de páginas claro visível no topo
            hc.add_box(f"Book_{s_idx}_{b_i}", (cur_x + thick * 0.5, by, top_surface + height * 0.5), (thick, depth, height), col, b_mat, bevel_width=0.002)
            hc.add_box(f"BookPages_{s_idx}_{b_i}", (cur_x + thick * 0.5, by + 0.005, top_surface + height * 0.5), (thick - 0.006, depth - 0.008, height - 0.006), col, mat_pages)

            cur_x += thick + 0.0025
            b_i += 1


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Estante_Livros_Cheia")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "estante_livros_cheia", elevation_deg=15.0)


if __name__ == "__main__":
    main()
