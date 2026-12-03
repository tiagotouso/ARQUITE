"""
18 — Mesa de Centro Redonda em Vidro Fumê (Ø 0.86m x 0.36m)
Tampo redondo em vidro fumê temperado (12mm) com borda lapidada, calços de apoio,
estrutura circular minimalista em metal preto fosco com 4 hastes e aro inferior.
"""

from __future__ import annotations

import math
import os
import sys

import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if SALA_DIR not in sys.path:
    sys.path.insert(0, SALA_DIR)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402


def make_smoked_glass() -> bpy.types.Material:
    mat, _, bsdf, _ = sr._new_principled_material("Vidro_Fume_Temperado")
    sr._set_input(bsdf, "Base Color", (0.16, 0.18, 0.20, 1.0))
    sr._set_input(bsdf, "Roughness", 0.025)
    sr._set_input(bsdf, "IOR", 1.52)
    sr._set_input(bsdf, "Transmission Weight", 0.88)
    sr._set_input(bsdf, "Coat Weight", 0.4)
    return mat


def add_torus_ring(name: str, r: float, tube_r: float, z: float, col, mat) -> None:
    bpy.ops.mesh.primitive_torus_add(
        major_radius=r,
        minor_radius=tube_r,
        major_segments=64,
        minor_segments=14,
        location=(0.0, 0.0, z),
    )
    obj = bpy.context.active_object
    obj.name = name
    sr.link_to_collection(obj, col)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)


def build(col, pal) -> None:
    R = 0.43
    H = 0.36
    glass_t = 0.012
    smoked = make_smoked_glass()

    # 1. Tampo redondo em vidro fumê temperado
    sc.add_cylinder("Glass_Top", (0.0, 0.0, H - glass_t * 0.5), R, glass_t, col, smoked, vertices=64, bevel_width=0.0025)

    # 2. Estrutura circular em metal preto fosco (aro superior + aro inferior + 4 hastes)
    r_frame = R - 0.035
    add_torus_ring("Top_Ring", r_frame, 0.009, H - glass_t - 0.012, col, pal["black_metal"])
    add_torus_ring("Bot_Ring", r_frame, 0.009, 0.022, col, pal["black_metal"])

    for i in range(4):
        rad = math.radians(45 + i * 90)
        lx, ly = math.cos(rad) * r_frame, math.sin(rad) * r_frame
        sc.add_cylinder(f"Leg_{i}", (lx, ly, (H - glass_t - 0.012) * 0.5 + 0.008), 0.009, H - glass_t - 0.020, col, pal["black_metal"], vertices=24)
        # Ponteira em latão + sapata de borracha
        sc.add_cylinder(f"Brass_Tip_{i}", (lx, ly, 0.045), 0.010, 0.040, col, pal["brass"], vertices=24)
        sc.add_cylinder(f"Pad_{i}", (lx, ly, 0.004), 0.012, 0.008, col, pal["rubber"])
        # Calço superior de apoio do vidro
        sc.add_cylinder(f"Glass_Spacer_{i}", (lx, ly, H - glass_t - 0.002), 0.014, 0.004, col, pal["chrome"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Mesa_Centro_Vidro_Redonda")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "mesa_centro_vidro_redonda", elevation_deg=24.0)


if __name__ == "__main__":
    main()
