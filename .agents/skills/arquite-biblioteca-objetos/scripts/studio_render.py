"""
studio_render.py — Utilitário de modelagem, materiais PBR e estúdio fotográfico
para renderizar objetos domésticos no Blender (compatível com Blender 4.x e 5.x)
nos ângulos 0°, 90°, 180° e 270°.
"""

from __future__ import annotations

import math
import os
from typing import Iterable, Sequence

import bpy
from mathutils import Euler, Vector


# ---------------------------------------------------------------------------
# Cena e Coleções
# ---------------------------------------------------------------------------

def reset_scene() -> None:
    """Limpa toda a cena atual e remove blocos de dados órfãos."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def create_collection(name: str) -> bpy.types.Collection:
    """Cria e vincula uma nova coleção à cena atual."""
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_to_collection(obj: bpy.types.Object, col: bpy.types.Collection) -> bpy.types.Object:
    """Move um objeto exclusivamente para a coleção especificada."""
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


# ---------------------------------------------------------------------------
# Helpers de Geometria e Modificadores
# ---------------------------------------------------------------------------

def smooth_object(obj: bpy.types.Object, auto_smooth_deg: float | None = None) -> None:
    """Aplica sombreamento suave compatível com Blender 4.x e 5.x."""
    if obj.type != "MESH" or obj.data is None:
        return
    mesh = obj.data
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()
    if auto_smooth_deg is not None and hasattr(mesh, "use_auto_smooth"):
        mesh.use_auto_smooth = True
        mesh.auto_smooth_angle = math.radians(auto_smooth_deg)


def add_bevel(
    obj: bpy.types.Object,
    width: float = 0.003,
    segments: int = 3,
    angle_limit_deg: float = 30.0,
) -> bpy.types.Modifier:
    """Adiciona modificador Bevel controlado por ângulo para quebrar quinas vivas."""
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle_limit_deg)
    mod.harden_normals = False
    return mod


def add_subsurf(
    obj: bpy.types.Object,
    levels: int = 1,
    render_levels: int = 2,
) -> bpy.types.Modifier:
    """Adiciona Subdivision Surface para curvas orgânicas e suaves."""
    mod = obj.modifiers.new(name="Subdivision", type="SUBSURF")
    mod.levels = levels
    mod.render_levels = render_levels
    return mod


def add_solidify(
    obj: bpy.types.Object,
    thickness: float = 0.004,
    offset: float = -1.0,
) -> bpy.types.Modifier:
    """Adiciona espessura real a cascas finas (xícaras, cúpulas, tampas)."""
    mod = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    mod.thickness = thickness
    mod.offset = offset
    return mod


def assign_material(obj: bpy.types.Object, mat: bpy.types.Material) -> None:
    """Atribui um material ao objeto (substituindo o slot 0 se existir)."""
    if obj.data is None:
        return
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    else:
        obj.data.materials[0] = mat


# ---------------------------------------------------------------------------
# Biblioteca de Materiais PBR Procedurais (Agnósticos ao Idioma do Blender)
# ---------------------------------------------------------------------------

def _new_principled_material(name: str):
    """Cria um material com Principled BSDF buscando nós por tipo (não por nome)."""
    mat = bpy.data.materials.new(name=name)
    if getattr(mat, "node_tree", None) is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links

    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    output = next((n for n in nodes if n.type == "OUTPUT_MATERIAL"), None)
    if bsdf is None or output is None:
        nodes.clear()
        output = nodes.new("ShaderNodeOutputMaterial")
        output.location = (400, 0)
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (0, 0)
        links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    return mat, nt, bsdf, output


def _set_input(node, name: str, value) -> None:
    """Define um input do nó apenas se ele existir nesta versão do Blender."""
    if name in node.inputs:
        node.inputs[name].default_value = value


def make_ceramic(
    name: str = "Ceramic",
    color: tuple[float, float, float, float] = (0.85, 0.82, 0.76, 1.0),
    roughness: float = 0.14,
    coat_weight: float = 0.65,
) -> bpy.types.Material:
    mat, nt, bsdf, _ = _new_principled_material(name)
    nodes, links = nt.nodes, nt.links

    _set_input(bsdf, "Base Color", color)
    _set_input(bsdf, "Roughness", roughness)
    _set_input(bsdf, "Coat Weight", coat_weight)
    _set_input(bsdf, "Coat Roughness", 0.05)

    # Micro-ondulação sutil de esmalte cerâmico
    tex_coord = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 35.0
    noise.inputs["Detail"].default_value = 4.0
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.025
    bump.inputs["Distance"].default_value = 0.001

    links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_wood(
    name: str = "Wood",
    color_light: tuple[float, float, float, float] = (0.38, 0.22, 0.11, 1.0),
    color_dark: tuple[float, float, float, float] = (0.16, 0.08, 0.035, 1.0),
    roughness: float = 0.36,
    grain_scale: float = 6.0,
) -> bpy.types.Material:
    mat, nt, bsdf, _ = _new_principled_material(name)
    nodes, links = nt.nodes, nt.links

    tex_coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (2.5, 2.5, 0.22)

    wave = nodes.new("ShaderNodeTexWave")
    wave.wave_type = "RINGS"
    wave.rings_direction = "Z"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = grain_scale
    wave.inputs["Distortion"].default_value = 3.2
    wave.inputs["Detail"].default_value = 4.0
    wave.inputs["Detail Scale"].default_value = 1.5

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = color_dark
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = color_light

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    bump.inputs["Distance"].default_value = 0.0015

    _set_input(bsdf, "Roughness", roughness)
    _set_input(bsdf, "Coat Weight", 0.2)
    _set_input(bsdf, "Coat Roughness", 0.25)

    links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
    links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(wave.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_metal(
    name: str = "Metal",
    color: tuple[float, float, float, float] = (0.78, 0.79, 0.81, 1.0),
    roughness: float = 0.22,
    brushed: bool = True,
) -> bpy.types.Material:
    mat, nt, bsdf, _ = _new_principled_material(name)
    nodes, links = nt.nodes, nt.links

    _set_input(bsdf, "Base Color", color)
    _set_input(bsdf, "Metallic", 1.0)
    _set_input(bsdf, "Roughness", roughness)

    if brushed:
        tex_coord = nodes.new("ShaderNodeTexCoord")
        mapping = nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = (1.0, 25.0, 1.0)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 40.0
        noise.inputs["Detail"].default_value = 8.0
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.03
        bump.inputs["Distance"].default_value = 0.0005

        links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
        links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_fabric(
    name: str = "Fabric",
    color: tuple[float, float, float, float] = (0.28, 0.34, 0.42, 1.0),
    roughness: float = 0.88,
    weave_scale: float = 140.0,
) -> bpy.types.Material:
    mat, nt, bsdf, _ = _new_principled_material(name)
    nodes, links = nt.nodes, nt.links

    _set_input(bsdf, "Base Color", color)
    _set_input(bsdf, "Roughness", roughness)
    _set_input(bsdf, "Sheen Weight", 0.55)
    _set_input(bsdf, "Sheen Roughness", 0.5)

    tex_coord = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = weave_scale
    noise.inputs["Detail"].default_value = 10.0
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.001

    links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_plastic(
    name: str = "Plastic",
    color: tuple[float, float, float, float] = (0.12, 0.12, 0.13, 1.0),
    roughness: float = 0.32,
) -> bpy.types.Material:
    mat, _, bsdf, _ = _new_principled_material(name)
    _set_input(bsdf, "Base Color", color)
    _set_input(bsdf, "Roughness", roughness)
    _set_input(bsdf, "Specular IOR Level", 0.5)
    return mat


def make_rubber(
    name: str = "Rubber",
    color: tuple[float, float, float, float] = (0.04, 0.04, 0.045, 1.0),
    roughness: float = 0.78,
) -> bpy.types.Material:
    mat, _, bsdf, _ = _new_principled_material(name)
    _set_input(bsdf, "Base Color", color)
    _set_input(bsdf, "Roughness", roughness)
    _set_input(bsdf, "Specular IOR Level", 0.25)
    return mat


def make_glass(
    name: str = "Glass",
    color: tuple[float, float, float, float] = (0.95, 0.98, 0.99, 1.0),
    roughness: float = 0.03,
    ior: float = 1.48,
) -> bpy.types.Material:
    mat, _, bsdf, _ = _new_principled_material(name)
    _set_input(bsdf, "Base Color", color)
    _set_input(bsdf, "Roughness", roughness)
    _set_input(bsdf, "IOR", ior)
    _set_input(bsdf, "Transmission Weight", 0.95)
    return mat


# ---------------------------------------------------------------------------
# Bounding Box, Centralização e Estúdio Fotográfico
# ---------------------------------------------------------------------------

def _iter_mesh_objects(collection: bpy.types.Collection) -> list[bpy.types.Object]:
    return [obj for obj in collection.all_objects if obj.type in {"MESH", "CURVE", "SURFACE", "FONT"}]


def compute_bounds(objects: Iterable[bpy.types.Object]) -> tuple[Vector, Vector]:
    """Calcula a bounding box em coordenadas de mundo dos objetos (pós-modificadores)."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    xs, ys, zs = [], [], []
    for obj in objects:
        eval_obj = obj.evaluated_get(depsgraph)
        for corner in eval_obj.bound_box:
            world_pt = eval_obj.matrix_world @ Vector(corner)
            xs.append(world_pt.x)
            ys.append(world_pt.y)
            zs.append(world_pt.z)
    if not xs:
        return Vector((-0.5, -0.5, 0.0)), Vector((0.5, 0.5, 1.0))
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))


