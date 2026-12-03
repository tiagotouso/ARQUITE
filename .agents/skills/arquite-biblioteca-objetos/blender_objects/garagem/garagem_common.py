"""
garagem_common.py — Materiais automotivos PBR (pintura metálica com verniz/clearcoat,
pneus, liga leve, vidro fumê, LEDs de farol/lanterna, cromado) e helpers geométricos
para modelar veículos detalhados na garagem.
"""

from __future__ import annotations

import math
import os
import sys

import bmesh
import bpy

GARAGEM_DIR = os.path.dirname(os.path.abspath(__file__))
COZINHA_DIR = os.path.abspath(os.path.join(GARAGEM_DIR, "..", "cozinha"))
if COZINHA_DIR not in sys.path:
    sys.path.insert(0, COZINHA_DIR)

import kitchen_common as kc  # noqa: E402
from kitchen_common import (  # noqa: E402, F401
    add_box,
    add_cylinder,
    create_lathe_mesh,
    sr,
)


def make_car_paint(
    name: str,
    color: tuple[float, float, float, float],
    metallic: float = 0.72,
    roughness: float = 0.16,
) -> bpy.types.Material:
    mat, _, bsdf, _ = sr._new_principled_material(name)
    sr._set_input(bsdf, "Base Color", color)
    sr._set_input(bsdf, "Metallic", metallic)
    sr._set_input(bsdf, "Roughness", roughness)
    sr._set_input(bsdf, "Coat Weight", 1.0)
    sr._set_input(bsdf, "Coat Roughness", 0.04)
    return mat


def build_garagem_palette() -> dict[str, bpy.types.Material]:
    pal = kc.build_palette()
    pal.update({
        "paint_yellow": make_car_paint("Paint_Camaro_Yellow", (0.92, 0.66, 0.03, 1.0), metallic=0.55, roughness=0.14),
        "paint_bmw_blue": make_car_paint("Paint_BMW_Blue", (0.04, 0.15, 0.42, 1.0), metallic=0.82, roughness=0.14),
        "paint_suv_silver": make_car_paint("Paint_SUV_Silver", (0.48, 0.51, 0.55, 1.0), metallic=0.85, roughness=0.18),
        "paint_jeep_olive": make_car_paint("Paint_Jeep_Olive", (0.16, 0.23, 0.14, 1.0), metallic=0.30, roughness=0.28),
        "paint_moto_red": make_car_paint("Paint_Moto_Red", (0.68, 0.03, 0.03, 1.0), metallic=0.68, roughness=0.14),
        "paint_bike_teal": make_car_paint("Paint_Bike_Teal", (0.04, 0.40, 0.44, 1.0), metallic=0.65, roughness=0.18),
        "tire": sr.make_rubber("Garage_Tire", color=(0.025, 0.025, 0.028, 1.0), roughness=0.82),
        "alloy": sr.make_metal("Garage_Alloy_Rim", color=(0.80, 0.82, 0.85, 1.0), roughness=0.16, brushed=False),
        "dark_alloy": sr.make_metal("Garage_Dark_Alloy", color=(0.14, 0.15, 0.16, 1.0), roughness=0.24, brushed=False),
        "brake_disc": sr.make_metal("Garage_Brake_Disc", color=(0.62, 0.63, 0.65, 1.0), roughness=0.30, brushed=True),
        "caliper_red": make_car_paint("Garage_Caliper_Red", (0.82, 0.05, 0.04, 1.0), metallic=0.3, roughness=0.22),
        "car_glass": sr.make_ceramic("Garage_Car_Glass", color=(0.02, 0.025, 0.035, 1.0), roughness=0.03, coat_weight=1.0),
        "headlight": kc.make_emissive("Garage_Headlight", (0.95, 0.97, 1.0, 1.0), strength=6.0),
        "taillight": kc.make_emissive("Garage_Taillight", (0.95, 0.04, 0.03, 1.0), strength=4.5),
        "amber_light": kc.make_emissive("Garage_Amber", (1.0, 0.45, 0.02, 1.0), strength=3.5),
        "plate_white": sr.make_plastic("Garage_Plate", color=(0.90, 0.91, 0.92, 1.0), roughness=0.25),
    })
    return pal


