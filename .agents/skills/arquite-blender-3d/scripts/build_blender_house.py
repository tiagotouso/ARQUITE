import bpy
import json
import math
import os
import sys
from pathlib import Path

# Integração oficial com a biblioteca centralizada de objetos 3D (arquite-biblioteca-objetos)
_ASSET_LIB_SCRIPTS = Path(__file__).resolve().parents[2] / "arquite-biblioteca-objetos" / "scripts"
if _ASSET_LIB_SCRIPTS.exists() and str(_ASSET_LIB_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_ASSET_LIB_SCRIPTS))
try:
    import asset_library
except Exception:
    asset_library = None


def get_script_args():
    argv = sys.argv
    if "--" in argv:
        return argv[argv.index("--") + 1 :]
    return []


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_collection(name, parent=None):
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def make_mat(name, rgba, roughness=0.5, metallic=0.0, transmission=0.0, emission=None):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if transmission > 0:
            if "Transmission Weight" in bsdf.inputs:
                bsdf.inputs["Transmission Weight"].default_value = transmission
            elif "Transmission" in bsdf.inputs:
                bsdf.inputs["Transmission"].default_value = transmission
            if "Alpha" in bsdf.inputs:
                bsdf.inputs["Alpha"].default_value = max(0.22, 1.0 - transmission * 0.72)
        if emission and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = 3.0
    mat.diffuse_color = rgba
    return mat


