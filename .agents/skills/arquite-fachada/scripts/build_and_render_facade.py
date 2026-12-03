"""
Construtor e Renderizador 3D de Fachada Arquitetonica Contemporanea no Blender.
Le project_spec.json + Casa_3D_Completa.blend e cria a colecao '08_Fachada_e_Cobertura' com:
  - Platibandas escalonadas + pingadeiras metalicas pretas + laje de cobertura
  - Portico estruturado de garagem (pilares + viga frontal + pergolado apoiado)
  - Marquise/Moldura avancada na fachada principal
  - Painel ripado de madeira na entrada + revestimento em pedra natural
  - Arandelas cenicas duplo facho + balizadores de jardim
  - 3 Renders fotograficos: Frontal Diurna, Perspectiva 3/4 Diurna e Crepusculo Iluminada.
"""

import bpy
import json
import math
import os
import sys
from mathutils import Vector


def get_script_args():
    argv = sys.argv
    if "--" in argv:
        return argv[argv.index("--") + 1 :]
    return []


def ensure_collection(name):
    col = bpy.data.collections.get(name)
    if col is not None:
        # Limpa objetos antigos da colecao para reconstrucao limpa
        for obj in list(col.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        return col
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def make_pbr_mat(name, rgba, roughness=0.45, metallic=0.0, emission=None, emission_strength=0.0, bump_scale=0.0, bump_str=0.0):
    old = bpy.data.materials.get(name)
    if old:
        bpy.data.materials.remove(old, do_unlink=True)
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission_strength
        if bump_scale > 0.0 and bump_str > 0.0:
            tc = nodes.new("ShaderNodeTexCoord")
            noise = nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = bump_scale
            noise.inputs["Detail"].default_value = 8.0
            bump = nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bump_str
            bump.inputs["Distance"].default_value = 0.01
            links.new(tc.outputs["Object"], noise.inputs["Vector"])
            links.new(noise.outputs["Fac"], bump.inputs["Height"])
            links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mat.diffuse_color = rgba
    return mat


def make_facade_wood_mat(name, col1, col2):
    old = bpy.data.materials.get(name)
    if old:
        bpy.data.materials.remove(old, do_unlink=True)
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    bsdf.inputs["Roughness"].default_value = 0.34
    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.0, 2.0, 12.0)
    wave = nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 3.0
    wave.inputs["Distortion"].default_value = 4.0
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = col1
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = col2
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.20
    bump.inputs["Distance"].default_value = 0.01
    links.new(tc.outputs["Object"], mp.inputs["Vector"])
    links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(wave.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mat.diffuse_color = col1
    return mat


def add_box(name, x1, y1, z1, x2, y2, z2, mat, col, bevel=0.0):
    sx, sy, sz = abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)
    if sx < 1e-4 or sy < 1e-4 or sz < 1e-4:
        return None
    cx, cy, cz = (x1 + x2) * 0.5, (y1 + y2) * 0.5, (z1 + z2) * 0.5
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0.0:
        mod = obj.modifiers.new(name="Bevel", type="BEVEL")
        mod.width = bevel
        mod.segments = 2
    if mat:
        obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_arandela(name, x, y, z, col, mat_metal, mat_glow, lights_out):
    """Cria arandela arquitetonica de duplo facho (up/down) com pontos de luz quentes."""
    add_box(f"{name}_body", x - 0.045, y - 0.07, z - 0.14, x + 0.045, y, z + 0.14, mat_metal, col, bevel=0.005)
    add_box(f"{name}_glow_top", x - 0.035, y - 0.06, z + 0.135, x + 0.035, y - 0.01, z + 0.15, mat_glow, col)
    add_box(f"{name}_glow_bot", x - 0.035, y - 0.06, z - 0.15, x + 0.035, y - 0.01, z - 0.135, mat_glow, col)

    # Luz quente suave (up/down)
    for suffix, dz, rot_x in [("up", 0.18, math.radians(180)), ("down", -0.18, 0.0)]:
        ld = bpy.data.lights.new(name=f"{name}_light_{suffix}", type="SPOT")
        ld.energy = 85.0
        ld.color = (1.0, 0.80, 0.50)
        ld.spot_size = math.radians(68.0)
        ld.spot_blend = 0.65
        ld.use_shadow = False
        lo = bpy.data.objects.new(name=f"{name}_light_{suffix}", object_data=ld)
        lo.location = (x, y - 0.06, z + dz)
        lo.rotation_euler = (rot_x, 0.0, 0.0)
        col.objects.link(lo)
        lights_out.append(lo)


