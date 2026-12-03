"""
kitchen_common.py — Materiais unificados e helpers geométricos para todos os
objetos da cozinha completa (madeira freijó, inox, preto fosco, granito escuro,
vidro, estofado e ferragens).
"""

from __future__ import annotations

import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

COZINHA_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.abspath(os.path.join(COZINHA_DIR, "..", ".."))
SKILL_SCRIPTS = os.path.join(SKILL_DIR, "scripts")
if not os.path.isdir(SKILL_SCRIPTS):
    SKILL_SCRIPTS = os.path.join(
        SKILL_DIR, ".agents", "skills", "arquite-biblioteca-objetos", "scripts"
    )
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

import studio_render as sr  # noqa: E402


# ---------------------------------------------------------------------------
# Paleta unificada da cozinha
# ---------------------------------------------------------------------------

def make_granite(
    name: str = "Granito_SaoGabriel",
    base_dark: tuple[float, float, float, float] = (0.045, 0.047, 0.052, 1.0),
    speck_light: tuple[float, float, float, float] = (0.14, 0.145, 0.155, 1.0),
    roughness: float = 0.16,
) -> bpy.types.Material:
    mat, nt, bsdf, _ = sr._new_principled_material(name)
    nodes, links = nt.nodes, nt.links

    tex_coord = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 95.0
    noise.inputs["Detail"].default_value = 12.0
    noise.inputs["Roughness"].default_value = 0.65

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = base_dark
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = speck_light

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.02
    bump.inputs["Distance"].default_value = 0.0008

    sr._set_input(bsdf, "Roughness", roughness)
    sr._set_input(bsdf, "Coat Weight", 0.55)
    sr._set_input(bsdf, "Coat Roughness", 0.08)

    links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_emissive(
    name: str,
    color: tuple[float, float, float, float] = (0.2, 0.85, 1.0, 1.0),
    strength: float = 3.5,
) -> bpy.types.Material:
    mat, _, bsdf, _ = sr._new_principled_material(name)
    sr._set_input(bsdf, "Base Color", color)
    sr._set_input(bsdf, "Emission Color", color)
    sr._set_input(bsdf, "Emission Strength", strength)
    sr._set_input(bsdf, "Roughness", 0.2)
    return mat


def build_palette() -> dict[str, bpy.types.Material]:
    return {
        "wood": sr.make_wood(
            "Kitchen_Wood_Freijo",
            color_light=(0.39, 0.22, 0.11, 1.0),
            color_dark=(0.18, 0.095, 0.042, 1.0),
            roughness=0.36,
            grain_scale=4.2,
        ),
        "back_mdf": sr.make_wood(
            "Kitchen_MDF_Back",
            color_light=(0.54, 0.42, 0.30, 1.0),
            color_dark=(0.40, 0.30, 0.20, 1.0),
            roughness=0.68,
            grain_scale=8.0,
        ),
        "inox": sr.make_metal(
            "Kitchen_Inox_Brushed",
            color=(0.74, 0.76, 0.78, 1.0),
            roughness=0.24,
            brushed=True,
        ),
        "chrome": sr.make_metal(
            "Kitchen_Chrome",
            color=(0.86, 0.87, 0.89, 1.0),
            roughness=0.09,
            brushed=False,
        ),
        "black_metal": sr.make_metal(
            "Kitchen_Black_Metal",
            color=(0.055, 0.055, 0.06, 1.0),
            roughness=0.34,
            brushed=True,
        ),
        "cast_iron": sr.make_metal(
            "Kitchen_Cast_Iron",
            color=(0.04, 0.04, 0.045, 1.0),
            roughness=0.58,
            brushed=True,
        ),
        "black_plastic": sr.make_plastic(
            "Kitchen_Black_Plastic",
            color=(0.05, 0.05, 0.055, 1.0),
            roughness=0.28,
        ),
        "gray_plastic": sr.make_plastic(
            "Kitchen_Gray_Plastic",
            color=(0.24, 0.25, 0.27, 1.0),
            roughness=0.36,
        ),
        "white_plastic": sr.make_plastic(
            "Kitchen_White_Plastic",
            color=(0.88, 0.88, 0.87, 1.0),
            roughness=0.26,
        ),
        "rubber": sr.make_rubber("Kitchen_Rubber"),
        "granite": make_granite("Kitchen_Granite"),
        "glass": sr.make_glass("Kitchen_Clear_Glass", color=(0.95, 0.98, 0.99, 1.0), roughness=0.03),
        "dark_glass": sr.make_ceramic(
            "Kitchen_Dark_Glass",
            color=(0.025, 0.028, 0.032, 1.0),
            roughness=0.04,
            coat_weight=0.95,
        ),
        "fabric": sr.make_fabric(
            "Kitchen_Fabric_Linen",
            color=(0.70, 0.65, 0.57, 1.0),
            roughness=0.86,
        ),
        "led_cyan": make_emissive("Kitchen_LED_Cyan", (0.25, 0.85, 1.0, 1.0), strength=3.0),
        "led_warm": make_emissive("Kitchen_LED_Warm", (1.0, 0.92, 0.78, 1.0), strength=4.0),
        "led_red": make_emissive("Kitchen_LED_Red", (0.95, 0.15, 0.10, 1.0), strength=3.0),
    }


# ---------------------------------------------------------------------------
# Helpers geométricos
# ---------------------------------------------------------------------------

