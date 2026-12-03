"""
sala_common.py — Paleta de materiais e helpers compartilhados para os 17 objetos
da Sala de Estar / TV (madeira freijó, linho cinza/bege, veludo terracota, metal
preto fosco, cerâmica, vidro e eletrônicos).
"""

from __future__ import annotations

import math
import os
import sys

import bpy

SALA_DIR = os.path.dirname(os.path.abspath(__file__))
COZINHA_DIR = os.path.abspath(os.path.join(SALA_DIR, "..", "cozinha"))
if COZINHA_DIR not in sys.path:
    sys.path.insert(0, COZINHA_DIR)

# Reaproveita os helpers geométricos e studio_render já validados
import kitchen_common as kc  # noqa: E402
from kitchen_common import (  # noqa: E402, F401
    add_bar_handle,
    add_box,
    add_cylinder,
    add_shaker_door,
    create_lathe_mesh,
    sr,
)


def build_sala_palette() -> dict[str, bpy.types.Material]:
    pal = kc.build_palette()
    # Tecidos e acabamentos específicos da sala de estar
    pal.update({
        "sofa_fabric": sr.make_fabric(
            "Sala_Sofa_Linho_Cinza",
            color=(0.38, 0.39, 0.41, 1.0),
            roughness=0.88,
            weave_scale=150.0,
        ),
        "pillow_beige": sr.make_fabric(
            "Sala_Almofada_Bege",
            color=(0.74, 0.68, 0.59, 1.0),
            roughness=0.86,
            weave_scale=140.0,
        ),
        "pillow_terracotta": sr.make_fabric(
            "Sala_Almofada_Terracota",
            color=(0.56, 0.25, 0.16, 1.0),
            roughness=0.84,
            weave_scale=140.0,
        ),
        "accent_olive": sr.make_fabric(
            "Sala_Estofado_VerdeOliva",
            color=(0.24, 0.32, 0.25, 1.0),
            roughness=0.86,
            weave_scale=145.0,
        ),
        "rug_fabric": sr.make_fabric(
            "Sala_Tapete_Trama",
            color=(0.68, 0.64, 0.58, 1.0),
            roughness=0.94,
            weave_scale=95.0,
        ),
        "rug_border": sr.make_fabric(
            "Sala_Tapete_Borda",
            color=(0.35, 0.33, 0.30, 1.0),
            roughness=0.92,
            weave_scale=110.0,
        ),
        "lampshade": sr.make_fabric(
            "Sala_Cupula_Tecido",
            color=(0.92, 0.89, 0.82, 1.0),
            roughness=0.82,
            weave_scale=160.0,
        ),
        "ceramic_pot": sr.make_ceramic(
            "Sala_Vaso_Ceramica",
            color=(0.82, 0.78, 0.72, 1.0),
            roughness=0.35,
            coat_weight=0.25,
        ),
        "soil": sr.make_fabric(
            "Sala_Terra",
            color=(0.11, 0.08, 0.05, 1.0),
            roughness=0.96,
            weave_scale=60.0,
        ),
        "leaf_green": sr.make_ceramic(
            "Sala_Folha_Verde",
            color=(0.12, 0.28, 0.11, 1.0),
            roughness=0.38,
            coat_weight=0.25,
        ),
        "leaf_light": sr.make_ceramic(
            "Sala_Folha_Clara",
            color=(0.22, 0.42, 0.16, 1.0),
            roughness=0.40,
            coat_weight=0.20,
        ),
        "brass": sr.make_metal(
            "Sala_Latao",
            color=(0.78, 0.60, 0.26, 1.0),
            roughness=0.26,
            brushed=True,
        ),
        "canvas_white": sr.make_fabric(
            "Sala_Tela_Branca",
            color=(0.92, 0.90, 0.86, 1.0),
            roughness=0.90,
            weave_scale=180.0,
        ),
    })
    return pal


def render_sala_asset(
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