def set_world_sky(mode="manha"):
    """Configura World Shader para Manha, Tarde (Golden Hour) ou Noite."""
    scene = bpy.context.scene
    wname = f"Fachada_Sky_{mode}"
    world = bpy.data.worlds.get(wname) or bpy.data.worlds.new(wname)
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out_world = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")
    geom = nodes.new("ShaderNodeNewGeometry")
    vec_neg = nodes.new("ShaderNodeVectorMath")
    vec_neg.operation = "SCALE"
    vec_neg.inputs["Scale"].default_value = -1.0
    sep = nodes.new("ShaderNodeSeparateXYZ")
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "LINEAR"

    if mode == "manha":
        # Manha ensolarada: ceu azul claro fresco e horizonte luminoso
        bg.inputs["Strength"].default_value = 1.30
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.30, 0.52, 0.24, 1.0)
        ramp.color_ramp.elements[1].position = 0.72
        ramp.color_ramp.elements[1].color = (0.18, 0.50, 0.92, 1.0)
        ramp.color_ramp.elements.new(0.015).color = (0.82, 0.93, 1.00, 1.0)
        ramp.color_ramp.elements.new(0.24).color = (0.42, 0.74, 0.98, 1.0)
    elif mode == "tarde":
        # Tarde Golden Hour: horizonte quente dourado-pessego + topo azul-dourado
        bg.inputs["Strength"].default_value = 1.05
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.24, 0.40, 0.18, 1.0)
        ramp.color_ramp.elements[1].position = 0.68
        ramp.color_ramp.elements[1].color = (0.16, 0.34, 0.72, 1.0)
        ramp.color_ramp.elements.new(0.02).color = (0.98, 0.74, 0.46, 1.0)
        ramp.color_ramp.elements.new(0.18).color = (0.68, 0.68, 0.86, 1.0)
    else:
        # Noite / Blue Hour profundo para destacar iluminacao cenica da fachada
        bg.inputs["Strength"].default_value = 0.24
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.02, 0.05, 0.04, 1.0)
        ramp.color_ramp.elements[1].position = 0.65
        ramp.color_ramp.elements[1].color = (0.015, 0.035, 0.12, 1.0)
        ramp.color_ramp.elements.new(0.02).color = (0.12, 0.10, 0.16, 1.0)
        ramp.color_ramp.elements.new(0.18).color = (0.04, 0.08, 0.22, 1.0)

    links.new(geom.outputs["Incoming"], vec_neg.inputs[0])
    links.new(vec_neg.outputs["Vector"], sep.inputs["Vector"])
    links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bg.inputs["Color"])
    links.new(bg.outputs["Background"], out_world.inputs["Surface"])


def ensure_green_ground(spec):
    scene = bpy.context.scene
    lot_w = float(spec["lot"]["width"])
    lot_l = float(spec["lot"]["length"])
    if bpy.data.objects.get("Entorno_Chao_Verde") is None:
        col_lot = bpy.data.collections.get("01_Terreno_e_Muros") or scene.collection
        mat_g = bpy.data.materials.get("Grama_Natural_PBR") or make_pbr_mat(
            "Entorno_Gramado_Verde", (0.24, 0.48, 0.17, 1.0), roughness=0.85
        )
        add_box("Entorno_Chao_Verde", -180.0, -180.0, -0.12, lot_w + 180.0, lot_l + 180.0, -0.02, mat_g, col_lot)


