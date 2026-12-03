"""
23 — Botijão de Gás P13 (Ø 0.36m x 0.48m)
Clássico botijão de gás de cozinha com aro inferior de apoio, corpo metálico bojudo
com cordão de solda central, alça superior protetora com recortes laterais,
válvula central em latão dourado e regulador de pressão com registro.
"""

from __future__ import annotations

import math
import os
import sys

import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COZINHA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if COZINHA_DIR not in sys.path:
    sys.path.insert(0, COZINHA_DIR)

import kitchen_common as kc  # noqa: E402
from kitchen_common import sr  # noqa: E402


def build(col, pal) -> None:
    mat_cylinder = sr.make_metal("Botijao_Cinza_Metalico", color=(0.54, 0.56, 0.58, 1.0), roughness=0.42, brushed=True)
    mat_brass = sr.make_metal("Botijao_Valvula_Latao", color=(0.82, 0.63, 0.20, 1.0), roughness=0.25, brushed=False)
    mat_red_seal = sr.make_plastic("Botijao_Lacre_Vermelho", color=(0.78, 0.12, 0.10, 1.0), roughness=0.35)

    # 1. Aro de base inferior (anel apoiado em z = 0..0.045)
    base_profile = [
        (0.132, 0.000),
        (0.140, 0.000),
        (0.145, 0.045),
        (0.138, 0.055),
        (0.132, 0.045),
        (0.132, 0.000),
    ]
    kc.create_lathe_mesh("Base_Ring", base_profile, 56, col, mat_cylinder)

    # 2. Corpo principal bojudo do P13 (z = 0.032..0.385, raio max 0.18m)
    body_profile = [
        (0.0, 0.030),
        (0.110, 0.036),
        (0.155, 0.068),
        (0.178, 0.115),
        (0.180, 0.205),
        (0.183, 0.210),  # cordão de solda central
        (0.180, 0.215),
        (0.178, 0.300),
        (0.152, 0.348),
        (0.105, 0.378),
        (0.034, 0.390),
        (0.0, 0.390),
    ]
    kc.create_lathe_mesh("Tank_Body", body_profile, 64, col, mat_cylinder, subsurf=True)

    # Faixa sutil pintada no corpo (detalhe realista de identificação)
    kc.add_cylinder("Tank_Stripe", (0.0, 0.0, 0.265), 0.1805, 0.036, col, mat_red_seal, vertices=64)

    # 3. Alça superior protetora (aro superior + 2 colunas largas formando as pegas laterais)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.106,
        minor_radius=0.011,
        major_segments=56,
        minor_segments=14,
        location=(0.0, 0.0, 0.468),
    )
    top_ring = bpy.context.active_object
    top_ring.name = "Handle_Top_Ring"
    sr.link_to_collection(top_ring, col)
    sr.smooth_object(top_ring)
    sr.assign_material(top_ring, mat_cylinder)

    # 2 paredes/colunas de ligação da alça ao ombro do botijão (deixando aberturas laterais para as mãos)
    for idx, ang_deg in enumerate((0, 180)):
        rad = math.radians(ang_deg)
        kc.add_box(
            f"Handle_Strut_{idx}",
            (math.cos(rad) * 0.106, math.sin(rad) * 0.106, 0.415),
            (0.014, 0.075, 0.105),
            col,
            mat_cylinder,
            bevel_width=0.003,
            rotation=(0.0, 0.0, rad),
        )

    # 4. Válvula central em latão dourado + regulador de pressão + registro borboleta
    kc.add_cylinder("Valve_Neck", (0.0, 0.0, 0.408), 0.020, 0.040, col, mat_brass, vertices=24, bevel_width=0.002)
    kc.add_cylinder("Valve_Nut", (0.0, 0.0, 0.422), 0.024, 0.016, col, mat_brass, vertices=6, bevel_width=0.001)
    # Regulador de pressão acoplado
    kc.add_cylinder("Regulator_Body", (0.0, -0.025, 0.448), 0.034, 0.024, col, pal["chrome"], vertices=32, bevel_width=0.004)
    kc.add_cylinder("Regulator_Stem", (0.0, 0.0, 0.440), 0.012, 0.032, col, mat_brass, vertices=20)
    # Borboleta de rosca + bico de saída de mangueira
    kc.add_box("Regulator_Butterfly", (0.0, 0.028, 0.440), (0.055, 0.010, 0.016), col, pal["black_plastic"], bevel_width=0.002)
    kc.add_cylinder("Hose_Nozzle", (0.0, -0.068, 0.448), 0.006, 0.036, col, mat_brass, rotation=(math.radians(90), 0.0, 0.0))


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Botijao_Gas")
    pal = kc.build_palette()
    build(col, pal)
    kc.render_kitchen_asset(col, SCRIPT_DIR, "botijao_gas", elevation_deg=20.0)


if __name__ == "__main__":
    main()