def add_box(
    name: str,
    center: tuple[float, float, float],
    dims: tuple[float, float, float],
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    bevel_width: float = 0.0025,
    bevel_segments: int = 3,
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    sr.link_to_collection(obj, col)
    if bevel_width > 0.0:
        sr.add_bevel(obj, width=bevel_width, segments=bevel_segments)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)
    return obj


def add_cylinder(
    name: str,
    center: tuple[float, float, float],
    radius: float,
    depth: float,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0),
    vertices: int = 28,
    bevel_width: float = 0.0,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth, location=center, rotation=rotation
    )
    obj = bpy.context.active_object
    obj.name = name
    sr.link_to_collection(obj, col)
    if bevel_width > 0.0:
        sr.add_bevel(obj, width=bevel_width, segments=2)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)
    return obj


def create_lathe_mesh(
    name: str,
    profile_rz: list[tuple[float, float]],
    segments: int,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    location: tuple[float, float, float] = (0.0, 0.0, 0.0),
    subsurf: bool = False,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()

    rings = []
    for r, z in profile_rz:
        if r <= 1e-6:
            rings.append([bm.verts.new((0.0, 0.0, z))])
        else:
            ring = []
            for i in range(segments):
                ang = (2.0 * math.pi * i) / segments
                ring.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), z)))
            rings.append(ring)

    for idx in range(len(rings) - 1):
        r0, r1 = rings[idx], rings[idx + 1]
        if len(r0) == 1 and len(r1) > 1:
            c = r0[0]
            for i in range(segments):
                bm.faces.new((c, r1[(i + 1) % segments], r1[i]))
        elif len(r0) > 1 and len(r1) == 1:
            c = r1[0]
            for i in range(segments):
                bm.faces.new((r0[i], r0[(i + 1) % segments], c))
        elif len(r0) > 1 and len(r1) > 1:
            for i in range(segments):
                ni = (i + 1) % segments
                bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    col.objects.link(obj)
    if subsurf:
        sr.add_subsurf(obj, levels=1, render_levels=2)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)
    return obj


def add_bar_handle(
    name_prefix: str,
    center: tuple[float, float, float],
    length: float,
    orientation: str,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    standoff: float = 0.024,
) -> None:
    cx, cy, cz = center
    bar_r = 0.0065
    post_r = 0.0045
    post_offset = length * 0.38

    if orientation == "V":
        add_box(
            f"{name_prefix}_Bar",
            (cx, cy - standoff, cz),
            (bar_r * 1.9, bar_r * 1.6, length),
            col,
            mat,
            bevel_width=0.002,
        )
        for s_idx, dz in enumerate((-post_offset, post_offset)):
            add_cylinder(
                f"{name_prefix}_Post_{s_idx}",
                (cx, cy - standoff * 0.5, cz + dz),
                radius=post_r,
                depth=standoff,
                col=col,
                mat=mat,
                rotation=(math.radians(90), 0.0, 0.0),
                bevel_width=0.0008,
            )
    else:
        add_box(
            f"{name_prefix}_Bar",
            (cx, cy - standoff, cz),
            (length, bar_r * 1.6, bar_r * 1.9),
            col,
            mat,
            bevel_width=0.002,
        )
        for s_idx, dx in enumerate((-post_offset, post_offset)):
            add_cylinder(
                f"{name_prefix}_Post_{s_idx}",
                (cx + dx, cy - standoff * 0.5, cz),
                radius=post_r,
                depth=standoff,
                col=col,
                mat=mat,
                rotation=(math.radians(90), 0.0, 0.0),
                bevel_width=0.0008,
            )


def add_shaker_door(
    name_prefix: str,
    x_min: float,
    x_max: float,
    z_min: float,
    z_max: float,
    y_front: float,
    thickness: float,
    col: bpy.types.Collection,
    mat_door: bpy.types.Material,
    frame_w: float = 0.042,
    recess: float = 0.006,
) -> None:
    w = x_max - x_min
    h = z_max - z_min
    cx = (x_min + x_max) * 0.5
    cz = (z_min + z_max) * 0.5
    cy_back = y_front + thickness * 0.5

    inner_t = thickness - recess
    add_box(
        f"{name_prefix}_Panel",
        (cx, y_front + recess + inner_t * 0.5, cz),
        (w - frame_w * 1.7, inner_t, h - frame_w * 1.7),
        col,
        mat_door,
        bevel_width=0.0012,
    )
    add_box(
        f"{name_prefix}_Stile_L",
        (x_min + frame_w * 0.5, cy_back, cz),
        (frame_w, thickness, h),
        col,
        mat_door,
        bevel_width=0.002,
    )
    add_box(
        f"{name_prefix}_Stile_R",
        (x_max - frame_w * 0.5, cy_back, cz),
        (frame_w, thickness, h),
        col,
        mat_door,
        bevel_width=0.002,
    )
    inner_w = w - 2.0 * frame_w + 0.002
    add_box(
        f"{name_prefix}_Rail_Top",
        (cx, cy_back, z_max - frame_w * 0.5),
        (inner_w, thickness, frame_w),
        col,
        mat_door,
        bevel_width=0.002,
    )
    add_box(
        f"{name_prefix}_Rail_Bot",
        (cx, cy_back, z_min + frame_w * 0.5),
        (inner_w, thickness, frame_w),
        col,
        mat_door,
        bevel_width=0.002,
    )


def render_kitchen_asset(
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