def build_facade(spec, style="contemporanea"):
    col_fac = ensure_collection("08_Fachada_e_Cobertura")
    ensure_green_ground(spec)

    lot_w = float(spec["lot"]["width"])
    lot_l = float(spec["lot"]["length"])
    hb = spec["house_bounds"]
    rooms = {r["id"]: r for r in spec.get("rooms", [])}
    walls_h = [w for w in spec.get("walls_h", []) if not w.get("is_perimeter", False)]

    # Paleta de materiais por estilo
    if style == "minimalista":
        c_main = (0.96, 0.96, 0.95, 1.0)
        c_accent = (0.24, 0.25, 0.27, 1.0)
        c_stone = (0.76, 0.75, 0.72, 1.0)
    elif style == "tropical":
        c_main = (0.94, 0.91, 0.85, 1.0)
        c_accent = (0.42, 0.34, 0.26, 1.0)
        c_stone = (0.82, 0.74, 0.62, 1.0)
    else:  # contemporanea
        c_main = (0.95, 0.94, 0.91, 1.0)
        c_accent = (0.20, 0.22, 0.25, 1.0)
        c_stone = (0.74, 0.70, 0.64, 1.0)

    is_eco_brick = spec.get("wall_material") == "tijolo_ecologico"
    if is_eco_brick and bpy.data.materials.get("Parede_Tijolo_Ecologico"):
        mat_white = bpy.data.materials.get("Parede_Tijolo_Ecologico")
    else:
        mat_white = make_pbr_mat("Fachada_Reboco_Branco", c_main, roughness=0.52, bump_scale=24.0, bump_str=0.08)
    mat_graphite = make_pbr_mat("Fachada_Concreto_Grafite", c_accent, roughness=0.48, bump_scale=18.0, bump_str=0.14)
    mat_stone = make_pbr_mat("Fachada_Pedra_Filetada", c_stone, roughness=0.62, bump_scale=32.0, bump_str=0.35)
    mat_metal = make_pbr_mat("Fachada_Aluminio_Preto", (0.08, 0.09, 0.10, 1.0), roughness=0.25, metallic=0.85)
    mat_wood = make_facade_wood_mat("Fachada_Ripado_Freijo", (0.50, 0.30, 0.14, 1.0), (0.34, 0.19, 0.08, 1.0))
    mat_glow = make_pbr_mat(
        "Fachada_LED_Quente",
        (1.0, 0.90, 0.65, 1.0),
        roughness=0.1,
        emission=(1.0, 0.85, 0.55, 1.0),
        emission_strength=8.0,
    )

    Z_WALL_TOP = 2.96
    Z_PLAT_MAIN = 3.85
    Z_PLAT_SEC = 3.45

    # 1. Identifica a parede frontal mais avancada (menor Y) e a secundaria
    front_walls = sorted(walls_h, key=lambda w: w["y"])
    w_front = front_walls[0]  # Parede frontal principal (ex.: Sala de Estar)
    fy1 = w_front["y"]
    fx1, fx2 = w_front["x1"], w_front["x2"]
    ft = w_front.get("t", 0.15)

    # 2. Laje de Cobertura geral sobre a casa (oculta o ceu nos renders frontais)
    for rm in spec.get("rooms", []):
        if rm.get("is_indoor", True):
            add_box(
                f"Laje_{rm['id']}",
                rm["x1"] - 0.15,
                rm["y1"] - 0.15,
                Z_WALL_TOP,
                rm["x2"] + 0.15,
                rm["y2"] + 0.15,
                Z_WALL_TOP + 0.14,
                mat_white,
                col_fac,
            )

    # 3. Platibanda Principal Escalonada + Moldura/Marquise Contemporanea na Fachada Principal
    add_box("Platibanda_Frontal_Main", fx1 - 0.02, fy1 - 0.02, Z_WALL_TOP, fx2 + 0.02, fy1 + ft + 0.02, Z_PLAT_MAIN, mat_white, col_fac, bevel=0.008)
    add_box("Pingadeira_Frontal_Main", fx1 - 0.05, fy1 - 0.06, Z_PLAT_MAIN, fx2 + 0.05, fy1 + ft + 0.05, Z_PLAT_MAIN + 0.055, mat_metal, col_fac, bevel=0.004)

    # Marquise / Portico em Concreto Grafite avancando 0.48 m a frente da parede principal
    marq_y1 = fy1 - 0.48
    add_box("Marquise_Topo", fx1 - 0.08, marq_y1, Z_WALL_TOP + 0.05, fx2 + 0.04, fy1 + 0.02, Z_WALL_TOP + 0.34, mat_graphite, col_fac, bevel=0.01)
    add_box("Marquise_Aba_Esq", fx1 - 0.08, marq_y1, 0.04, fx1 + 0.10, fy1 + 0.02, Z_WALL_TOP + 0.05, mat_graphite, col_fac, bevel=0.01)
    # Forro amadeirado sob a marquise
    add_box("Marquise_Forro_Madeira", fx1 + 0.10, marq_y1 + 0.04, Z_WALL_TOP + 0.01, fx2 - 0.02, fy1, Z_WALL_TOP + 0.05, mat_wood, col_fac)

    # 4. Platibanda Secundaria (bloco recuado: cozinha/jantar)
    for w_sec in front_walls[1:]:
        if w_sec["y"] <= fy1 + 3.0 and w_sec["y"] > fy1 + 0.5:
            add_box(
                f"Platibanda_Sec_{w_sec['id']}",
                w_sec["x1"],
                w_sec["y"],
                Z_WALL_TOP,
                w_sec["x2"],
                w_sec["y"] + w_sec.get("t", 0.15),
                Z_PLAT_SEC,
                mat_white,
                col_fac,
                bevel=0.006,
            )
            add_box(
                f"Pingadeira_Sec_{w_sec['id']}",
                w_sec["x1"] - 0.03,
                w_sec["y"] - 0.04,
                Z_PLAT_SEC,
                w_sec["x2"] + 0.03,
                w_sec["y"] + w_sec.get("t", 0.15) + 0.04,
                Z_PLAT_SEC + 0.05,
                mat_metal,
                col_fac,
            )

    # 5. Portico Estruturado da Garagem (pilares + viga frontal apoiando o pergolado)
    gar_rm = rooms.get("garagem")
    if gar_rm:
        gx1, gy1, gx2, gy2 = gar_rm["x1"], gar_rm["y1"], gar_rm["x2"], gar_rm["y2"]
        beam_y = gy1 + 0.42
        z_beam = 2.75
        # 2 Pilares metalicos/grafite na frente da garagem apoiando a viga frontal
        add_box("Garagem_Pilar_Esq", gx1 - 0.02, beam_y - 0.08, 0.04, gx1 + 0.16, beam_y + 0.10, z_beam, mat_graphite, col_fac, bevel=0.008)
        add_box("Garagem_Pilar_Dir", gx2 - 0.16, beam_y - 0.08, 0.04, gx2 + 0.02, beam_y + 0.10, z_beam, mat_graphite, col_fac, bevel=0.008)
        # Viga frontal de amarracao + vigas laterais do pergolado
        add_box("Garagem_Viga_Frontal", gx1 - 0.06, beam_y - 0.10, z_beam - 0.18, gx2 + 0.06, beam_y + 0.12, z_beam + 0.18, mat_graphite, col_fac, bevel=0.008)
        add_box("Garagem_Viga_Lat_Esq", gx1 - 0.02, beam_y + 0.10, z_beam - 0.12, gx1 + 0.14, gy2, z_beam + 0.16, mat_graphite, col_fac, bevel=0.006)
        # Cobertura de vidro temperado sutil sobre o pergolado da garagem
        mat_glass = bpy.data.materials.get("Vidro_Temperado") or make_pbr_mat("Fachada_Vidro_Pergolado", (0.82, 0.93, 0.97, 0.25), roughness=0.05)
        add_box("Garagem_Vidro_Pergolado", gx1 + 0.05, beam_y, z_beam + 0.16, gx2 - 0.05, gy2, z_beam + 0.18, mat_glass, col_fac)

    # 6. Painel Ripado de Madeira ao lado da Porta de Entrada + Revestimento em Pedra
    entry_door = next((d for d in spec.get("doors", []) if d["wall_id"] == w_front["id"]), None)
    front_win = next((w for w in spec.get("windows", []) if w["wall_id"] == w_front["id"]), None)

    if entry_door:
        dx1 = entry_door["pos"]
        dx2 = dx1 + entry_door["width"]
        # Painel ripado entre a janela frontal e a porta (sem nunca cobrir a porta!)
        if front_win and dx2 <= front_win["pos"]:
            rip_x1 = dx2 + 0.04
            rip_x2 = front_win["pos"] - 0.04
        else:
            rip_x1 = max(fx1 + 0.15, (front_win["pos"] + front_win["width"] + 0.08) if front_win else (dx1 - 0.70))
            rip_x2 = dx1 - 0.04
        if rip_x2 - rip_x1 >= 0.22:
            rx = rip_x1
            idx = 0
            while rx < rip_x2 - 0.03:
                add_box(f"Fachada_Ripa_{idx}", rx, fy1 - 0.045, 0.06, rx + 0.035, fy1, Z_WALL_TOP + 0.02, mat_wood, col_fac, bevel=0.003)
                rx += 0.06
                idx += 1
        # Moldura preta da porta de entrada + folha pivotante fechada com puxador inox
        add_box("Porta_Entrada_Moldura_T", dx1 - 0.04, fy1 - 0.04, 2.16, dx2 + 0.04, fy1 + 0.01, 2.24, mat_metal, col_fac)
        add_box("Porta_Entrada_Pivotante", dx1 + 0.03, fy1 + 0.02, 0.07, dx2 - 0.03, fy1 + 0.08, 2.14, mat_wood, col_fac, bevel=0.006)
        add_box("Porta_Entrada_Puxador", dx2 - 0.14, fy1 - 0.03, 0.65, dx2 - 0.10, fy1 + 0.02, 1.55, mat_metal, col_fac, bevel=0.004)
        # Fita de LED quente (2700K) embutida sob a marquise frontal
        add_box("Marquise_LED_Strip", fx1 + 0.14, marq_y1 + 0.08, Z_WALL_TOP - 0.01, fx2 - 0.06, marq_y1 + 0.12, Z_WALL_TOP + 0.015, mat_glow, col_fac)

    # Revestimento em pedra natural no lado esquerdo da janela frontal (apenas se nao cobrir a porta)
    if front_win:
        wx1 = front_win["pos"]
        wx2 = wx1 + front_win["width"]
        door_blocks_left = entry_door and (entry_door["pos"] < wx1)
        if not door_blocks_left and wx1 - (fx1 + 0.12) >= 0.22:
            add_box("Fachada_Pedra_Esq", fx1 + 0.12, fy1 - 0.035, 0.06, wx1 - 0.04, fy1, Z_WALL_TOP, mat_stone, col_fac, bevel=0.005)
        # Moldura metalica preta projetada ao redor da janela frontal
        wsill = 0.06 + front_win.get("sill", 0.85)
        wtop = wsill + front_win.get("height", 1.25)
        add_box("Janela_Frontal_Mold_B", wx1 - 0.04, fy1 - 0.08, wsill - 0.04, wx2 + 0.04, fy1 + 0.02, wsill, mat_metal, col_fac)
        add_box("Janela_Frontal_Mold_T", wx1 - 0.04, fy1 - 0.08, wtop, wx2 + 0.04, fy1 + 0.02, wtop + 0.04, mat_metal, col_fac)
        add_box("Janela_Frontal_Mold_L", wx1 - 0.04, fy1 - 0.08, wsill, wx1, fy1 + 0.02, wtop, mat_metal, col_fac)
        add_box("Janela_Frontal_Mold_R", wx2, fy1 - 0.08, wsill, wx2 + 0.04, fy1 + 0.02, wtop, mat_metal, col_fac)

    # 7. Iluminacao Cenica (Arandelas Duplo Facho + Plafons LED na Garagem + Balizadores de Jardim)
    facade_lights = []
    if gar_rm:
        gx1, gy1, gx2, gy2 = gar_rm["x1"], gar_rm["y1"], gar_rm["x2"], gar_rm["y2"]
        add_arandela("Arandela_Gar_Esq", gx1 + 0.07, gy1 + 0.34, 1.65, col_fac, mat_metal, mat_glow, facade_lights)
        add_arandela("Arandela_Gar_Dir", gx2 - 0.07, gy1 + 0.34, 1.65, col_fac, mat_metal, mat_glow, facade_lights)
        # 2 Plafons / Perfis LED lineares (4000K) sob a cobertura da garagem iluminando piso e veiculo
        mat_gar_led = make_pbr_mat(
            "Garagem_LED_Neutro",
            (1.0, 0.98, 0.94, 1.0),
            roughness=0.1,
            emission=(1.0, 0.97, 0.92, 1.0),
            emission_strength=7.0,
        )
        gar_cx = (gx1 + gx2) * 0.5
        gar_w = gx2 - gx1
        gar_l = gy2 - gy1
        bar_hw = min(0.65, max(0.30, gar_w * 0.24))
        for g_i, frac_y in enumerate([0.34, 0.72]):
            gy_pos = gy1 + gar_l * frac_y
            add_box(f"Garagem_Plafon_{g_i}_frame", gar_cx - bar_hw - 0.02, gy_pos - 0.06, 2.69, gar_cx + bar_hw + 0.02, gy_pos + 0.06, 2.74, mat_metal, col_fac, bevel=0.003)
            add_box(f"Garagem_Plafon_{g_i}_diff", gar_cx - bar_hw, gy_pos - 0.045, 2.68, gar_cx + bar_hw, gy_pos + 0.045, 2.70, mat_gar_led, col_fac)
            ld = bpy.data.lights.new(name=f"Garagem_Ceiling_Light_{g_i}", type="AREA")
            ld.shape = "RECTANGLE"
            ld.size = bar_hw * 2.0
            ld.size_y = 0.22
            ld.energy = 140.0
            ld.color = (1.0, 0.98, 0.94)  # 4000K branco neutro funcional
            ld.use_shadow = False
            lo = bpy.data.objects.new(name=f"Garagem_Ceiling_Light_{g_i}", object_data=ld)
            lo.location = (gar_cx, gy_pos, 2.66)
            col_fac.objects.link(lo)
            facade_lights.append(lo)
    if entry_door:
        ax_ent = entry_door["pos"] - 0.25 if entry_door["pos"] - fx1 > 0.45 else fx2 - 0.15
        add_arandela("Arandela_Entrada", ax_ent, fy1 - 0.02, 1.72, col_fac, mat_metal, mat_glow, facade_lights)
    add_arandela("Arandela_Marquise", fx1 + 0.01, marq_y1, 1.72, col_fac, mat_metal, mat_glow, facade_lights)

    # Balizadores baixos de jardim no acesso social
    for b_i, by in enumerate([0.65, 1.65, 2.65]):
        bx = lot_w - 1.35
        add_box(f"Balizador_{b_i}_post", bx - 0.03, by - 0.03, 0.02, bx + 0.03, by + 0.03, 0.48, mat_metal, col_fac, bevel=0.004)
        add_box(f"Balizador_{b_i}_glow", bx - 0.025, by - 0.025, 0.42, bx + 0.025, by + 0.025, 0.47, mat_glow, col_fac)
        ld = bpy.data.lights.new(name=f"Balizador_Light_{b_i}", type="POINT")
        ld.energy = 18.0
        ld.color = (1.0, 0.82, 0.52)
        ld.use_shadow = False
        lo = bpy.data.objects.new(name=f"Balizador_Light_{b_i}", object_data=ld)
        lo.location = (bx, by, 0.46)
        col_fac.objects.link(lo)
        facade_lights.append(lo)

    return col_fac, facade_lights