def center_and_ground(collection: bpy.types.Collection) -> tuple[Vector, Vector]:
    """Centraliza a coleção em X=0, Y=0 e apoia a base exatamente em Z=0."""
    objs = _iter_mesh_objects(collection)
    if not objs:
        return Vector((-0.5, -0.5, 0.0)), Vector((0.5, 0.5, 1.0))

    bmin, bmax = compute_bounds(objs)
    offset = Vector((-(bmin.x + bmax.x) * 0.5, -(bmin.y + bmax.y) * 0.5, -bmin.z))

    # Move apenas objetos raiz da coleção (sem pai dentro da coleção) para não duplicar offset
    obj_set = set(collection.all_objects)
    for obj in collection.all_objects:
        if obj.parent is None or obj.parent not in obj_set:
            obj.location += offset

    bpy.context.view_layer.update()
    return compute_bounds(objs)


def _build_studio(
    center: Vector,
    radius: float,
    studio_col: bpy.types.Collection,
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Cria piso neutro, iluminação 3-point proporcional ao objeto e câmera."""
    # Piso amplo e fosco para receber sombras de contato suaves
    floor_size = max(radius * 22.0, 6.0)
    bpy.ops.mesh.primitive_plane_add(size=floor_size, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Studio_Floor"
    link_to_collection(floor, studio_col)

    floor_mat, _, floor_bsdf, _ = _new_principled_material("Studio_Floor_Mat")
    _set_input(floor_bsdf, "Base Color", (0.90, 0.90, 0.91, 1.0))
    _set_input(floor_bsdf, "Roughness", 0.85)
    _set_input(floor_bsdf, "Specular IOR Level", 0.12)
    assign_material(floor, floor_mat)

    # World shader neutro e suave para preservar sombras de contato e contraste
    world = bpy.data.worlds.new("Studio_World")
    bpy.context.scene.world = world
    if getattr(world, "node_tree", None) is None:
        world.use_nodes = True
    w_nodes = world.node_tree.nodes
    w_links = world.node_tree.links
    bg = next((n for n in w_nodes if n.type == "BACKGROUND"), None)
    w_out = next((n for n in w_nodes if n.type == "OUTPUT_WORLD"), None)
    if bg is None or w_out is None:
        w_nodes.clear()
        w_out = w_nodes.new("ShaderNodeOutputWorld")
        bg = w_nodes.new("ShaderNodeBackground")
        w_links.new(bg.outputs["Background"], w_out.inputs["Surface"])
    bg.inputs["Color"].default_value = (0.85, 0.87, 0.90, 1.0)
    bg.inputs["Strength"].default_value = 0.28

    # Iluminação 3-point escalada pelo tamanho do objeto
    # Potência proporcional à área (radius^2) para manter exposição consistente
    scale_dist = max(radius * 4.2, 0.6)
    power_scale = (scale_dist ** 2) * 26.0

    def add_area_light(name: str, pos: Vector, power: float, size: float, color: tuple[float, float, float]):
        light_data = bpy.data.lights.new(name=name, type="AREA")
        light_data.energy = power
        light_data.shape = "RECTANGLE"
        light_data.size = size
        light_data.size_y = size * 0.75
        light_data.color = color
        light_obj = bpy.data.objects.new(name=name, object_data=light_data)
        studio_col.objects.link(light_obj)
        light_obj.location = pos
        direction = center - pos
        light_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return light_obj

    # Key light (quente suave, cria sombra de contato definida)
    add_area_light(
        "Studio_Key",
        center + Vector((scale_dist * 0.85, -scale_dist * 0.90, scale_dist * 1.05)),
        power=power_scale * 1.65,
        size=scale_dist * 0.42,
        color=(1.0, 0.97, 0.93),
    )
    # Fill light (fria suave)
    add_area_light(
        "Studio_Fill",
        center + Vector((-scale_dist * 1.05, -scale_dist * 0.55, scale_dist * 0.55)),
        power=power_scale * 0.45,
        size=scale_dist * 0.85,
        color=(0.88, 0.94, 1.0),
    )
    # Rim / Back light (recorte de silhueta)
    add_area_light(
        "Studio_Rim",
        center + Vector((-scale_dist * 0.35, scale_dist * 1.10, scale_dist * 0.85)),
        power=power_scale * 1.05,
        size=scale_dist * 0.48,
        color=(1.0, 0.99, 0.97),
    )

    # Pivot central + Câmera
    pivot = bpy.data.objects.new("Studio_Camera_Pivot", None)
    pivot.location = center
    studio_col.objects.link(pivot)

    cam_data = bpy.data.cameras.new("Studio_Camera")
    cam_data.lens = 50.0
    cam_data.clip_start = max(radius * 0.01, 0.001)
    cam_data.clip_end = max(radius * 100.0, 100.0)
    cam_obj = bpy.data.objects.new("Studio_Camera", cam_data)
    studio_col.objects.link(cam_obj)
    cam_obj.parent = pivot
    bpy.context.scene.camera = cam_obj

    return pivot, cam_obj


def _configure_render(
    engine: str,
    resolution: tuple[int, int],
    samples: int,
) -> None:
    scene = bpy.context.scene
    scene.render.resolution_x = resolution[0]
    scene.render.resolution_y = resolution[1]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False

    # Gerenciamento de cor seguro
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

    engine_upper = engine.upper()
    if engine_upper == "CYCLES":
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.use_denoising = True
        if hasattr(scene.cycles, "denoiser"):
            try:
                scene.cycles.denoiser = "OPENIMAGEDENOISE"
            except Exception:
                pass
    else:
        # Compatível com Blender 4.2-4.5 (BLENDER_EEVEE_NEXT) e 5.x (BLENDER_EEVEE)
        available = {
            e.identifier
            for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
        }
        if "BLENDER_EEVEE" in available:
            scene.render.engine = "BLENDER_EEVEE"
        elif "BLENDER_EEVEE_NEXT" in available:
            scene.render.engine = "BLENDER_EEVEE_NEXT"
        if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = samples


def finalize_and_render(
    collection: bpy.types.Collection,
    output_dir: str,
    asset_name: str,
    resolution: tuple[int, int] = (1200, 1200),
    engine: str = "CYCLES",
    samples: int = 48,
    elevation_deg: float = 20.0,
    angles: Sequence[int] = (0, 90, 180, 270),
    margin_factor: float = 0.96,
) -> dict[str, str]:
    """
    Centraliza o objeto no chão, monta o estúdio, salva o .blend e renderiza
    as 4 vistas (0°, 90°, 180°, 270°). Retorna um dicionário com os caminhos gerados.
    """
    os.makedirs(output_dir, exist_ok=True)

    bmin, bmax = center_and_ground(collection)
    size = bmax - bmin
    center = (bmin + bmax) * 0.5
    radius = max(size.length * 0.5, 0.05)

    studio_col = create_collection("Studio")
    pivot, cam_obj = _build_studio(center, radius, studio_col)
    _configure_render(engine=engine, resolution=resolution, samples=samples)

    # Calcula distância ideal usando o FOV real da câmera
    fov = min(cam_obj.data.angle_x, cam_obj.data.angle_y)
    dist = (radius / math.sin(fov * 0.5)) * margin_factor
    elev = math.radians(elevation_deg)

    # Posição base da câmera em 0° (olhando de -Y para +Y, vendo a frente do objeto)
    cam_local = Vector((0.0, -dist * math.cos(elev), dist * math.sin(elev)))
    cam_obj.location = cam_local
    cam_obj.rotation_euler = (-cam_local).to_track_quat("-Z", "Y").to_euler()

    # Salva o arquivo .blend antes de renderizar
    blend_path = os.path.join(output_dir, f"{asset_name}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    outputs: dict[str, str] = {"blend": blend_path}
    scene = bpy.context.scene

    for deg in angles:
        # Gira o pivot em Z: 0° frente (-Y), 90° lateral direita (+X),
        # 180° traseira (+Y), 270° lateral esquerda (-X)
        pivot.rotation_euler = Euler((0.0, 0.0, math.radians(deg)), "XYZ")
        bpy.context.view_layer.update()

        img_path = os.path.join(output_dir, f"{deg:03d}.png")
        scene.render.filepath = img_path
        bpy.ops.render.render(write_still=True)
        outputs[f"{deg:03d}"] = img_path
        print(f"[studio_render] Renderizado: {img_path}")

    return outputs