def add_wheel(
    name_prefix: str,
    center: tuple[float, float, float],
    radius: float,
    width: float,
    col: bpy.types.Collection,
    pal: dict[str, bpy.types.Material],
    side_sign: float,
    rim_mat_key: str = "alloy",
    spokes: int = 5,
) -> None:
    """Cria roda detalhada (pneu, aro de liga leve, raios, disco de freio e pinça vermelha)."""
    cx, cy, cz = center
    rot_x = (0.0, math.radians(90), 0.0)
    # Pneu
    add_cylinder(f"{name_prefix}_Tire", (cx, cy, cz), radius, width, col, pal["tire"], rotation=rot_x, vertices=40, bevel_width=width * 0.16)
    # Aro externo metálico
    rim_r = radius * 0.66
    add_cylinder(f"{name_prefix}_Rim", (cx + side_sign * 0.008, cy, cz), rim_r, width * 0.94, col, pal[rim_mat_key], rotation=rot_x, vertices=36, bevel_width=0.006)
    # Fundo escuro interno do aro
    add_cylinder(f"{name_prefix}_Inner", (cx + side_sign * 0.012, cy, cz), rim_r * 0.86, width * 0.88, col, pal["black_metal"], rotation=rot_x, vertices=32)
    # Disco de freio + cubo central
    add_cylinder(f"{name_prefix}_Disc", (cx + side_sign * (width * 0.16), cy, cz), rim_r * 0.68, 0.016, col, pal["brake_disc"], rotation=rot_x, vertices=32)
    add_cylinder(f"{name_prefix}_Hub", (cx + side_sign * (width * 0.42), cy, cz), rim_r * 0.22, 0.036, col, pal[rim_mat_key], rotation=rot_x, vertices=24)
    # Pinça de freio esportiva
    add_box(f"{name_prefix}_Caliper", (cx + side_sign * (width * 0.22), cy - rim_r * 0.42, cz + rim_r * 0.16), (0.042, 0.065, 0.095), col, pal["caliper_red"], bevel_width=0.006)
    # Raios da roda
    for s_idx in range(spokes):
        ang = math.radians(s_idx * (360.0 / spokes))
        add_box(
            f"{name_prefix}_Spoke_{s_idx}",
            (cx + side_sign * (width * 0.44), cy + math.cos(ang) * rim_r * 0.42, cz + math.sin(ang) * rim_r * 0.42),
            (0.022, rim_r * 0.82, 0.026),
            col,
            pal[rim_mat_key],
            bevel_width=0.003,
            rotation=(ang, 0.0, 0.0),
        )


def add_extruded_profile(
    name: str,
    profile_yz: list[tuple[float, float]],
    width_x: float,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    bevel_width: float = 0.025,
    bevel_segments: int = 3,
    taper_top_x: float = 1.0,
) -> bpy.types.Object:
    """
    Cria uma silhueta lateral (Y, Z) extrudada em X (-width/2 .. +width/2),
    opcionalmente estreitando no topo (taper_top_x < 1.0) para cabines/carrocerias!
    """
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    z_min = min(z for _, z in profile_yz)
    z_max = max(z for _, z in profile_yz)
    z_span = max(z_max - z_min, 1e-4)

    left_verts = []
    right_verts = []
    for y, z in profile_yz:
        frac = (z - z_min) / z_span
        half_x = width_x * 0.5 * (1.0 - (1.0 - taper_top_x) * frac)
        left_verts.append(bm.verts.new((-half_x, y, z)))
        right_verts.append(bm.verts.new((half_x, y, z)))

    bm.faces.new(left_verts)
    bm.faces.new(list(reversed(right_verts)))
    n = len(profile_yz)
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((left_verts[i], right_verts[i], right_verts[ni], left_verts[ni]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    if bevel_width > 0.0:
        sr.add_bevel(obj, width=bevel_width, segments=bevel_segments)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)
    return obj


def render_garagem_asset(
    collection: bpy.types.Collection,
    out_dir: str,
    asset_name: str,
    elevation_deg: float = 16.0,
    margin_factor: float = 0.96,
) -> dict[str, str]:
    return sr.finalize_and_render(
        collection=collection,
        output_dir=out_dir,
        asset_name=asset_name,
        resolution=(1024, 1024),
        engine="CYCLES",
        samples=36,
        elevation_deg=elevation_deg,
        angles=(0, 90, 180, 270),
        margin_factor=margin_factor,
    )