def render_facade_views(spec, out_dir, col_fac, facade_lights):
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    lot_w = float(spec["lot"]["width"])

    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    if "BLENDER_EEVEE_NEXT" in engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in engines:
        scene.render.engine = "BLENDER_EEVEE"

    scene.render.resolution_x = 1440
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    def make_cam(name, loc, target, lens):
        old = bpy.data.objects.get(name)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_start = 0.15
        cd.clip_end = 350.0
        co = bpy.data.objects.new(name, cd)
        co.location = Vector(loc)
        co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        col_fac.objects.link(co)
        return co

    cam_left = make_cam("Cam_Fachada_Esquerda", (-2.80, -6.40, 2.25), (lot_w * 0.55, 4.20, 1.75), 25.0)
    cam_center = make_cam("Cam_Fachada_Centro", (lot_w * 0.50, -6.20, 1.85), (lot_w * 0.50, 3.80, 1.80), 26.0)
    cam_right = make_cam("Cam_Fachada_Direita", (lot_w + 2.80, -6.40, 2.25), (lot_w * 0.45, 4.20, 1.75), 25.0)

    cameras = [
        ("Esquerda", cam_left),
        ("Centro", cam_center),
        ("Direita", cam_right),
    ]

    # Guarda estado original dos Sois para alternar Manha, Tarde e Noite
    suns = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]
    orig_sun_state = {
        o.name: (o.data.energy, tuple(o.data.color), tuple(o.rotation_euler)) for o in suns
    }
    main_sun = next((o for o in suns if "Principal" in o.name), suns[0] if suns else None)

    # 3 Horarios x 3 Angulos (Esquerda, Centro, Direita) = 9 imagens
    periods = [
        {
            "key": "manha",
            "label": "Manha",
            "sun_energy": 4.2,
            "sun_color": (1.0, 0.97, 0.90),
            "sun_rot": (math.radians(48), math.radians(32), math.radians(-22)),  # Sol nascendo a Leste (direita)
            "fill_mul": 1.0,
            "spot_energy": 8.0,
            "point_energy": 4.0,
            "area_energy": 85.0,
        },
        {
            "key": "tarde",
            "label": "Tarde",
            "sun_energy": 3.8,
            "sun_color": (1.0, 0.78, 0.52),
            "sun_rot": (math.radians(64), math.radians(-38), math.radians(28)),  # Sol poente a Oeste (esquerda)
            "fill_mul": 0.65,
            "spot_energy": 55.0,
            "point_energy": 14.0,
            "area_energy": 160.0,
        },
        {
            "key": "noite",
            "label": "Noite",
            "sun_energy": 0.18,
            "sun_color": (0.45, 0.62, 0.95),  # Luar azulado sutil
            "sun_rot": (math.radians(52), math.radians(-20), math.radians(15)),
            "fill_mul": 0.08,
            "spot_energy": 210.0,
            "point_energy": 48.0,
            "area_energy": 280.0,
        },
    ]

    img_idx = 1
    for p in periods:
        set_world_sky(p["key"])
        for o in suns:
            if o == main_sun:
                o.data.energy = p["sun_energy"]
                o.data.color = p["sun_color"]
                o.rotation_euler = p["sun_rot"]
            else:
                o.data.energy = orig_sun_state[o.name][0] * p["fill_mul"]
        for lo in facade_lights:
            if lo.data.type == "SPOT":
                lo.data.energy = p["spot_energy"]
            elif lo.data.type == "AREA":
                lo.data.energy = p["area_energy"]
            else:
                lo.data.energy = p["point_energy"]

        for angle_label, cam in cameras:
            scene.camera = cam
            fname = f"Fachada_{img_idx:02d}_{angle_label}_{p['label']}.png"
            out_p = os.path.join(out_dir, fname)
            scene.render.filepath = out_p
            bpy.ops.render.render(write_still=True)
            print(f"[OK] Render {img_idx}/9 salvo: {out_p}")
            img_idx += 1

    # Restaura iluminacao diurna original antes de salvar o .blend
    set_world_sky("manha")
    for o in suns:
        e, c, r = orig_sun_state[o.name]
        o.data.energy = e
        o.data.color = c
        o.rotation_euler = r
    for lo in facade_lights:
        lo.data.energy = 25.0


