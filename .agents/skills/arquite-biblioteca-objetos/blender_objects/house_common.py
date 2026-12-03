"""
house_common.py — Paleta estendida e helpers compartilhados para Quarto de Solteiro,
Quarto de Casal, Banheiro, Área Externa e Plantas do Jardim.
"""

from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

OBJS_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.join(OBJS_DIR, "sala")
if SALA_DIR not in sys.path:
    sys.path.insert(0, SALA_DIR)

import sala_common as sc  # noqa: E402
from sala_common import (  # noqa: E402, F401
    add_bar_handle,
    add_box,
    add_cylinder,
    add_shaker_door,
    create_lathe_mesh,
    sr,
)


def add_tube(name: str, p1: Vector, p2: Vector, radius: float, col, mat, vertices: int = 20) -> None:
    vec = p2 - p1
    if vec.length < 1e-5:
        return
    mid = (p1 + p2) * 0.5
    rot = vec.to_track_quat("Z", "Y").to_euler()
    add_cylinder(name, (mid.x, mid.y, mid.z), radius, vec.length, col, mat, rotation=(rot.x, rot.y, rot.z), vertices=vertices)


def build_house_palette() -> dict[str, bpy.types.Material]:
    pal = sc.build_sala_palette()
    pal.update({
        "porcelain": sr.make_ceramic("House_Porcelain_White", color=(0.94, 0.94, 0.95, 1.0), roughness=0.08, coat_weight=0.85),
        "marble_white": sr.make_ceramic("House_Marble_White", color=(0.90, 0.89, 0.87, 1.0), roughness=0.14, coat_weight=0.55),
        "mirror": sr.make_metal("House_Mirror", color=(0.95, 0.96, 0.97, 1.0), roughness=0.015, brushed=False),
        "bed_blue": sr.make_fabric("House_Bed_BlueGray", color=(0.24, 0.34, 0.44, 1.0), roughness=0.88),
        "bed_white": sr.make_fabric("House_Bed_White", color=(0.91, 0.90, 0.88, 1.0), roughness=0.86),
        "bed_sand": sr.make_fabric("House_Bed_Sand", color=(0.76, 0.70, 0.61, 1.0), roughness=0.88),
        "terracotta": sr.make_ceramic("House_Terracotta", color=(0.56, 0.25, 0.14, 1.0), roughness=0.58, coat_weight=0.08),
        "concrete": sr.make_ceramic("House_Concrete", color=(0.42, 0.43, 0.44, 1.0), roughness=0.78, coat_weight=0.0),
        "brick_dark": sr.make_ceramic("House_Brick_Dark", color=(0.28, 0.14, 0.10, 1.0), roughness=0.82, coat_weight=0.0),
        "bark": sr.make_wood("House_Tree_Bark", color_light=(0.24, 0.16, 0.10, 1.0), color_dark=(0.11, 0.07, 0.04, 1.0), roughness=0.88, grain_scale=9.0),
        "flower_yellow": sr.make_ceramic("House_Flower_Yellow", color=(0.95, 0.74, 0.05, 1.0), roughness=0.45, coat_weight=0.1),
        "flower_pink": sr.make_ceramic("House_Flower_Pink", color=(0.82, 0.22, 0.36, 1.0), roughness=0.48, coat_weight=0.1),
        "flower_purple": sr.make_ceramic("House_Flower_Purple", color=(0.42, 0.22, 0.65, 1.0), roughness=0.50, coat_weight=0.1),
        "cactus_green": sr.make_ceramic("House_Cactus_Green", color=(0.16, 0.34, 0.15, 1.0), roughness=0.52, coat_weight=0.12),
        "pebbles": sr.make_ceramic("House_Pebbles", color=(0.78, 0.76, 0.72, 1.0), roughness=0.72, coat_weight=0.0),
        "ember": sc.kc.make_emissive("House_BBQ_Ember", (1.0, 0.25, 0.03, 1.0), strength=4.5),
    })
    return pal


def render_asset(
    collection: bpy.types.Collection,
    out_dir: str,
    asset_name: str,
    elevation_deg: float = 18.0,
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