def make_wood_mat(name, col1, col2, scale_vec=(2.5, 14.0, 2.5), roughness=0.32, bump_str=0.22):
    """Procedural PBR Wood Shader with Wave rings, ColorRamp grain, and Bump normal."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness

    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale_vec

    wave = nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 3.2
    wave.inputs["Distortion"].default_value = 4.5
    wave.inputs["Detail"].default_value = 6.0
    wave.inputs["Detail Scale"].default_value = 2.0

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = col1
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = col2

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.012

    links.new(tc.outputs["Object"], mp.inputs["Vector"])
    links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(wave.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mat.diffuse_color = col1
    return mat


def make_tile_mat(name, col1, col2, mortar_col, scale=2.5, mortar_size=0.012, roughness=0.14, bump_str=0.25):
    """Procedural PBR Tile / Porcelain / Pool Mosaic Shader with real grout lines and specular reflection."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness

    tc = nodes.new("ShaderNodeTexCoord")
    brick = nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.squash = 1.0
    brick.inputs["Color1"].default_value = col1
    brick.inputs["Color2"].default_value = col2
    brick.inputs["Mortar"].default_value = mortar_col
    brick.inputs["Scale"].default_value = scale
    brick.inputs["Mortar Size"].default_value = mortar_size
    brick.inputs["Mortar Smooth"].default_value = 0.15
    brick.inputs["Bias"].default_value = 0.0
    brick.inputs["Brick Width"].default_value = 0.8
    brick.inputs["Row Height"].default_value = 0.8

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.008

    links.new(tc.outputs["Object"], brick.inputs["Vector"])
    links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(brick.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mat.diffuse_color = col1
    return mat


def make_grass_mat(name):
    """Procedural PBR Natural Grass Shader with multi-scale emerald/olive variation and blade bump."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.78

    tc = nodes.new("ShaderNodeTexCoord")
    noise_macro = nodes.new("ShaderNodeTexNoise")
    noise_macro.inputs["Scale"].default_value = 2.8
    noise_macro.inputs["Detail"].default_value = 6.0
    noise_macro.inputs["Roughness"].default_value = 0.65

    noise_micro = nodes.new("ShaderNodeTexNoise")
    noise_micro.inputs["Scale"].default_value = 35.0
    noise_micro.inputs["Detail"].default_value = 12.0
    noise_micro.inputs["Roughness"].default_value = 0.85

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.16, 0.38, 0.10, 1.0)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.34, 0.56, 0.19, 1.0)

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.025

    links.new(tc.outputs["Object"], noise_macro.inputs["Vector"])
    links.new(tc.outputs["Object"], noise_micro.inputs["Vector"])
    links.new(noise_macro.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(noise_micro.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mat.diffuse_color = (0.24, 0.48, 0.16, 1.0)
    return mat


def make_fabric_mat(name, col1, col2, scale=45.0, roughness=0.82, bump_str=0.25):
    """Procedural PBR Woven Fabric / Rug Shader with micro-bump and fabric sheen."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.45

    tc = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.7

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = col1
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = col2

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.008

    links.new(tc.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mat.diffuse_color = col1
    return mat


def make_stucco_mat(name, col1, col2, scale=18.0, roughness=0.55, bump_str=0.14):
    """Procedural PBR Stucco / Travertine Stone Shader."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness

    tc = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.65

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = col1
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = col2

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.006

    links.new(tc.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mat.diffuse_color = col1
    return mat


def make_eco_brick_mat(name, col1=(0.64, 0.34, 0.21, 1.0), col2=(0.50, 0.25, 0.15, 1.0), mortar_col=(0.30, 0.20, 0.14, 1.0), roughness=0.72, bump_str=0.45):
    """Procedural PBR Ecological Modular Soil-Cement Brick (Tijolo Ecologico) Shader.
    Uses world/object (X + Y, Z) projection so horizontal brick courses align cleanly on both X and Y walls.
    """
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness

    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    comb = nodes.new("ShaderNodeCombineXYZ")

    brick = nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.offset_frequency = 2
    brick.squash = 1.0
    brick.inputs["Color1"].default_value = col1
    brick.inputs["Color2"].default_value = col2
    brick.inputs["Mortar"].default_value = mortar_col
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.006
    brick.inputs["Mortar Smooth"].default_value = 0.20
    brick.inputs["Bias"].default_value = 0.0
    brick.inputs["Brick Width"].default_value = 0.25
    brick.inputs["Row Height"].default_value = 0.075

    # Subtle earthy grain noise mixed into bump for pressed soil-cement realism
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 42.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.7

    bump_brick = nodes.new("ShaderNodeBump")
    bump_brick.inputs["Strength"].default_value = bump_str
    bump_brick.inputs["Distance"].default_value = 0.012

    bump_grain = nodes.new("ShaderNodeBump")
    bump_grain.inputs["Strength"].default_value = 0.14
    bump_grain.inputs["Distance"].default_value = 0.004

    links.new(tc.outputs["Object"], sep.inputs["Vector"])
    links.new(sep.outputs["X"], add_xy.inputs[0])
    links.new(sep.outputs["Y"], add_xy.inputs[1])
    links.new(add_xy.outputs["Value"], comb.inputs["X"])
    links.new(sep.outputs["Z"], comb.inputs["Y"])
    links.new(comb.outputs["Vector"], brick.inputs["Vector"])
    links.new(tc.outputs["Object"], noise.inputs["Vector"])

    links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(brick.outputs["Fac"], bump_brick.inputs["Height"])
    links.new(noise.outputs["Fac"], bump_grain.inputs["Height"])
    links.new(bump_grain.outputs["Normal"], bump_brick.inputs["Normal"])
    links.new(bump_brick.outputs["Normal"], bsdf.inputs["Normal"])

    mat.diffuse_color = col1
    return mat


def make_water_mat(name):
    """Procedural Rippling Pool Water Shader."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.22, 0.82, 0.92, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.03
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.82
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = 0.82
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.333

    tc = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 7.5
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.45

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.16
    bump.inputs["Distance"].default_value = 0.015

    links.new(tc.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mat.diffuse_color = (0.22, 0.82, 0.92, 0.6)
    return mat


def add_box(name, x1, y1, z1, x2, y2, z2, mat, col, bevel=0.0):
    w = max(0.005, x2 - x1)
    d = max(0.005, y2 - y1)
    h = max(0.005, z2 - z1)
    cx = (x1 + x2) / 2.0
    cy = (y1 + y2) / 2.0
    cz = (z1 + z2) / 2.0
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (w, d, h)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0.0:
        mod = obj.modifiers.new(name="Bevel", type="BEVEL")
        mod.width = bevel
        mod.segments = 3
        bpy.ops.object.shade_smooth()
    if mat:
        if obj.data.materials:
            obj.data.materials[0] = mat
        else:
            obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_cylinder(name, cx, cy, z1, z2, radius, mat, col, vertices=28):
    h = max(0.005, z2 - z1)
    cz = (z1 + z2) / 2.0
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=h, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.shade_smooth()
    if mat:
        obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_sphere(name, cx, cy, cz, rx, ry, rz, mat, col):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (rx, ry, rz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth()
    if mat:
        obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def build_house_3d(spec_path, out_blend):
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    clear_scene()

    col_lot = make_collection("01_Terreno_e_Muros")
    col_arch = make_collection("02_Paredes_e_Pisos")
    col_open = make_collection("03_Portas_e_Janelas")
    col_furn = make_collection("04_Mobilia_Interna")
    col_gard = make_collection("05_Jardim_e_Area_Relaxante")
    col_roof = make_collection("07_Cobertura")

    # Procedural PBR Humanized Materials Library
    is_eco_brick = spec.get("wall_material") == "tijolo_ecologico"
    wall_ext_mat = (
        make_eco_brick_mat("Parede_Tijolo_Ecologico", (0.64, 0.35, 0.21, 1.0), (0.52, 0.26, 0.15, 1.0), (0.30, 0.19, 0.13, 1.0), roughness=0.70, bump_str=0.48)
        if is_eco_brick
        else make_stucco_mat("Parede_Reboco_Acetinado", (0.95, 0.93, 0.89, 1.0), (0.91, 0.88, 0.83, 1.0), scale=24.0, roughness=0.52, bump_str=0.10)
    )
    wall_perim_mat = (
        make_eco_brick_mat("Muro_Tijolo_Ecologico", (0.58, 0.31, 0.19, 1.0), (0.46, 0.23, 0.14, 1.0), (0.28, 0.18, 0.12, 1.0), roughness=0.76, bump_str=0.50)
        if is_eco_brick
        else make_stucco_mat("Muro_Textura_Areia", (0.85, 0.82, 0.76, 1.0), (0.78, 0.74, 0.68, 1.0), scale=18.0, roughness=0.70, bump_str=0.22)
    )

    mats = {
        "grass": make_grass_mat("Grama_Natural_PBR"),
        "soil": make_stucco_mat("Canteiro_Terra", (0.22, 0.16, 0.11, 1.0), (0.30, 0.22, 0.15, 1.0), scale=22.0, roughness=0.9, bump_str=0.35),
        "stone": make_stucco_mat("Pedra_Travertino_Atermica", (0.88, 0.84, 0.76, 1.0), (0.80, 0.75, 0.67, 1.0), scale=10.0, roughness=0.45, bump_str=0.22),
        "gravel": make_stucco_mat("Brita_Jardim", (0.72, 0.70, 0.66, 1.0), (0.58, 0.56, 0.52, 1.0), scale=45.0, roughness=0.85, bump_str=0.45),
        "wall_ext": wall_ext_mat,
        "wall_perim": wall_perim_mat,
        "porcelanato_bege": make_tile_mat("Porcelanato_Bege_Polido", (0.90, 0.86, 0.79, 1.0), (0.86, 0.82, 0.74, 1.0), (0.72, 0.68, 0.62, 1.0), scale=1.25, mortar_size=0.010, roughness=0.14, bump_str=0.18),
        "porcelanato_claro": make_tile_mat("Porcelanato_Marmore_Cozinha", (0.94, 0.93, 0.90, 1.0), (0.89, 0.88, 0.85, 1.0), (0.75, 0.74, 0.71, 1.0), scale=1.4, mortar_size=0.010, roughness=0.12, bump_str=0.18),
        "ceramica_clara": make_tile_mat("Ceramica_Banheiro_Branca", (0.88, 0.92, 0.94, 1.0), (0.83, 0.88, 0.90, 1.0), (0.68, 0.73, 0.76, 1.0), scale=2.0, mortar_size=0.014, roughness=0.16, bump_str=0.22),
        "pool_tiles": make_tile_mat("Pastilha_Piscina_Turquesa", (0.09, 0.62, 0.76, 1.0), (0.14, 0.72, 0.85, 1.0), (0.75, 0.92, 0.96, 1.0), scale=12.0, mortar_size=0.025, roughness=0.08, bump_str=0.25),
        "madeira_clara": make_wood_mat("Piso_Carvalho_Natural", (0.72, 0.50, 0.31, 1.0), (0.58, 0.38, 0.22, 1.0), scale_vec=(1.8, 12.0, 2.0), roughness=0.26, bump_str=0.20),
        "piso_garagem": make_tile_mat("Piso_Intertravado_Garagem", (0.74, 0.72, 0.68, 1.0), (0.68, 0.66, 0.62, 1.0), (0.52, 0.50, 0.46, 1.0), scale=1.8, mortar_size=0.016, roughness=0.55, bump_str=0.28),
        "wood_dark": make_wood_mat("Madeira_Freijo_Nogueira", (0.44, 0.27, 0.14, 1.0), (0.30, 0.18, 0.09, 1.0), scale_vec=(2.5, 10.0, 2.5), roughness=0.30, bump_str=0.22),
        "wood_deck": make_wood_mat("Madeira_Deck_Cumaru", (0.62, 0.36, 0.17, 1.0), (0.46, 0.25, 0.11, 1.0), scale_vec=(1.5, 14.0, 1.5), roughness=0.36, bump_str=0.26),
        "door_wood": make_wood_mat("Madeira_Porta_Tauari", (0.56, 0.36, 0.20, 1.0), (0.44, 0.27, 0.14, 1.0), scale_vec=(3.0, 3.0, 12.0), roughness=0.28, bump_str=0.18),
        "frame_metal": make_mat("Esquadria_Aluminio_Preto", (0.12, 0.13, 0.14, 1.0), roughness=0.25, metallic=0.8),
        "glass": make_mat("Vidro_Temperado", (0.82, 0.93, 0.97, 0.28), roughness=0.03, transmission=0.90),
        "fabric_beige": make_fabric_mat("Linho_Bege_Estofado", (0.82, 0.76, 0.68, 1.0), (0.74, 0.67, 0.58, 1.0), scale=55.0, roughness=0.80, bump_str=0.24),
        "fabric_blue": make_fabric_mat("Tecido_Azul_Petroleo", (0.28, 0.46, 0.56, 1.0), (0.22, 0.38, 0.48, 1.0), scale=50.0, roughness=0.78, bump_str=0.22),
        "fabric_sage": make_fabric_mat("Tecido_Verde_Oliva", (0.42, 0.56, 0.44, 1.0), (0.34, 0.48, 0.36, 1.0), scale=50.0, roughness=0.78, bump_str=0.22),
        "white_sheet": make_fabric_mat("Algodao_Egipcio_Branco", (0.96, 0.95, 0.93, 1.0), (0.90, 0.88, 0.85, 1.0), scale=65.0, roughness=0.75, bump_str=0.16),
        "rug_mat": make_fabric_mat("Tapete_Boucle_Trama", (0.78, 0.72, 0.64, 1.0), (0.66, 0.59, 0.50, 1.0), scale=28.0, roughness=0.88, bump_str=0.38),
        "ceramic_white": make_mat("Louca_Sanitaria_Branca", (0.98, 0.98, 0.99, 1.0), roughness=0.08),
        "chrome": make_mat("Metais_Inox_Escovado", (0.84, 0.86, 0.88, 1.0), roughness=0.16, metallic=0.92),
        "counter_stone": make_stucco_mat("Bancada_Quartzo_Marmore", (0.88, 0.86, 0.82, 1.0), (0.76, 0.73, 0.68, 1.0), scale=8.0, roughness=0.14, bump_str=0.08),
        "threshold_stone": make_stucco_mat("Soleira_Granito_Polido", (0.74, 0.71, 0.66, 1.0), (0.60, 0.57, 0.52, 1.0), scale=14.0, roughness=0.18, bump_str=0.08),
        "closet_wood": make_wood_mat("Marcenaria_Closet_Linho", (0.86, 0.82, 0.76, 1.0), (0.78, 0.73, 0.66, 1.0), scale_vec=(2.5, 10.0, 2.5), roughness=0.35, bump_str=0.14),
        "wardrobe_door": make_wood_mat("Marcenaria_Porta_GuardaRoupa", (0.82, 0.77, 0.70, 1.0), (0.72, 0.66, 0.58, 1.0), scale_vec=(2.5, 10.0, 2.5), roughness=0.32, bump_str=0.16),
        "tv_black": make_mat("Tela_OLED_Preta", (0.03, 0.03, 0.04, 1.0), roughness=0.08, metallic=0.2),
        "water": make_water_mat("Agua_Piscina_Ondulada"),
        "foliage_1": make_stucco_mat("Folhagem_Copa_Verde", (0.18, 0.42, 0.12, 1.0), (0.30, 0.56, 0.18, 1.0), scale=16.0, roughness=0.75, bump_str=0.45),
        "foliage_2": make_stucco_mat("Folhagem_Tropical_Viva", (0.28, 0.54, 0.16, 1.0), (0.42, 0.68, 0.24, 1.0), scale=20.0, roughness=0.72, bump_str=0.45),
        "foliage_yellow": make_stucco_mat("Florada_Ipe_Amarelo", (0.96, 0.76, 0.12, 1.0), (0.88, 0.60, 0.06, 1.0), scale=18.0, roughness=0.60, bump_str=0.45),
        "car_paint": make_mat("Pintura_Automotiva_Metalica", (0.16, 0.27, 0.38, 1.0), roughness=0.14, metallic=0.75),
        "tire": make_mat("Pneu_Borracha", (0.08, 0.08, 0.09, 1.0), roughness=0.85),
        "fire": make_mat("Chama_Lareira_Ecologica", (0.99, 0.52, 0.12, 1.0), roughness=0.2, emission=(0.99, 0.52, 0.12, 1.0)),
        "art_gold": make_mat("Quadro_Arte_Terracota", (0.76, 0.48, 0.30, 1.0), roughness=0.45),
    }

    lot_w = spec["lot"]["width"]
    lot_l = spec["lot"]["length"]

    # 1. Extended Green Environment Ground + Base Ground & Lawn (Strict Z layering to avoid Z-fighting)
    add_box("Entorno_Chao_Verde", -180.0, -180.0, -0.12, lot_w + 180.0, lot_l + 180.0, -0.02, mats["grass"], col_lot)
    add_box("Terreno_Base", -2.0, -2.0, -0.10, lot_w + 2.0, lot_l + 2.0, 0.00, mats["stone"], col_lot)
    add_box("Gramado_Geral", 0.15, 0.15, 0.00, lot_w - 0.15, lot_l - 0.15, 0.02, mats["grass"], col_lot)
    hb = spec.get("house_bounds", {})
    if hb.get("x_max", lot_w) < lot_w - 0.30:
        add_box("Corredor_Brita_Dir", hb["x_max"], hb["y_min"], 0.02, lot_w - 0.15, hb["y_max"], 0.035, mats["gravel"], col_lot)

    # 2. Room Floor Slabs
    Z_FLOOR = 0.06
    Z_WALL_TOP = 2.96
    for rm in spec.get("rooms", []):
        ftype = rm.get("floor_type", "porcelanato_bege")
        if ftype == "grama":
            continue
        z_top = Z_FLOOR if rm.get("is_indoor", True) else 0.042
        add_box(f"Piso_{rm['id']}", rm["x1"], rm["y1"], 0.01, rm["x2"], rm["y2"], z_top, mats.get(ftype, mats["porcelanato_bege"]), col_arch)

    # Stepping stones pathway with subtle bevel (dynamic by project layout)
    room_ids = {r["id"] for r in spec.get("rooms", [])}
    if "jardim_lateral" in room_ids and lot_l <= 20.5:
        for idx, sy in enumerate([1.20, 2.00, 2.80, 3.60, 4.40, 5.40, 6.30, 7.20, 8.10, 9.00, 9.90, 10.80, 11.70, 12.60, 13.50, 14.40]):
            add_box(f"Pisada_Jardim_{idx}", 1.65, sy, 0.02, 2.20, sy + 0.45, 0.05, mats["stone"], col_gard, bevel=0.01)
    elif "corredor_acesso" in room_ids:
        corr = next(r for r in spec["rooms"] if r["id"] == "corredor_acesso")
        sy = corr["y1"] + 0.35
        idx = 0
        while sy < corr["y2"] - 0.45:
            add_box(f"Pisada_Corredor_{idx}", corr["x1"] + 0.18, sy, 0.02, corr["x2"] - 0.18, sy + 0.48, 0.05, mats["stone"], col_gard, bevel=0.01)
            sy += 0.72
            idx += 1
        # Pisadas de acesso pedestre na frente da Sala de Estar
        for f_i, sy_f in enumerate([0.45, 1.15, 1.85, 2.55]):
            add_box(f"Pisada_Social_{f_i}", lot_w - 1.15, sy_f, 0.02, lot_w - 0.35, sy_f + 0.48, 0.05, mats["stone"], col_gard, bevel=0.01)

    # 3. Build 3D Walls with Real Cutouts for Doors, Windows, and Openings
    walls_h = {w["id"]: w for w in spec.get("walls_h", [])}
    walls_v = {w["id"]: w for w in spec.get("walls_v", [])}

    openings_by_wall = {wid: [] for wid in list(walls_h.keys()) + list(walls_v.keys())}
    for d in spec.get("doors", []):
        p1, p2 = d["pos"], round(d["pos"] + d["width"], 4)
        z1, z2 = Z_FLOOR, Z_FLOOR + d.get("height", 2.10)
        openings_by_wall[d["wall_id"]].append({"pos": p1, "end": p2, "z1": z1, "z2": z2, "kind": "door", "data": d})
        if d["wall_type"] == "h":
            wh = walls_h[d["wall_id"]]
            for wvid, wv in walls_v.items():
                if wv["x"] + wv["t"] > p1 + 1e-4 and wv["x"] < p2 - 1e-4 and wv["y1"] < wh["y"] + wh["t"] + 0.02 and wv["y2"] > wh["y"] - 0.02:
                    openings_by_wall[wvid].append({"pos": max(wv["y1"], wh["y"] - 0.01), "end": min(wv["y2"], round(wh["y"] + wh["t"] + 0.01, 4)), "z1": z1, "z2": z2, "kind": "trim", "data": d})
        else:
            wv = walls_v[d["wall_id"]]
            for whid, wh in walls_h.items():
                if wh["y"] + wh["t"] > p1 + 1e-4 and wh["y"] < p2 - 1e-4 and wh["x1"] < wv["x"] + wv["t"] + 0.02 and wh["x2"] > wv["x"] - 0.02:
                    openings_by_wall[whid].append({"pos": max(wh["x1"], wv["x"] - 0.01), "end": min(wh["x2"], round(wv["x"] + wv["t"] + 0.01, 4)), "z1": z1, "z2": z2, "kind": "trim", "data": d})
    for win in spec.get("windows", []):
        p1, p2 = win["pos"], round(win["pos"] + win["width"], 4)
        z1 = Z_FLOOR + win.get("sill", 0.90)
        z2 = z1 + win.get("height", 1.20)
        openings_by_wall[win["wall_id"]].append({"pos": p1, "end": p2, "z1": z1, "z2": z2, "kind": "window", "data": win})
        if win["wall_type"] == "h":
            wh = walls_h[win["wall_id"]]
            for wvid, wv in walls_v.items():
                if wv["x"] + wv["t"] > p1 + 1e-4 and wv["x"] < p2 - 1e-4 and wv["y1"] < wh["y"] + wh["t"] + 0.02 and wv["y2"] > wh["y"] - 0.02:
                    openings_by_wall[wvid].append({"pos": max(wv["y1"], wh["y"] - 0.01), "end": min(wv["y2"], round(wh["y"] + wh["t"] + 0.01, 4)), "z1": z1, "z2": z2, "kind": "trim", "data": win})
        else:
            wv = walls_v[win["wall_id"]]
            for whid, wh in walls_h.items():
                if wh["y"] + wh["t"] > p1 + 1e-4 and wh["y"] < p2 - 1e-4 and wh["x1"] < wv["x"] + wv["t"] + 0.02 and wh["x2"] > wv["x"] - 0.02:
                    openings_by_wall[whid].append({"pos": max(wh["x1"], wv["x"] - 0.01), "end": min(wh["x2"], round(wv["x"] + wv["t"] + 0.01, 4)), "z1": z1, "z2": z2, "kind": "trim", "data": win})
    for op in spec.get("openings", []):
        p1, p2 = op["pos"], round(op["pos"] + op["width"], 4)
        z1, z2 = Z_FLOOR, Z_FLOOR + op.get("height", 2.10)
        openings_by_wall[op["wall_id"]].append({"pos": p1, "end": p2, "z1": z1, "z2": z2, "kind": "opening", "data": op})
        if op["wall_type"] == "h":
            wh = walls_h[op["wall_id"]]
            for wvid, wv in walls_v.items():
                if wv["x"] + wv["t"] > p1 + 1e-4 and wv["x"] < p2 - 1e-4 and wv["y1"] < wh["y"] + wh["t"] + 0.02 and wv["y2"] > wh["y"] - 0.02:
                    openings_by_wall[wvid].append({"pos": max(wv["y1"], wh["y"] - 0.01), "end": min(wv["y2"], round(wh["y"] + wh["t"] + 0.01, 4)), "z1": z1, "z2": z2, "kind": "trim", "data": op})
        else:
            wv = walls_v[op["wall_id"]]
            for whid, wh in walls_h.items():
                if wh["y"] + wh["t"] > p1 + 1e-4 and wh["y"] < p2 - 1e-4 and wh["x1"] < wv["x"] + wv["t"] + 0.02 and wh["x2"] > wv["x"] - 0.02:
                    openings_by_wall[whid].append({"pos": max(wh["x1"], wv["x"] - 0.01), "end": min(wh["x2"], round(wv["x"] + wv["t"] + 0.01, 4)), "z1": z1, "z2": z2, "kind": "trim", "data": op})

    # Horizontal walls + wooden baseboards
    for wid, wh in walls_h.items():
        y1, y2 = wh["y"], wh["y"] + wh["t"]
        is_perim = wh.get("is_perimeter", False)
        z_bot = 0.02 if is_perim else Z_FLOOR
        z_top = 2.20 if is_perim else Z_WALL_TOP
        wmat = mats["wall_perim"] if is_perim else mats["wall_ext"]
        tcol = col_lot if is_perim else col_arch

        ops = sorted(openings_by_wall[wid], key=lambda o: o["pos"])
        curr = wh["x1"]
        for idx, op in enumerate(ops):
            if op["pos"] > curr + 1e-3:
                add_box(f"{wid}_seg_{idx}", curr, y1, z_bot, op["pos"], y2, z_top, wmat, tcol)
                if not is_perim:
                    add_box(f"{wid}_base_{idx}", curr, y1 - 0.01, z_bot, op["pos"], y2 + 0.01, z_bot + 0.07, mats["door_wood"], tcol)
            if op["z1"] > z_bot + 1e-3:
                add_box(f"{wid}_sill_{idx}", op["pos"], y1, z_bot, op["end"], y2, op["z1"], wmat, tcol)
            if op["z2"] < z_top - 1e-3:
                add_box(f"{wid}_lintel_{idx}", op["pos"], y1, op["z2"], op["end"], y2, z_top, wmat, tcol)
            curr = op["end"]
        if curr < wh["x2"] - 1e-3:
            add_box(f"{wid}_end", curr, y1, z_bot, wh["x2"], y2, z_top, wmat, tcol)
            if not is_perim:
                add_box(f"{wid}_base_end", curr, y1 - 0.01, z_bot, wh["x2"], y2 + 0.01, z_bot + 0.07, mats["door_wood"], tcol)

    # Vertical walls + wooden baseboards
    for wid, wv in walls_v.items():
        x1, x2 = wv["x"], wv["x"] + wv["t"]
        is_perim = wv.get("is_perimeter", False)
        z_bot = 0.02 if is_perim else Z_FLOOR
        z_top = 2.20 if is_perim else Z_WALL_TOP
        wmat = mats["wall_perim"] if is_perim else mats["wall_ext"]
        tcol = col_lot if is_perim else col_arch

        ops = sorted(openings_by_wall[wid], key=lambda o: o["pos"])
        curr = wv["y1"]
        for idx, op in enumerate(ops):
            if op["pos"] > curr + 1e-3:
                add_box(f"{wid}_seg_{idx}", x1, curr, z_bot, x2, op["pos"], z_top, wmat, tcol)
                if not is_perim:
                    add_box(f"{wid}_base_{idx}", x1 - 0.01, curr, z_bot, x2 + 0.01, op["pos"], z_bot + 0.07, mats["door_wood"], tcol)
            if op["z1"] > z_bot + 1e-3:
                add_box(f"{wid}_sill_{idx}", x1, op["pos"], z_bot, x2, op["end"], op["z1"], wmat, tcol)
            if op["z2"] < z_top - 1e-3:
                add_box(f"{wid}_lintel_{idx}", x1, op["pos"], op["z2"], x2, op["end"], z_top, wmat, tcol)
            curr = op["end"]
        if curr < wv["y2"] - 1e-3:
            add_box(f"{wid}_end", x1, curr, z_bot, x2, wv["y2"], z_top, wmat, tcol)
            if not is_perim:
                add_box(f"{wid}_base_end", x1 - 0.01, curr, z_bot, x2 + 0.01, wv["y2"], z_bot + 0.07, mats["door_wood"], tcol)

    # 4. Build 3D Windows & Doors inside the Wall Openings
    for win in spec.get("windows", []):
        z1 = Z_FLOOR + win.get("sill", 0.90)
        z2 = z1 + win.get("height", 1.20)
        ft = 0.04
        if win["wall_type"] == "h":
            wh = walls_h[win["wall_id"]]
            x1, x2 = win["pos"], win["pos"] + win["width"]
            ym = wh["y"] + wh["t"] / 2.0
            add_box(f"{win['id']}_top", x1, ym - 0.04, z2 - ft, x2, ym + 0.04, z2, mats["frame_metal"], col_open)
            add_box(f"{win['id']}_bot", x1, ym - 0.04, z1, x2, ym + 0.04, z1 + ft, mats["frame_metal"], col_open)
            add_box(f"{win['id']}_l", x1, ym - 0.04, z1, x1 + ft, ym + 0.04, z2, mats["frame_metal"], col_open)
            add_box(f"{win['id']}_r", x2 - ft, ym - 0.04, z1, x2, ym + 0.04, z2, mats["frame_metal"], col_open)
            add_box(f"{win['id']}_mid", (x1 + x2) / 2 - 0.02, ym - 0.03, z1, (x1 + x2) / 2 + 0.02, ym + 0.03, z2, mats["frame_metal"], col_open)
            add_box(f"{win['id']}_glass", x1 + ft, ym - 0.01, z1 + ft, x2 - ft, ym + 0.01, z2 - ft, mats["glass"], col_open)
        else:
            wv = walls_v[win["wall_id"]]
            y1, y2 = win["pos"], win["pos"] + win["width"]
            xm = wv["x"] + wv["t"] / 2.0
            add_box(f"{win['id']}_top", xm - 0.04, y1, z2 - ft, xm + 0.04, y2, z2, mats["frame_metal"], col_open)
            add_box(f"{win['id']}_bot", xm - 0.04, y1, z1, xm + 0.04, y2, z1 + ft, mats["frame_metal"], col_open)
            add_box(f"{win['id']}_l", xm - 0.04, y1, z1, xm + 0.04, y1 + ft, z2, mats["frame_metal"], col_open)
            add_box(f"{win['id']}_r", xm - 0.04, y2 - ft, z1, xm + 0.04, y2, z2, mats["frame_metal"], col_open)
            add_box(f"{win['id']}_mid", xm - 0.03, (y1 + y2) / 2 - 0.02, z1, xm + 0.03, (y1 + y2) / 2 + 0.02, z2, mats["frame_metal"], col_open)
            add_box(f"{win['id']}_glass", xm - 0.01, y1 + ft, z1 + ft, xm + 0.01, y2 - ft, z2 - ft, mats["glass"], col_open)

    for d in spec.get("doors", []):
        z1 = Z_FLOOR
        z2 = Z_FLOOR + d.get("height", 2.10)
        r = d["width"]
        has_threshold = d.get("has_threshold", True)
        is_wet_or_ext = any(k in str(d.get("id", "")).lower() + " " + str(d.get("room", "")).lower() for k in ("banh", "lavab", "main", "entrada", "ext", "quintal", "servico", "lavand", "varanda"))
        th_top = z1 + (0.012 if is_wet_or_ext else 0.008)
        if d["wall_type"] == "h":
            wh = walls_h[d["wall_id"]]
            x1, x2 = d["pos"], d["pos"] + r
            y_lo, y_hi = wh["y"], wh["y"] + wh["t"]
            if has_threshold:
                add_box(f"{d['id']}_threshold", x1, y_lo - 0.015, 0.01, x2, y_hi + 0.015, th_top, mats["threshold_stone"], col_open, bevel=0.003)
            add_box(f"{d['id']}_jamb_l", x1, y_lo - 0.01, z1, x1 + 0.035, y_hi + 0.01, z2, mats["door_wood"], col_open)
            add_box(f"{d['id']}_jamb_r", x2 - 0.035, y_lo - 0.01, z1, x2, y_hi + 0.01, z2, mats["door_wood"], col_open)
            add_box(f"{d['id']}_jamb_t", x1, y_lo - 0.01, z2 - 0.035, x2, y_hi + 0.01, z2, mats["door_wood"], col_open)
            hx = x1 + 0.035 if d["hinge"] == "left" else x2 - 0.08
            hy = y_hi if d["swing"] == "+y" else y_lo - r * 0.85
            add_box(f"{d['id']}_leaf", hx, hy, th_top + 0.005, hx + 0.045, hy + r * 0.85, z2 - 0.035, mats["door_wood"], col_open, bevel=0.004)
        else:
            wv = walls_v[d["wall_id"]]
            y1, y2 = d["pos"], d["pos"] + r
            x_lo, x_hi = wv["x"], wv["x"] + wv["t"]
            if has_threshold:
                add_box(f"{d['id']}_threshold", x_lo - 0.015, y1, 0.01, x_hi + 0.015, y2, th_top, mats["threshold_stone"], col_open, bevel=0.003)
            add_box(f"{d['id']}_jamb_b", x_lo - 0.01, y1, z1, x_hi + 0.01, y1 + 0.035, z2, mats["door_wood"], col_open)
            add_box(f"{d['id']}_jamb_t", x_lo - 0.01, y2 - 0.035, z1, x_hi + 0.01, y2, z2, mats["door_wood"], col_open)
            add_box(f"{d['id']}_jamb_top", x_lo - 0.01, y1, z2 - 0.035, x_hi + 0.01, y2, z2, mats["door_wood"], col_open)
            hy = y1 + 0.035 if d["hinge"] == "bottom" else y2 - 0.08
            hx = x_hi if d["swing"] == "+x" else x_lo - r * 0.85
            add_box(f"{d['id']}_leaf", hx, hy, th_top + 0.005, hx + r * 0.85, hy + 0.045, z2 - 0.035, mats["door_wood"], col_open, bevel=0.004)

    # Flush stone transition thresholds for open wall pass-throughs (openings)
    for op in spec.get("openings", []):
        if not op.get("has_threshold", True):
            continue
        if op["wall_type"] == "h":
            wh = walls_h[op["wall_id"]]
            add_box(f"{op['id']}_threshold", op["pos"], wh["y"] - 0.01, 0.01, op["pos"] + op["width"], wh["y"] + wh["t"] + 0.01, Z_FLOOR + 0.004, mats["threshold_stone"], col_open, bevel=0.002)
        else:
            wv = walls_v[op["wall_id"]]
            add_box(f"{op['id']}_threshold", wv["x"] - 0.01, op["pos"], 0.01, wv["x"] + wv["t"] + 0.01, op["pos"] + op["width"], Z_FLOOR + 0.004, mats["threshold_stone"], col_open, bevel=0.002)

    # 5. Build 3D Indoor Furniture — Priorizando a Biblioteca Oficial `arquite-biblioteca-objetos` com Recolorização PBR
    rooms_by_id = {r["id"]: r for r in spec.get("rooms", [])}
    for item in spec.get("furniture", []):
        fid = item["id"]
        ftype = item["type"]
        x1, y1, x2, y2 = item["x1"], item["y1"], item["x2"], item["y2"]
        h = item.get("height", 0.75)
        facing = item.get("facing", "+x")
        z0 = item.get("z_base", Z_FLOOR)

        # Tenta reutilizar objeto pronto do inventário `arquite-biblioteca-objetos` e aplicar a cor desejada
        if asset_library is not None:
            lib_asset = asset_library.resolve_spec_item(item)
            if lib_asset is not None:
                placed = asset_library.import_and_place_asset(
                    blend_path=lib_asset["blend_path"],
                    target_collection=col_furn,
                    instance_name=fid,
                    bounds_xy=(x1, y1, x2, y2),
                    z_floor=z0,
                    facing=facing,
                    target_height=item.get("height"),
                    color=item.get("color"),
                    color_overrides=item.get("color_overrides"),
                    fit_mode=item.get("fit_mode", "fit_bounds"),
                    rotation_deg=item.get("rotation_deg"),
                )
                if placed:
                    print(f"[ASSET-LIB] {fid} <- {lib_asset['id']} (cor={item.get('color') or 'padrao'})")
                    continue
            elif item.get("asset_id") or item.get("library_slug"):
                req_id = item.get("asset_id") or item.get("library_slug")
                print(
                    f"[AVISO-INVENTARIO] '{req_id}' (item '{fid}') nao encontrado em arquite-biblioteca-objetos. "
                    "Solicite criacao via skill arquite-biblioteca-objetos; usando fallback procedural."
                )

        if ftype == "rug":
            rmat = mats["rug_mat"]
            hex_c = item.get("color", "")
            if isinstance(hex_c, str) and len(hex_c) == 7 and hex_c.startswith("#"):
                rc = tuple(int(hex_c[i:i+2], 16) / 255.0 for i in (1, 3, 5))
                rc2 = tuple(max(0.0, c * 0.78) for c in rc)
                rmat = make_fabric_mat(f"Tapete_{fid}", (*rc, 1.0), (*rc2, 1.0), scale=28.0)
            add_box(fid, x1, y1, z0 + 0.002, x2, y2, z0 + 0.014, rmat, col_furn, bevel=0.005)

        elif ftype in ("double_bed", "single_bed", "bed_double", "bed_single"):
            is_dbl = ftype in ("double_bed", "bed_double")
            add_box(f"{fid}_base", x1, y1, z0, x2, y2, z0 + 0.28, mats["wood_dark"], col_furn, bevel=0.012)
            add_box(f"{fid}_mattress", x1 + 0.03, y1 + 0.03, z0 + 0.28, x2 - 0.03, y2 - 0.03, z0 + 0.54, mats["white_sheet"], col_furn, bevel=0.025)
            bmat = mats["fabric_blue"] if is_dbl else mats["fabric_sage"]
            if facing == "-x":
                add_box(f"{fid}_headboard", x2 - 0.08, y1, z0, x2, y2, z0 + 1.15, mats["wood_dark"], col_furn, bevel=0.015)
                add_box(f"{fid}_duvet", x1 + 0.02, y1 + 0.02, z0 + 0.54, x1 + (x2 - x1) * 0.64, y2 - 0.02, z0 + 0.58, bmat, col_furn, bevel=0.02)
                if is_dbl:
                    add_box(f"{fid}_pil1", x2 - 0.42, y1 + 0.14, z0 + 0.54, x2 - 0.12, (y1 + y2) / 2 - 0.05, z0 + 0.68, mats["white_sheet"], col_furn, bevel=0.03)
                    add_box(f"{fid}_pil2", x2 - 0.42, (y1 + y2) / 2 + 0.05, z0 + 0.54, x2 - 0.12, y2 - 0.14, z0 + 0.68, mats["white_sheet"], col_furn, bevel=0.03)
            elif facing == "+y":
                add_box(f"{fid}_headboard", x1, y1, z0, x2, y1 + 0.08, z0 + 1.15, mats["wood_dark"], col_furn, bevel=0.015)
                add_box(f"{fid}_duvet", x1 + 0.02, y1 + (y2 - y1) * 0.36, z0 + 0.54, x2 - 0.02, y2 - 0.02, z0 + 0.58, bmat, col_furn, bevel=0.02)
                if is_dbl:
                    add_box(f"{fid}_pil1", x1 + 0.12, y1 + 0.12, z0 + 0.54, (x1 + x2) / 2 - 0.05, y1 + 0.42, z0 + 0.68, mats["white_sheet"], col_furn, bevel=0.03)
                    add_box(f"{fid}_pil2", (x1 + x2) / 2 + 0.05, y1 + 0.12, z0 + 0.54, x2 - 0.12, y1 + 0.42, z0 + 0.68, mats["white_sheet"], col_furn, bevel=0.03)
            elif facing == "-y":
                add_box(f"{fid}_headboard", x1, y2 - 0.08, z0, x2, y2, z0 + 1.15, mats["wood_dark"], col_furn, bevel=0.015)
                add_box(f"{fid}_duvet", x1 + 0.02, y1 + 0.02, z0 + 0.54, x2 - 0.02, y1 + (y2 - y1) * 0.64, z0 + 0.58, bmat, col_furn, bevel=0.02)
                if is_dbl:
                    add_box(f"{fid}_pil1", x1 + 0.12, y2 - 0.42, z0 + 0.54, (x1 + x2) / 2 - 0.05, y2 - 0.12, z0 + 0.68, mats["white_sheet"], col_furn, bevel=0.03)
                    add_box(f"{fid}_pil2", (x1 + x2) / 2 + 0.05, y2 - 0.42, z0 + 0.54, x2 - 0.12, y2 - 0.12, z0 + 0.68, mats["white_sheet"], col_furn, bevel=0.03)
            else:
                add_box(f"{fid}_headboard", x1, y1, z0, x1 + 0.08, y2, z0 + 1.08, mats["wood_dark"], col_furn, bevel=0.015)
                add_box(f"{fid}_duvet", x1 + (x2 - x1) * 0.35, y1 + 0.02, z0 + 0.54, x2 - 0.02, y2 - 0.02, z0 + 0.58, bmat, col_furn, bevel=0.02)
                add_box(f"{fid}_pil1", x1 + 0.12, y1 + 0.18, z0 + 0.54, x1 + 0.42, y2 - 0.18, z0 + 0.68, mats["white_sheet"], col_furn, bevel=0.03)

        elif ftype == "sofa":
            add_box(f"{fid}_base", x1, y1, z0 + 0.05, x2, y2, z0 + 0.42, mats["fabric_beige"], col_furn, bevel=0.025)
            add_box(f"{fid}_back", x2 - 0.18, y1, z0 + 0.42, x2, y2, z0 + 0.86, mats["fabric_beige"], col_furn, bevel=0.025)
            add_box(f"{fid}_arm_l", x1, y1, z0 + 0.42, x2 - 0.18, y1 + 0.16, z0 + 0.64, mats["fabric_beige"], col_furn, bevel=0.02)
            add_box(f"{fid}_arm_r", x1, y2 - 0.16, z0 + 0.42, x2 - 0.18, y2, z0 + 0.64, mats["fabric_beige"], col_furn, bevel=0.02)
            add_box(f"{fid}_pillow1", x2 - 0.32, y1 + 0.22, z0 + 0.42, x2 - 0.18, y1 + 0.58, z0 + 0.72, mats["fabric_blue"], col_furn, bevel=0.025)
            add_box(f"{fid}_pillow2", x2 - 0.32, y2 - 0.58, z0 + 0.42, x2 - 0.18, y2 - 0.22, z0 + 0.72, mats["fabric_sage"], col_furn, bevel=0.025)

        elif ftype == "coffee_table":
            add_box(f"{fid}_top", x1, y1, z0 + 0.36, x2, y2, z0 + 0.42, mats["wood_dark"], col_furn, bevel=0.01)
            for lx in (x1 + 0.04, x2 - 0.08):
                for ly in (y1 + 0.04, y2 - 0.08):
                    add_box(f"{fid}_leg", lx, ly, z0, lx + 0.04, ly + 0.04, z0 + 0.36, mats["frame_metal"], col_furn)

        elif ftype in ("tv_stand", "tv_rack"):
            add_box(f"{fid}_cabinet", x1, y1, z0, x2, y2, z0 + 0.52, mats["wood_dark"], col_furn, bevel=0.01)
            # 3D Slatted Wood Panel (Painel Ripado) behind TV
            if (x2 - x1) < (y2 - y1):
                py_slat = y1 + 0.03
                while py_slat < y2 - 0.04:
                    add_box(f"{fid}_slat", x1, py_slat, z0 + 0.52, x1 + 0.035, py_slat + 0.04, z0 + 1.95, mats["wood_deck"], col_furn, bevel=0.004)
                    py_slat += 0.065
                add_box(f"{fid}_tv", x1 + 0.045, y1 + 0.16, z0 + 0.85, x1 + 0.085, y2 - 0.16, z0 + 1.58, mats["tv_black"], col_furn, bevel=0.005)
            else:
                px_slat = x1 + 0.03
                while px_slat < x2 - 0.04:
                    add_box(f"{fid}_slat", px_slat, y1, z0 + 0.52, px_slat + 0.04, y1 + 0.035, z0 + 1.95, mats["wood_deck"], col_furn, bevel=0.004)
                    px_slat += 0.065
                add_box(f"{fid}_tv", x1 + 0.16, y1 + 0.045, z0 + 0.85, x2 - 0.16, y1 + 0.085, z0 + 1.58, mats["tv_black"], col_furn, bevel=0.005)

        elif ftype == "dining_table":
            tx1, ty1, tx2, ty2 = x1 + 0.15, y1 + 0.14, x2 - 0.15, y2 - 0.14
            add_box(f"{fid}_top", tx1, ty1, z0 + 0.72, tx2, ty2, z0 + 0.77, mats["wood_dark"], col_furn, bevel=0.01)
            for lx in (tx1 + 0.05, tx2 - 0.10):
                for ly in (ty1 + 0.05, ty2 - 0.10):
                    add_box(f"{fid}_leg", lx, ly, z0, lx + 0.05, ly + 0.05, z0 + 0.72, mats["wood_dark"], col_furn)
            xm = (tx1 + tx2) / 2.0
            for idx, (cx1, cy1, is_top) in enumerate([
                (tx1 + 0.10, ty2 - 0.10, True),
                (xm + 0.06, ty2 - 0.10, True),
                (tx1 + 0.10, y1, False),
                (xm + 0.06, y1, False),
            ]):
                add_box(f"{fid}_ch_seat_{idx}", cx1, cy1, z0 + 0.42, cx1 + 0.42, cy1 + 0.24, z0 + 0.47, mats["fabric_beige"], col_furn, bevel=0.01)
                by1 = cy1 + 0.20 if is_top else cy1
                add_box(f"{fid}_ch_back_{idx}", cx1, by1, z0 + 0.47, cx1 + 0.42, by1 + 0.04, z0 + 0.88, mats["wood_dark"], col_furn, bevel=0.008)
                # 4 pes de madeira apoiados no piso (z0 -> z0 + 0.42)
                for l_i, (clx, cly) in enumerate([
                    (cx1 + 0.02, cy1 + 0.02),
                    (cx1 + 0.36, cy1 + 0.02),
                    (cx1 + 0.02, cy1 + 0.18),
                    (cx1 + 0.36, cy1 + 0.18),
                ]):
                    add_box(f"{fid}_ch_leg_{idx}_{l_i}", clx, cly, z0, clx + 0.04, cly + 0.04, z0 + 0.42, mats["wood_dark"], col_furn, bevel=0.004)

        elif ftype in ("kitchen_sink", "kitchen_counter", "counter", "vanity", "laundry_sink"):
            is_dark_stone = str(item.get("color", "")).lower() in ("#1c1d20", "#1e1e20", "#222326", "#262628", "#2a2a2c", "#2e2e30")
            top_mat = mats["frame_metal"] if is_dark_stone else mats["counter_stone"]
            base_mat = mats["frame_metal"] if is_dark_stone else (mats["wood_dark"] if ftype in ("vanity", "counter", "kitchen_counter") else mats["wall_ext"])
            add_box(f"{fid}_base", x1, y1, z0, x2, y2, z0 + h - 0.05, base_mat, col_furn, bevel=0.008)
            add_box(f"{fid}_top", x1 - 0.01, y1 - 0.01, z0 + h - 0.05, x2 + 0.01, y2 + 0.01, z0 + h, top_mat, col_furn, bevel=0.008)
            has_basin = ftype in ("kitchen_sink", "vanity", "laundry_sink") or any(k in item.get("name", "").lower() for k in ("pia", "tanque"))
            if has_basin:
                xm, ym = (x1 + x2) / 2.0, (y1 + y2) / 2.0
                bw = min(0.18, (x2 - x1) * 0.34)
                bd = min(0.18, (y2 - y1) * 0.34)
                add_box(f"{fid}_basin", xm - bw, ym - bd, z0 + h - 0.01, xm + bw, ym + bd, z0 + h + 0.05, mats["ceramic_white"], col_furn, bevel=0.01)
                if facing == "+x":
                    fx, fy = x1 + 0.08, ym
                elif facing == "-x":
                    fx, fy = x2 - 0.08, ym
                elif facing == "+y":
                    fx, fy = xm, y1 + 0.08
                else:  # "-y" (encostado na parede norte y2)
                    fx, fy = xm, y2 - 0.08
                add_cylinder(f"{fid}_faucet", fx, fy, z0 + h, z0 + h + 0.20, 0.018, mats["chrome"], col_furn)
            if ftype == "vanity":
                # Espelho com moldura fina SEMPRE encostado na parede traseira conforme 'facing'
                rm_v = rooms_by_id.get(item.get("room"))
                mz1, mz2 = z0 + 1.05, z0 + 1.95
                if facing == "+x":
                    mx_wall = rm_v["x1"] if rm_v and abs(x1 - rm_v["x1"]) < 0.18 else x1
                    add_box(f"{fid}_mirror_frame", mx_wall, y1 + 0.02, mz1, mx_wall + 0.022, y2 - 0.02, mz2, mats["frame_metal"], col_furn, bevel=0.003)
                    add_box(f"{fid}_mirror", mx_wall + 0.018, y1 + 0.04, mz1 + 0.02, mx_wall + 0.028, y2 - 0.04, mz2 - 0.02, mats["chrome"], col_furn)
                elif facing == "-x":
                    mx_wall = rm_v["x2"] if rm_v and abs(rm_v["x2"] - x2) < 0.18 else x2
                    add_box(f"{fid}_mirror_frame", mx_wall - 0.022, y1 + 0.02, mz1, mx_wall, y2 - 0.02, mz2, mats["frame_metal"], col_furn, bevel=0.003)
                    add_box(f"{fid}_mirror", mx_wall - 0.028, y1 + 0.04, mz1 + 0.02, mx_wall - 0.018, y2 - 0.04, mz2 - 0.02, mats["chrome"], col_furn)
                elif facing == "+y":
                    my_wall = rm_v["y1"] if rm_v and abs(y1 - rm_v["y1"]) < 0.18 else y1
                    add_box(f"{fid}_mirror_frame", x1 + 0.02, my_wall, mz1, x2 - 0.02, my_wall + 0.022, mz2, mats["frame_metal"], col_furn, bevel=0.003)
                    add_box(f"{fid}_mirror", x1 + 0.04, my_wall + 0.018, mz1 + 0.02, x2 - 0.04, my_wall + 0.028, mz2 - 0.02, mats["chrome"], col_furn)
                else:  # "-y" (parede norte y2)
                    my_wall = rm_v["y2"] if rm_v and abs(rm_v["y2"] - y2) < 0.18 else y2
                    add_box(f"{fid}_mirror_frame", x1 + 0.02, my_wall - 0.022, mz1, x2 - 0.02, my_wall, mz2, mats["frame_metal"], col_furn, bevel=0.003)
                    add_box(f"{fid}_mirror", x1 + 0.04, my_wall - 0.028, mz1 + 0.02, x2 - 0.04, my_wall - 0.018, mz2 - 0.02, mats["chrome"], col_furn)

        elif ftype == "stove":
            add_box(f"{fid}_body", x1, y1, z0, x2, y2, z0 + h, mats["chrome"], col_furn, bevel=0.01)
            add_box(f"{fid}_glass", x1 + 0.03, y1 + 0.03, z0 + h, x2 - 0.03, y2 - 0.03, z0 + h + 0.02, mats["tv_black"], col_furn)
            for bx in (x1 + 0.17, x2 - 0.17):
                for by in (y1 + 0.17, y2 - 0.17):
                    add_cylinder(f"{fid}_burner", bx, by, z0 + h + 0.02, z0 + h + 0.04, 0.065, mats["frame_metal"], col_furn)

        elif ftype == "fridge":
            add_box(f"{fid}_body", x1, y1, z0, x2, y2, z0 + h, mats["chrome"], col_furn, bevel=0.015)
            add_box(f"{fid}_handle", x2 - 0.02, y1 + 0.08, z0 + 0.85, x2 + 0.02, y1 + 0.12, z0 + 1.55, mats["frame_metal"], col_furn)

        elif ftype == "washer":
            add_box(f"{fid}_body", x1, y1, z0, x2, y2, z0 + h, mats["ceramic_white"], col_furn, bevel=0.015)
            add_cylinder(f"{fid}_drum", (x1 + x2) / 2, (y1 + y2) / 2, z0 + h - 0.02, z0 + h + 0.02, 0.18, mats["glass"], col_furn)

        elif ftype == "toilet":
            add_box(f"{fid}_bowl", x1 + 0.04, y1 + 0.04, z0, x2 - 0.04, y2 - 0.18, z0 + 0.42, mats["ceramic_white"], col_furn, bevel=0.02)
            add_box(f"{fid}_tank", x1 + 0.02, y2 - 0.20, z0 + 0.42, x2 - 0.02, y2, z0 + 0.78, mats["ceramic_white"], col_furn, bevel=0.015)

        elif ftype == "shower":
            # Box de vidro temperado APENAS nos lados abertos para o interior do banheiro (nunca grudado na parede!)
            rm_s = rooms_by_id.get(item.get("room"))
            if rm_s:
                open_e = (rm_s["x2"] - x2) > 0.25
                open_w = (x1 - rm_s["x1"]) > 0.25
                open_n = (rm_s["y2"] - y2) > 0.25
                open_s = (y1 - rm_s["y1"]) > 0.25
            else:
                open_e, open_w, open_n, open_s = True, False, False, False

            # Garante ao menos 1 painel de vidro no lado aberto principal
            if not (open_e or open_w or open_n or open_s):
                open_e = True

            sh_h = 2.00
            if open_e:
                add_box(f"{fid}_curb_e", x2 - 0.03, y1, z0, x2 + 0.01, y2, z0 + 0.03, mats["threshold_stone"], col_furn)
                add_box(f"{fid}_glass_e", x2 - 0.018, y1, z0 + 0.03, x2, y2, z0 + sh_h, mats["glass"], col_furn)
                add_box(f"{fid}_rail_e", x2 - 0.025, y1, z0 + sh_h, x2 + 0.005, y2, z0 + sh_h + 0.03, mats["frame_metal"], col_furn)
            if open_w:
                add_box(f"{fid}_curb_w", x1 - 0.01, y1, z0, x1 + 0.03, y2, z0 + 0.03, mats["threshold_stone"], col_furn)
                add_box(f"{fid}_glass_w", x1, y1, z0 + 0.03, x1 + 0.018, y2, z0 + sh_h, mats["glass"], col_furn)
                add_box(f"{fid}_rail_w", x1 - 0.005, y1, z0 + sh_h, x1 + 0.025, y2, z0 + sh_h + 0.03, mats["frame_metal"], col_furn)
            if open_n:
                add_box(f"{fid}_curb_n", x1, y2 - 0.03, z0, x2, y2 + 0.01, z0 + 0.03, mats["threshold_stone"], col_furn)
                add_box(f"{fid}_glass_n", x1, y2 - 0.018, z0 + 0.03, x2, y2, z0 + sh_h, mats["glass"], col_furn)
                add_box(f"{fid}_rail_n", x1, y2 - 0.025, z0 + sh_h, x2, y2 + 0.005, z0 + sh_h + 0.03, mats["frame_metal"], col_furn)
            if open_s:
                add_box(f"{fid}_curb_s", x1, y1 - 0.01, z0, x2, y1 + 0.03, z0 + 0.03, mats["threshold_stone"], col_furn)
                add_box(f"{fid}_glass_s", x1, y1, z0 + 0.03, x2, y1 + 0.018, z0 + sh_h, mats["glass"], col_furn)
                add_box(f"{fid}_rail_s", x1, y1 - 0.005, z0 + sh_h, x2, y1 + 0.025, z0 + sh_h + 0.03, mats["frame_metal"], col_furn)

            # Ducha posicionada na parede fechada oposta ao vidro
            if open_e and not open_w:
                hx, hy = x1 + 0.16, (y1 + y2) * 0.5
            elif open_w and not open_e:
                hx, hy = x2 - 0.16, (y1 + y2) * 0.5
            elif open_s and not open_n:
                hx, hy = (x1 + x2) * 0.5, y2 - 0.16
            else:
                hx, hy = (x1 + x2) * 0.5, y1 + 0.16
            add_cylinder(f"{fid}_head", hx, hy, z0 + 2.02, z0 + 2.08, 0.09, mats["chrome"], col_furn)

        elif ftype == "desk":
            add_box(f"{fid}_top", x1, y1, z0 + 0.71, x2, y2, z0 + 0.76, mats["wood_dark"], col_furn, bevel=0.008)
            add_box(f"{fid}_leg1", x1 + 0.03, y1 + 0.03, z0, x2 - 0.03, y1 + 0.08, z0 + 0.71, mats["frame_metal"], col_furn)
            add_box(f"{fid}_leg2", x1 + 0.03, y2 - 0.08, z0, x2 - 0.03, y2 - 0.03, z0 + 0.71, mats["frame_metal"], col_furn)
            add_box(f"{fid}_laptop", x1 + 0.15, (y1 + y2) / 2 - 0.18, z0 + 0.76, x1 + 0.35, (y1 + y2) / 2 + 0.18, z0 + 0.96, mats["chrome"], col_furn, bevel=0.005)

        elif ftype in ("closet", "closet_open", "closet_module"):
            # Open closet cabinetry with visible internal dividers, shelves, drawers, hanging rods & top maleiro
            cw = x2 - x1
            cd = y2 - y1
            ch = max(h, 2.20)
            t = 0.024
            plinth = 0.08
            cfacing = item.get("facing")
            if cfacing not in ("+x", "-x", "+y", "-y"):
                cfacing = "+y" if cw >= cd else "+x"

            is_along_x = cfacing in ("+y", "-y")
            span = cw if is_along_x else cd
            depth = cd if is_along_x else cw
            n_mods = max(1, min(6, int(round(span / 0.65))))
            mod_w = (span - t * (n_mods + 1)) / n_mods
            has_maleiro = item.get("has_maleiro", ch >= 2.20)
            z_mal = z0 + ch - 0.48 if has_maleiro else z0 + ch - t
            cmat = mats["closet_wood"]

            def closet_box(bname, u1, u2, v1, v2, zb, zt, mat_override=None, bev=0.003):
                m = mat_override or cmat
                if cfacing == "+y":
                    add_box(bname, x1 + u1, y1 + v1, zb, x1 + u2, y1 + v2, zt, m, col_furn, bevel=bev)
                elif cfacing == "-y":
                    add_box(bname, x1 + u1, y2 - v2, zb, x1 + u2, y2 - v1, zt, m, col_furn, bevel=bev)
                elif cfacing == "+x":
                    add_box(bname, x1 + v1, y1 + u1, zb, x1 + v2, y1 + u2, zt, m, col_furn, bevel=bev)
                else:  # "-x"
                    add_box(bname, x2 - v2, y1 + u1, zb, x2 - v1, y1 + u2, zt, m, col_furn, bevel=bev)

            # Back panel, plinth base, bottom shelf, top panel
            closet_box(f"{fid}_back", 0.0, span, 0.0, 0.02, z0, z0 + ch, bev=0.0)
            closet_box(f"{fid}_plinth", 0.0, span, 0.02, max(0.05, depth - 0.04), z0, z0 + plinth, bev=0.002)
            closet_box(f"{fid}_bottom", 0.0, span, 0.02, depth, z0 + plinth, z0 + plinth + t)
            closet_box(f"{fid}_top", 0.0, span, 0.0, depth, z0 + ch - t, z0 + ch)

            # Vertical side panels & internal dividers
            for m_i in range(n_mods + 1):
                u_pos = m_i * (mod_w + t)
                closet_box(f"{fid}_div_{m_i}", u_pos, u_pos + t, 0.02, depth, z0 + plinth + t, z0 + ch - t)

            # Maleiro horizontal shelf separating top luggage compartment
            if has_maleiro:
                closet_box(f"{fid}_maleiro_shelf", t, span - t, 0.02, depth, z_mal - t, z_mal)

            # Populate each module with visible internal layout (hanging rods, shelves, drawers, shoe racks)
            for m_i in range(n_mods):
                u_a = m_i * (mod_w + t) + t
                u_b = u_a + mod_w
                if m_i % 2 == 0:
                    # Lower 4 drawers (gaveteiro) + upper folded-clothes shelves
                    z_drw_top = z0 + plinth + t + 0.76
                    closet_box(f"{fid}_m{m_i}_drw_top", u_a, u_b, 0.02, depth - 0.01, z_drw_top, z_drw_top + t)
                    for d_i in range(4):
                        dz1 = z0 + plinth + t + d_i * 0.19 + 0.006
                        dz2 = dz1 + 0.178
                        closet_box(f"{fid}_m{m_i}_drw_{d_i}", u_a + 0.006, u_b - 0.006, depth - 0.045, depth - 0.01, dz1, dz2, mats["wardrobe_door"], bev=0.003)
                        hu_mid = (u_a + u_b) / 2.0
                        closet_box(f"{fid}_m{m_i}_drw_hdl_{d_i}", hu_mid - 0.06, hu_mid + 0.06, depth - 0.01, depth + 0.012, (dz1 + dz2) / 2 - 0.008, (dz1 + dz2) / 2 + 0.008, mats["chrome"], bev=0.002)
                    avail_h = (z_mal - t) - (z_drw_top + t)
                    n_shelves = max(2, int(avail_h / 0.36))
                    step_z = avail_h / (n_shelves + 1)
                    for s_i in range(1, n_shelves + 1):
                        sz = z_drw_top + t + s_i * step_z
                        closet_box(f"{fid}_m{m_i}_shelf_{s_i}", u_a, u_b, 0.02, depth - 0.01, sz, sz + 0.02)
                else:
                    # Lower shoe-rack shelves (sapateira) + hanging rod(s)
                    z_shoe_1 = z0 + plinth + t + 0.20
                    z_shoe_2 = z0 + plinth + t + 0.40
                    closet_box(f"{fid}_m{m_i}_shoe1", u_a, u_b, 0.02, depth - 0.02, z_shoe_1, z_shoe_1 + 0.02)
                    closet_box(f"{fid}_m{m_i}_shoe2", u_a, u_b, 0.02, depth - 0.02, z_shoe_2, z_shoe_2 + 0.02)
                    z_rod_hi = z_mal - 0.12
                    closet_box(f"{fid}_m{m_i}_rod_hi", u_a + 0.01, u_b - 0.01, depth * 0.48, depth * 0.48 + 0.022, z_rod_hi, z_rod_hi + 0.022, mats["chrome"], bev=0.005)
                    if (m_i // 2) % 2 == 0 and (z_rod_hi - z_shoe_2) > 1.45:
                        z_mid_shelf = z_shoe_2 + (z_rod_hi - z_shoe_2) * 0.50
                        closet_box(f"{fid}_m{m_i}_mid_shelf", u_a, u_b, 0.02, depth - 0.01, z_mid_shelf, z_mid_shelf + 0.02)
                        closet_box(f"{fid}_m{m_i}_rod_lo", u_a + 0.01, u_b - 0.01, depth * 0.48, depth * 0.48 + 0.022, z_mid_shelf - 0.09, z_mid_shelf - 0.068, mats["chrome"], bev=0.005)

        elif ftype == "wardrobe":
            # Detailed 3D Wardrobe with real doors, handles, recessed plinth & upper maleiro doors when applicable
            ww = x2 - x1
            wd = y2 - y1
            wh_tot = max(h, 2.00)
            plinth = 0.07
            wfacing = item.get("facing")
            if wfacing not in ("+x", "-x", "+y", "-y"):
                wfacing = "+y" if ww >= wd else "+x"

            is_along_x = wfacing in ("+y", "-y")
            span = ww if is_along_x else wd
            depth = wd if is_along_x else ww
            door_t = 0.024
            door_style = item.get("door_style", "hinged")
            has_maleiro = item.get("has_maleiro", wh_tot >= 2.20)
            z_mal_split = z0 + wh_tot - 0.50 if has_maleiro else z0 + wh_tot

            def wr_box(bname, u1, u2, v1, v2, zb, zt, mat_override, bev=0.004):
                if wfacing == "+y":
                    add_box(bname, x1 + u1, y1 + v1, zb, x1 + u2, y1 + v2, zt, mat_override, col_furn, bevel=bev)
                elif wfacing == "-y":
                    add_box(bname, x1 + u1, y2 - v2, zb, x1 + u2, y2 - v1, zt, mat_override, col_furn, bevel=bev)
                elif wfacing == "+x":
                    add_box(bname, x1 + v1, y1 + u1, zb, x1 + v2, y1 + u2, zt, mat_override, col_furn, bevel=bev)
                else:  # "-x"
                    add_box(bname, x2 - v2, y1 + u1, zb, x2 - v1, y1 + u2, zt, mat_override, col_furn, bevel=bev)

            wr_box(f"{fid}_plinth", 0.01, span - 0.01, 0.0, max(0.05, depth - 0.06), z0, z0 + plinth, mats["wood_dark"], bev=0.002)
            wr_box(f"{fid}_carcass", 0.0, span, 0.0, max(0.05, depth - door_t - 0.005), z0 + plinth, z0 + wh_tot, mats["wood_dark"], bev=0.005)

            if door_style == "sliding":
                n_doors = 2 if span < 2.20 else 3
            else:
                n_doors = max(2, min(6, int(round(span / 0.52)))) if span >= 0.85 else 1
            gap = 0.008
            dw = (span - gap * (n_doors + 1)) / n_doors

            for d_i in range(n_doors):
                u_a = gap + d_i * (dw + gap)
                u_b = u_a + dw
                v_off = 0.014 if (door_style == "sliding" and d_i % 2 == 1) else 0.0
                v1_d = depth - door_t - v_off
                v2_d = depth - v_off

                z_door_top = (z_mal_split - 0.008) if has_maleiro else (z0 + wh_tot - 0.006)
                wr_box(f"{fid}_door_{d_i}", u_a, u_b, v1_d, v2_d, z0 + plinth + 0.006, z_door_top, mats["wardrobe_door"], bev=0.004)

                if door_style == "sliding":
                    hu = u_a + 0.04 if d_i == 0 else u_b - 0.04
                else:
                    hu = (u_b - 0.045) if (d_i % 2 == 0 and d_i + 1 < n_doors) else (u_a + 0.045)
                wr_box(f"{fid}_hdl_{d_i}", hu - 0.008, hu + 0.008, v2_d, v2_d + 0.022, z0 + 0.92, z0 + 1.38, mats["chrome"], bev=0.003)

                if has_maleiro:
                    wr_box(f"{fid}_maleiro_door_{d_i}", u_a, u_b, v1_d, v2_d, z_mal_split + 0.006, z0 + wh_tot - 0.006, mats["wardrobe_door"], bev=0.004)
                    wr_box(f"{fid}_maleiro_hdl_{d_i}", hu - 0.008, hu + 0.008, v2_d, v2_d + 0.020, z_mal_split + 0.06, z_mal_split + 0.24, mats["chrome"], bev=0.003)

        else:
            add_box(fid, x1, y1, z0, x2, y2, z0 + h, mats["wood_dark"], col_furn, bevel=0.012)
            if ftype == "nightstand":
                # Warm bedside lamp on nightstand
                add_cylinder(f"{fid}_lamp_base", (x1 + x2) / 2, (y1 + y2) / 2, z0 + h, z0 + h + 0.15, 0.04, mats["chrome"], col_furn)
                add_cylinder(f"{fid}_lamp_shade", (x1 + x2) / 2, (y1 + y2) / 2, z0 + h + 0.15, z0 + h + 0.34, 0.11, mats["white_sheet"], col_furn)

    # Decorative Framed Wall Art on solid walls (only for legacy 10x20 layout)
    if "jardim_relaxante" in room_ids and lot_l <= 20.5:
        add_box("Quadro_Sala", 7.45, 9.16, 1.45, 8.35, 9.19, 2.05, mats["art_gold"], col_furn, bevel=0.005)
        add_box("Quadro_Quarto1", 7.20, 11.31, 1.45, 8.00, 11.34, 2.05, mats["art_gold"], col_furn, bevel=0.005)
        add_box("Quadro_Quarto2", 5.61, 12.80, 1.45, 5.64, 13.60, 2.05, mats["art_gold"], col_furn, bevel=0.005)

    # 6. Build 3D Garden, Relaxation Deck, Pergola, Pool, Trees & Car (com Biblioteca `arquite-biblioteca-objetos`)
    for g in spec.get("garden", []):
        gid = g["id"]
        gtype = g["type"]

        # Tenta reutilizar objeto externo/planta/veículo da biblioteca `arquite-biblioteca-objetos` com recolorização PBR
        if asset_library is not None:
            lib_asset = asset_library.resolve_spec_item(g)
            if lib_asset is not None:
                if all(k in g for k in ("x1", "y1", "x2", "y2")):
                    g_bounds = (g["x1"], g["y1"], g["x2"], g["y2"])
                    g_fit = g.get("fit_mode", "fit_bounds")
                    default_z = 0.045 if gtype in ("car", "suv", "bmw", "camaro", "jeep", "motorcycle", "bike", "bicycle", "scooter") else (0.08 if gtype in ("lounger", "outdoor_sofa", "outdoor_chair", "outdoor_table") else 0.02)
                elif all(k in g for k in ("cx", "cy")):
                    gr = float(g.get("r", 0.55))
                    g_bounds = (g["cx"] - gr, g["cy"] - gr, g["cx"] + gr, g["cy"] + gr)
                    g_fit = g.get("fit_mode", "uniform")
                    default_z = 0.02
                else:
                    g_bounds = None
                    g_fit = "uniform"
                    default_z = 0.02

                if g_bounds is not None:
                    placed = asset_library.import_and_place_asset(
                        blend_path=lib_asset["blend_path"],
                        target_collection=col_gard,
                        instance_name=gid,
                        bounds_xy=g_bounds,
                        z_floor=g.get("z_base", default_z),
                        facing=g.get("facing", "-y"),
                        target_height=g.get("height"),
                        color=g.get("color"),
                        color_overrides=g.get("color_overrides"),
                        fit_mode=g_fit,
                        rotation_deg=g.get("rotation_deg"),
                    )
                    if placed:
                        print(f"[ASSET-LIB] {gid} <- {lib_asset['id']} (cor={g.get('color') or 'padrao'})")
                        continue
            elif g.get("asset_id") or g.get("library_slug"):
                req_id = g.get("asset_id") or g.get("library_slug")
                print(
                    f"[AVISO-INVENTARIO] '{req_id}' (garden '{gid}') nao encontrado em arquite-biblioteca-objetos. "
                    "Solicite criacao via skill arquite-biblioteca-objetos; usando fallback procedural."
                )

        if gtype == "deck":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            # Dark sub-frame + individual beveled Cumaru wood planks for realistic 3D groove texture
            add_box(f"{gid}_subbase", x1 + 0.03, y1 + 0.03, 0.02, x2 - 0.03, y2 - 0.03, 0.055, mats["wood_dark"], col_gard)
            plank_w = 0.16
            gap = 0.012
            py_curr = y1
            p_idx = 0
            while py_curr < y2 - 0.02:
                py_next = min(y2, py_curr + plank_w)
                add_box(f"{gid}_plank_{p_idx}", x1, py_curr, 0.055, x2, py_next, 0.082, mats["wood_deck"], col_gard, bevel=0.004)
                py_curr = py_next + gap
                p_idx += 1

        elif gtype == "pergola":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            z_p = 2.65
            for px in (x1, x2 - 0.14):
                for py in (y1, y2 - 0.14):
                    add_box(f"{gid}_post", px, py, 0.08, px + 0.14, py + 0.14, z_p, mats["wood_dark"], col_gard, bevel=0.008)
            add_box(f"{gid}_beam_s", x1 - 0.10, y1, z_p, x2 + 0.10, y1 + 0.12, z_p + 0.16, mats["wood_dark"], col_gard, bevel=0.008)
            add_box(f"{gid}_beam_n", x1 - 0.10, y2 - 0.12, z_p, x2 + 0.10, y2, z_p + 0.16, mats["wood_dark"], col_gard, bevel=0.008)
            px = x1
            while px <= x2 + 0.01:
                add_box(f"{gid}_rafter", px, y1 - 0.15, z_p + 0.16, px + 0.07, y2 + 0.15, z_p + 0.28, mats["wood_deck"], col_gard, bevel=0.005)
                px += 0.30

        elif gtype == "ofuro":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
            r = min(x2 - x1, y2 - y1) / 2.0
            # Outer wood-clad circular tub + white acrylic rim + turquoise interior + rippling water
            add_cylinder(f"{gid}_outer_wood", cx, cy, 0.08, 0.72, r, mats["wood_deck"], col_gard, vertices=40)
            add_cylinder(f"{gid}_rim", cx, cy, 0.70, 0.76, r * 1.02, mats["ceramic_white"], col_gard, vertices=40)
            add_cylinder(f"{gid}_basin", cx, cy, 0.14, 0.66, r * 0.86, mats["pool_tiles"], col_gard, vertices=40)
            add_cylinder(f"{gid}_water", cx, cy, 0.58, 0.71, r * 0.85, mats["water"], col_gard, vertices=40)
            # Wooden entry steps on the south side of the ofuro
            add_box(f"{gid}_step1", cx - 0.55, y1 - 0.34, 0.08, cx + 0.55, y1 - 0.02, 0.30, mats["wood_deck"], col_gard, bevel=0.008)
            add_box(f"{gid}_step2", cx - 0.55, y1 - 0.18, 0.30, cx + 0.55, y1 + 0.06, 0.52, mats["wood_deck"], col_gard, bevel=0.008)

        elif gtype in ("pool", "pond"):
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            b = 0.16
            # Athermic travertine coping border walls around the pool
            add_box(f"{gid}_border_s", x1, y1, 0.02, x2, y1 + b, 0.10, mats["stone"], col_gard, bevel=0.008)
            add_box(f"{gid}_border_n", x1, y2 - b, 0.02, x2, y2, 0.10, mats["stone"], col_gard, bevel=0.008)
            add_box(f"{gid}_border_w", x1, y1 + b, 0.02, x1 + b, y2 - b, 0.10, mats["stone"], col_gard, bevel=0.008)
            add_box(f"{gid}_border_e", x2 - b, y1 + b, 0.02, x2, y2 - b, 0.10, mats["stone"], col_gard, bevel=0.008)
            # Submerged turquoise mosaic tile pool basin & entry steps (prainha)
            add_box(f"{gid}_bottom", x1 + b, y1 + b, 0.005, x2 - b, y2 - b, 0.03, mats["pool_tiles"], col_gard)
            add_box(f"{gid}_step1", x1 + b, y1 + b, 0.03, x2 - b, y1 + b + 0.55, 0.06, mats["pool_tiles"], col_gard, bevel=0.005)
            add_box(f"{gid}_step2", x1 + b, y1 + b, 0.06, x2 - b, y1 + b + 0.26, 0.082, mats["pool_tiles"], col_gard, bevel=0.005)
            add_box(f"{gid}_water", x1 + b, y1 + b, 0.03, x2 - b, y2 - b, 0.092, mats["water"], col_gard)

        elif gtype == "outdoor_sofa":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            add_box(f"{gid}_base", x1, y1, 0.08, x2, y2, 0.38, mats["wood_dark"], col_gard, bevel=0.015)
            add_box(f"{gid}_cush", x1 + 0.04, y1 + 0.04, 0.38, x2 - 0.04, y2 - 0.04, 0.52, mats["white_sheet"], col_gard, bevel=0.025)
            add_box(f"{gid}_back", x1, y2 - 0.16, 0.42, x2, y2, 0.86, mats["fabric_beige"], col_gard, bevel=0.025)

        elif gtype == "outdoor_chair":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            add_box(f"{gid}_base", x1, y1, 0.08, x2, y2, 0.38, mats["wood_dark"], col_gard, bevel=0.015)
            add_box(f"{gid}_cush", x1 + 0.04, y1 + 0.04, 0.38, x2 - 0.04, y2 - 0.04, 0.52, mats["white_sheet"], col_gard, bevel=0.025)

        elif gtype == "outdoor_table":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            add_box(f"{gid}_base", x1, y1, 0.08, x2, y2, 0.44, mats["stone"], col_gard, bevel=0.015)
            add_cylinder(f"{gid}_fire", (x1 + x2) / 2, (y1 + y2) / 2, 0.44, 0.60, 0.16, mats["fire"], col_gard)

        elif gtype == "lounger":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            add_box(f"{gid}_bed", x1, y1, 0.08, x2, y2, 0.35, mats["wood_deck"], col_gard, bevel=0.012)
            add_box(f"{gid}_mat", x1 + 0.04, y1 + 0.04, 0.35, x2 - 0.04, y2 - 0.04, 0.44, mats["white_sheet"], col_gard, bevel=0.02)
            add_box(f"{gid}_head", x1 + 0.04, y2 - 0.48, 0.44, x2 - 0.04, y2 - 0.04, 0.66, mats["white_sheet"], col_gard, bevel=0.02)

        elif gtype == "tree":
            cx, cy, r = g["cx"], g["cy"], g["r"]
            add_cylinder(f"{gid}_trunk", cx, cy, 0.02, 1.90, 0.12, mats["wood_dark"], col_gard)
            cmat = mats["foliage_yellow"] if "Ipe" in g["name"] else mats["foliage_1"]
            add_sphere(f"{gid}_canopy1", cx, cy, 2.40, r, r, r * 0.85, cmat, col_gard)
            add_sphere(f"{gid}_canopy2", cx + 0.20, cy - 0.15, 2.60, r * 0.75, r * 0.75, r * 0.68, mats["foliage_2"] if "Ipe" not in g["name"] else cmat, col_gard)
            add_sphere(f"{gid}_canopy3", cx - 0.18, cy + 0.15, 2.25, r * 0.65, r * 0.65, r * 0.60, cmat, col_gard)

        elif gtype == "car":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            add_box(f"{gid}_lower", x1, y1, 0.25, x2, y2, 0.88, mats["car_paint"], col_gard, bevel=0.05)
            add_box(f"{gid}_cabin", x1 + 0.16, y1 + 0.95, 0.88, x2 - 0.16, y2 - 0.65, 1.48, mats["car_paint"], col_gard, bevel=0.06)
            add_box(f"{gid}_windshield", x1 + 0.20, y1 + 0.90, 0.88, x2 - 0.20, y2 - 0.60, 1.42, mats["glass"], col_gard, bevel=0.03)
            for wx in (x1 + 0.05, x2 - 0.25):
                for wy in (y1 + 0.65, y2 - 0.85):
                    add_cylinder(f"{gid}_wheel", wx + 0.10, wy, 0.04, 0.55, 0.25, mats["tire"], col_gard)

    # Decorative shrubs & Garage Pergola Beams (adapted to layout)
    if "jardim_relaxante" in room_ids and lot_l <= 20.5:
        for idx, (bx, by, br) in enumerate([
            (0.45, 1.0, 0.28), (0.45, 3.8, 0.30), (3.80, 4.45, 0.26),
            (0.45, 5.8, 0.26), (0.45, 9.0, 0.30), (0.45, 10.6, 0.26), (0.45, 14.0, 0.30),
            (3.50, 19.35, 0.32), (5.50, 19.35, 0.28), (7.20, 19.35, 0.32)
        ]):
            add_sphere(f"Arbusto_{idx}", bx, by, 0.02 + br * 0.7, br, br, br * 0.75, mats["foliage_2"], col_gard)
        for px in [5.40, 6.00, 6.60, 7.20, 7.80, 8.40]:
            add_box(f"Viga_Garagem_{px:.1f}", px, 1.20, 2.75, px + 0.08, 5.00, 2.90, mats["wood_dark"], col_gard, bevel=0.005)
    else:
        gar_rm = next((r for r in spec.get("rooms", []) if r["id"] == "garagem"), None)
        if gar_rm:
            px = gar_rm["x1"] + 0.20
            while px <= gar_rm["x2"] - 0.15:
                add_box(f"Viga_Garagem_{px:.2f}", px, gar_rm["y1"] + 0.45, 2.75, px + 0.08, gar_rm["y2"], 2.90, mats["wood_dark"], col_gard, bevel=0.005)
                px += 0.60
        raw_bushes = [
            (6.05, 0.65, 0.28), (7.05, 0.65, 0.30), (8.00, 0.65, 0.26),
            (2.80, 17.65, 0.28), (4.60, 17.65, 0.28),
            (0.55, lot_l - 0.65, 0.30), (lot_w - 0.55, lot_l - 0.65, 0.30),
        ]
        blocked_rects = [
            (r["x1"] - 0.25, r["y1"] - 0.25, r["x2"] + 0.25, r["y2"] + 0.25)
            for r in spec.get("rooms", [])
            if r.get("is_indoor", True)
        ] + [
            (g["x1"] - 0.20, g["y1"] - 0.20, g["x2"] + 0.20, g["y2"] + 0.20)
            for g in spec.get("garden", [])
            if g["type"] in ("deck", "ofuro", "pool", "car")
        ]
        for idx, (bx, by, br) in enumerate([
            (bx, by, br)
            for (bx, by, br) in raw_bushes
            if not any(x1 <= bx <= x2 and y1 <= by <= y2 for (x1, y1, x2, y2) in blocked_rects)
        ]):
            add_sphere(f"Arbusto_{idx}", bx, by, 0.02 + br * 0.7, br, br, br * 0.75, mats["foliage_2"], col_gard)

    # 7. Build 3D Water Tank + Hydraulic Barrilete + Solar PV Array in col_roof (07_Cobertura)
    wt = spec.get("water_tank")
    if wt:
        mat_tank = make_mat("Polietileno_Caixa_Dagua_Azul", (0.04, 0.45, 0.78, 1.0), roughness=0.30)
        mat_pipe_pvc = make_mat("Tubulacao_PVC_Marrom", (0.48, 0.28, 0.16, 1.0), roughness=0.35)
        wcx, wcy = float(wt["cx"]), float(wt["cy"])
        wr = float(wt.get("radius", 0.72))
        wz1 = float(wt.get("base_z", 3.18))
        wh_t = float(wt.get("height", 1.05))
        enc = wt.get("enclosure")
        if enc:
            ex1, ey1, ex2, ey2 = enc["x1"], enc["y1"], enc["x2"], enc["y2"]
            ez1, ez2 = enc.get("z1", Z_WALL_TOP), enc.get("z2", wz1 + wh_t + 0.22)
            # Base de apoio estrutural (laje do barrilete) + paredes da torre tecnica com abertura de ventilacao
            add_box("CaixaDagua_Laje_Base", ex1, ey1, ez1, ex2, ey2, wz1, mats["wall_ext"], col_roof, bevel=0.006)
            add_box("Torre_CaixaDagua_Sul", ex1, ey1, wz1, ex2, ey1 + 0.12, ez2, mats["wall_ext"], col_roof, bevel=0.005)
            add_box("Torre_CaixaDagua_Norte", ex1, ey2 - 0.12, wz1, ex2, ey2, ez2, mats["wall_ext"], col_roof, bevel=0.005)
            add_box("Torre_CaixaDagua_Oeste", ex1, ey1 + 0.12, wz1, ex1 + 0.12, ey2 - 0.12, ez2, mats["wall_ext"], col_roof, bevel=0.005)
            add_box("Torre_CaixaDagua_Leste", ex2 - 0.12, ey1 + 0.12, wz1, ex2, ey2 - 0.12, ez2, mats["wall_ext"], col_roof, bevel=0.005)
        add_cylinder("Caixa_Dagua_Corpo", wcx, wcy, wz1, wz1 + wh_t * 0.90, wr * 0.92, mat_tank, col_roof, vertices=36)
        add_cylinder("Caixa_Dagua_Tampa", wcx, wcy, wz1 + wh_t * 0.90, wz1 + wh_t, wr * 0.96, mat_tank, col_roof, vertices=36)
        # Tubulacoes do barrilete (Alimentacao, Saida Geral 50mm, Extravasor/Ladrao)
        add_cylinder("Barrilete_Saida_50mm", wcx, wcy - wr * 0.88, Z_WALL_TOP, wz1 + 0.18, 0.028, mat_pipe_pvc, col_roof, vertices=16)
        add_cylinder("Barrilete_Extravasor", wcx + wr * 0.88, wcy, wz1 + 0.08, wz1 + wh_t - 0.12, 0.020, mat_pipe_pvc, col_roof, vertices=16)

    sust = spec.get("sustainability")
    if sust and sust.get("solar_pv"):
        ab = sust["solar_pv"].get("array_bounds")
        if ab:
            mat_pv = make_mat("Painel_Solar_Monocristalino", (0.05, 0.12, 0.30, 1.0), roughness=0.14, metallic=0.65)
            add_box("Usina_Solar_Fotovoltaica", ab["x1"], ab["y1"], ab["z"], ab["x2"], ab["y2"], ab["z"] + 0.06, mat_pv, col_roof, bevel=0.005)

    # Save .blend file
    os.makedirs(os.path.dirname(os.path.abspath(out_blend)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out_blend))
    print("[OK] Arquivo Blender 3D com Texturas PBR Humanizadas salvo com sucesso:", out_blend)


if __name__ == "__main__":
    args = get_script_args()
    if len(args) < 2:
        print("Uso: blender -b -P build_blender_house.py -- <project_spec.json> <out.blend>")
        sys.exit(1)
    build_house_3d(args[0], args[1])