def main():
    args = get_script_args()
    flags = {a for a in args if a.startswith("--")}
    pos_args = [a for a in args if not a.startswith("--")]

    style = "contemporanea"
    for i, a in enumerate(args):
        if a == "--style" and i + 1 < len(args):
            style = args[i + 1]
            if style in pos_args:
                pos_args.remove(style)

    if len(pos_args) < 2:
        print(
            "Uso: blender -b <Casa_3D_Completa.blend> -P build_and_render_facade.py -- "
            "<project_spec.json> <pasta_saida_fachada> [--style contemporanea|minimalista|tropical] [--save-blend]"
        )
        sys.exit(1)

    spec_path, out_dir = os.path.abspath(pos_args[0]), os.path.abspath(pos_args[1])
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    col_fac, facade_lights = build_facade(spec, style=style)
    render_facade_views(spec, out_dir, col_fac, facade_lights)

    if "--save-blend" in flags:
        bpy.ops.wm.save_mainfile()
        print("[OK] Colecao 08_Fachada_e_Cobertura salva no .blend principal!")
    else:
        proj_dir = os.path.dirname(out_dir)
        out_blend = os.path.join(proj_dir, "08_3D_modelo_fachada.blend")
        bpy.ops.wm.save_as_mainfile(filepath=out_blend)
        print("[OK] Arquivo Blender com Fachada salvo em:", out_blend)


if __name__ == "__main__":
    main()
