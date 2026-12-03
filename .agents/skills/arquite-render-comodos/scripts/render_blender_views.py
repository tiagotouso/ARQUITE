import bpy
import datetime
import json
import math
import os
import re
import sys
from mathutils import Vector


def get_script_args():
    argv = sys.argv
    if "--" in argv:
        return argv[argv.index("--") + 1 :]
    return []


def slugify(text):
    text = str(text or "").strip().lower()
    replacements = {
        "á": "a", "à": "a", "ã": "a", "â": "a",
        "é": "e", "ê": "e",
        "í": "i",
        "ó": "o", "ô": "o", "õ": "o",
        "ú": "u", "ü": "u",
        "ç": "c",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_") or "ambiente"


def setup_lighting_and_world(spec):
    scene = bpy.context.scene

    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    if "BLENDER_EEVEE_NEXT" in engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in engines:
        scene.render.engine = "BLENDER_EEVEE"
    else:
        scene.render.engine = "CYCLES"
        scene.cycles.samples = 48

    scene.render.resolution_x = 1440
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    # Sunny Blue Sky + Green Horizon World Shader (Replaces dark/black background)
    world = bpy.data.worlds.get("Arquitetura_Sky_Azul_Verde") or bpy.data.worlds.new("Arquitetura_Sky_Azul_Verde")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out_world = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.25

    geom = nodes.new("ShaderNodeNewGeometry")
    vec_neg = nodes.new("ShaderNodeVectorMath")
    vec_neg.operation = "SCALE"
    vec_neg.inputs["Scale"].default_value = -1.0

    sep = nodes.new("ShaderNodeSeparateXYZ")
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "LINEAR"
    # Z <= 0.0: verde de horizonte (chao); Z > 0.0: bruma clara -> azul celeste -> azul ceu diurno
    e0 = ramp.color_ramp.elements[0]
    e0.position = 0.0
    e0.color = (0.28, 0.50, 0.22, 1.0)
    e1 = ramp.color_ramp.elements[1]
    e1.position = 0.72
    e1.color = (0.16, 0.46, 0.88, 1.0)
    e_hor = ramp.color_ramp.elements.new(0.015)
    e_hor.color = (0.76, 0.90, 0.99, 1.0)
    e_mid = ramp.color_ramp.elements.new(0.22)
    e_mid.color = (0.36, 0.68, 0.96, 1.0)

    links.new(geom.outputs["Incoming"], vec_neg.inputs[0])
    links.new(vec_neg.outputs["Vector"], sep.inputs["Vector"])
    links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bg.inputs["Color"])
    links.new(bg.outputs["Background"], out_world.inputs["Surface"])

    # Ensure Extended Green Ground exists around the lot (prevents black void in aerial shots)
    lot = spec.get("lot", {"width": 10.0, "length": 20.0})
    lot_w = float(lot.get("width", 10.0))
    lot_l = float(lot.get("length", 20.0))
    if bpy.data.objects.get("Entorno_Chao_Verde") is None:
        col_lot = bpy.data.collections.get("01_Terreno_e_Muros") or scene.collection
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(lot_w * 0.5, lot_l * 0.5, -0.07),
        )
        ground_obj = bpy.context.active_object
        ground_obj.name = "Entorno_Chao_Verde"
        ground_obj.scale = (lot_w + 360.0, lot_l + 360.0, 0.10)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for c in list(ground_obj.users_collection):
            c.objects.unlink(ground_obj)
        col_lot.objects.link(ground_obj)
        grass_mat = bpy.data.materials.get("Grama_Natural_PBR")
        if grass_mat is None:
            grass_mat = bpy.data.materials.new("Entorno_Gramado_Verde")
            grass_mat.use_nodes = True
            bsdf = next((n for n in grass_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.24, 0.48, 0.17, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.85
        ground_obj.data.materials.append(grass_mat)

    # Reutiliza colecao de iluminacao/cameras sem duplicar luzes em re-renders parciais
    col_light = bpy.data.collections.get("06_Iluminacao_e_Cameras")
    if col_light is None:
        col_light = bpy.data.collections.new("06_Iluminacao_e_Cameras")
        scene.collection.children.link(col_light)
    else:
        # Remove apenas luzes antigas geradas automaticamente para recriar com calibracao limpa
        for obj in list(col_light.objects):
            if obj.type == "LIGHT":
                bpy.data.objects.remove(obj, do_unlink=True)

    # Main Golden Afternoon Sun Light (with shadows enabled)
    sun_data = bpy.data.lights.new(name="Sol_Principal", type="SUN")
    sun_data.energy = 4.2
    sun_data.color = (1.0, 0.94, 0.84)
    sun_data.use_shadow = True
    sun_obj = bpy.data.objects.new(name="Sol_Principal", object_data=sun_data)
    sun_obj.location = (2.0, 10.0, 12.0)
    sun_obj.rotation_euler = (math.radians(44), math.radians(-28), math.radians(25))
    col_light.objects.link(sun_obj)

    # Secondary Sky Fill Sun (shadowless to avoid Eevee shadow buffer overflow)
    fill_data = bpy.data.lights.new(name="Luz_Preenchimento", type="SUN")
    fill_data.energy = 1.3
    fill_data.color = (0.85, 0.93, 1.0)
    fill_data.use_shadow = False
    fill_obj = bpy.data.objects.new(name="Luz_Preenchimento", object_data=fill_data)
    fill_obj.location = (8.0, 10.0, 12.0)
    fill_obj.rotation_euler = (math.radians(-35), math.radians(32), math.radians(-15))
    col_light.objects.link(fill_obj)

    # Ceiling Area Lights per Indoor Room + Covered Spaces (Garage, Gourmet, Veranda)
    for rm in spec.get("rooms", []):
        rid_l = str(rm.get("id", "")).lower()
        rname_l = str(rm.get("name", "")).lower()
        is_garage = ("garag" in rid_l) or ("garag" in rname_l)
        is_covered_ext = is_garage or any(k in rid_l for k in ("gourmet", "varanda", "sacada", "churras"))
        if not rm.get("is_indoor", True) and not is_covered_ext:
            continue
        cx = (rm["x1"] + rm["x2"]) / 2.0
        cy = (rm["y1"] + rm["y2"]) / 2.0
        w = rm["x2"] - rm["x1"]
        h = rm["y2"] - rm["y1"]
        area = w * h

        if is_garage:
            # 2 Neutral-White (4000K) Linear LED Ceiling Lights distributed along the garage bay
            y_positions = [rm["y1"] + h * 0.32, rm["y1"] + h * 0.70] if h >= w else [cy]
            x_positions = [cx] if h >= w else [rm["x1"] + w * 0.32, rm["x1"] + w * 0.70]
            per_energy = max(130.0, (area * 18.0) / max(1, len(y_positions) * len(x_positions)))
            g_idx = 0
            for gx in x_positions:
                for gy in y_positions:
                    ldata = bpy.data.lights.new(name=f"Luz_Garagem_{g_idx}", type="AREA")
                    ldata.shape = "RECTANGLE"
                    ldata.size = min(w, h) * 0.45
                    ldata.size_y = max(0.35, min(w, h) * 0.14)
                    ldata.energy = per_energy
                    ldata.color = (1.0, 0.98, 0.94)  # 4000K branco neutro funcional
                    ldata.use_shadow = False
                    lobj = bpy.data.objects.new(name=f"Luz_Garagem_{g_idx}", object_data=ldata)
                    lobj.location = (gx, gy, 2.68)
                    col_light.objects.link(lobj)
                    g_idx += 1
        else:
            ldata = bpy.data.lights.new(name=f"Luz_{rm['id']}", type="AREA")
            ldata.energy = max(95.0, area * 16.5)
            ldata.color = (1.0, 0.94, 0.85)
            ldata.size = min(w, h) * 0.55
            ldata.use_shadow = False
            lobj = bpy.data.objects.new(name=f"Luz_{rm['id']}", object_data=ldata)
            lobj.location = (cx, cy, 2.75)
            col_light.objects.link(lobj)

    # Outdoor Area Fill Lights adapted dynamically to lot dimensions
    lot_cx = lot_w * 0.5
    for name, lx, ly, lz, energy, size in [
        ("Luz_Jardim_Fundos", lot_cx, lot_l * 0.85, 5.5, 420.0, 5.5),
        ("Luz_Area_Lazer", lot_w * 0.30, lot_l * 0.58, 4.5, 340.0, 4.5),
        ("Luz_Jardim_Frontal", lot_cx, 2.5, 5.5, 340.0, 4.5),
    ]:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.color = (1.0, 0.95, 0.86)
        ldata.size = size
        ldata.use_shadow = False
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = (lx, ly, lz)
        col_light.objects.link(lobj)

    return col_light


def add_aimed_camera(name, loc, target, lens, col, clip_start=0.15, clip_end=350.0):
    existing = bpy.data.objects.get(name)
    if existing and existing.type == "CAMERA":
        bpy.data.objects.remove(existing, do_unlink=True)

    cam_data = bpy.data.cameras.new(name=name)
    cam_data.lens = float(lens)
    cam_data.clip_start = float(clip_start)
    cam_data.clip_end = float(clip_end)
    cam_obj = bpy.data.objects.new(name=name, object_data=cam_data)
    cam_obj.location = Vector(loc)

    direction = Vector(target) - Vector(loc)
    rot_quat = direction.to_track_quat("-Z", "Y")
    cam_obj.rotation_euler = rot_quat.to_euler()

    col.objects.link(cam_obj)
    return cam_obj


def build_dynamic_views(spec):
    """
    Gera cameras arquitetonicas inteligentes organizadas por pasta de ambiente conforme o mapa
    (project_spec.json):
      renders/<NN>_<ambiente>/<NN>_<ambiente>.png
      renders/<NN>_<ambiente>/camera.json
    """
    lot = spec.get("lot", {"width": 10.0, "length": 20.0})
    lot_w = float(lot.get("width", 10.0))
    lot_l = float(lot.get("length", 20.0))
    rooms = {r["id"]: r for r in spec.get("rooms", [])}

    # Preserva views calibradas se for o projeto legado 10x20
    if "jardim_relaxante" in rooms and lot_l <= 20.5:
        return [
            {"room_id": "vista_geral", "room_name": "Casa Humanizada — Vista Geral", "folder": "01_vista_geral", "filename": "01_vista_geral.png", "name": "Cam_Vista_Geral", "loc": (-4.5, -5.5, 11.8), "target": (5.2, 10.5, 1.0), "lens": 26.0, "clip_start": 0.5},
            {"room_id": "jardim_relaxante", "room_name": "Jardim e Local Relaxante", "folder": "02_jardim_relaxante", "filename": "02_jardim_relaxante.png", "name": "Cam_Jardim_Relaxante", "loc": (8.55, 19.35, 3.10), "target": (3.40, 16.60, 0.65), "lens": 19.0, "clip_start": 0.25},
            {"room_id": "sala_estar_jantar", "room_name": "Sala de Estar e Jantar", "folder": "03_sala_estar_jantar", "filename": "03_sala_estar_jantar.png", "name": "Cam_Sala", "loc": (6.15, 5.42, 1.65), "target": (7.65, 7.65, 0.95), "lens": 18.0, "clip_start": 0.15},
            {"room_id": "cozinha", "room_name": "Cozinha", "folder": "04_cozinha", "filename": "04_cozinha.png", "name": "Cam_Cozinha", "loc": (5.05, 5.45, 1.65), "target": (3.10, 7.10, 0.95), "lens": 18.0, "clip_start": 0.15},
            {"room_id": "quarto_01_casal", "room_name": "Quarto 01 — Casal", "folder": "05_quarto_01_casal", "filename": "05_quarto_01_casal.png", "name": "Cam_Quarto_01", "loc": (6.12, 11.58, 1.65), "target": (7.85, 13.30, 0.90), "lens": 18.0, "clip_start": 0.15},
            {"room_id": "quarto_02", "room_name": "Quarto 02", "folder": "06_quarto_02", "filename": "06_quarto_02.png", "name": "Cam_Quarto_02", "loc": (5.32, 11.58, 1.65), "target": (3.45, 13.15, 0.90), "lens": 18.0, "clip_start": 0.15},
            {"room_id": "banheiro_social", "room_name": "Banheiro Social", "folder": "07_banheiro_social", "filename": "07_banheiro_social.png", "name": "Cam_Banheiro", "loc": (7.08, 9.58, 1.68), "target": (7.95, 10.65, 0.95), "lens": 16.0, "clip_start": 0.12},
            {"room_id": "area_servico", "room_name": "Área de Serviço e Jardim Lateral", "folder": "08_area_servico", "filename": "08_area_servico.png", "name": "Cam_Servico", "loc": (4.42, 9.55, 1.65), "target": (3.30, 10.75, 0.90), "lens": 17.0, "clip_start": 0.15},
            {"room_id": "garagem_fachada", "room_name": "Garagem e Fachada Frontal", "folder": "09_garagem_fachada", "filename": "09_garagem_fachada.png", "name": "Cam_Garagem_Fachada", "loc": (4.80, -3.20, 2.40), "target": (5.80, 5.20, 1.35), "lens": 24.0, "clip_start": 0.30},
        ]

    views = [
        {
            "room_id": "vista_geral",
            "room_name": "Casa Humanizada — Vista Geral",
            "folder": "01_vista_geral",
            "filename": "01_vista_geral.png",
            "name": "Cam_Vista_Geral",
            "loc": (-5.5, -5.5, max(12.5, lot_l * 0.56)),
            "target": (lot_w * 0.5, lot_l * 0.5, 1.0),
            "lens": 24.0,
            "clip_start": 0.5,
        },
        {
            "room_id": "garagem_fachada",
            "room_name": "Garagem e Fachada Frontal",
            "folder": "02_garagem_fachada",
            "filename": "02_garagem_fachada.png",
            "name": "Cam_Garagem_Fachada",
            "loc": (lot_w * 0.52, -4.20, 2.45),
            "target": (lot_w * 0.52, 5.20, 1.35),
            "lens": 22.0,
            "clip_start": 0.25,
        },
    ]

    # Area de Lazer / Gourmet & Piscina ou Ofuro se existirem
    if "patio_ofuro" in rooms:
        po = rooms["patio_ofuro"]
        views.append({
            "room_id": "patio_ofuro",
            "room_name": "Área Gourmet e Ofurô",
            "folder": "03_area_gourmet_ofuro",
            "filename": "03_area_gourmet_ofuro.png",
            "name": "Cam_Gourmet_Ofuro",
            "loc": (po["x1"] + 0.35, po["y1"] - 0.60, 2.35),
            "target": (po["x2"] - 1.15, po["y2"] - 1.25, 0.70),
            "lens": 19.0,
            "clip_start": 0.20,
        })
    elif "area_gourmet" in rooms or "patio_piscina" in rooms:
        views.append({
            "room_id": "area_gourmet_piscina",
            "room_name": "Área Gourmet e Piscina",
            "folder": "03_area_gourmet_piscina",
            "filename": "03_area_gourmet_piscina.png",
            "name": "Cam_Gourmet_Piscina",
            "loc": (4.65, 10.65, 2.55),
            "target": (1.85, 15.60, 0.75),
            "lens": 19.0,
            "clip_start": 0.20,
        })

    # Gera 1 pasta + 1 camera segura para cada comodo interno principal conforme a ordem do mapa
    idx = len(views) + 1
    skip_ids = {"corredor_intimo", "hall_suite", "estar_recuo", "corredor_central"}
    all_furn = spec.get("furniture", [])
    for rm in spec.get("rooms", []):
        if not rm.get("is_indoor", True) or rm["id"] in skip_ids:
            continue
        x1, y1, x2, y2 = rm["x1"], rm["y1"], rm["x2"], rm["y2"]
        w, d = x2 - x1, y2 - y1
        if w < 1.1 or d < 1.1:
            continue
        mx, my = min(0.32, w * 0.18), min(0.32, d * 0.18)
        tall_furn = [
            f for f in all_furn
            if f.get("room") == rm["id"] and float(f.get("height", 0.0)) >= 1.15
        ]
        targ_xy = ((x1 + x2) * 0.50, (y1 + y2) * 0.50)

        def point_clear_score(px, py):
            min_dist = 99.0
            for f in tall_furn:
                fx1, fy1, fx2, fy2 = f["x1"], f["y1"], f["x2"], f["y2"]
                dx = max(fx1 - px, 0.0, px - fx2)
                dy = max(fy1 - py, 0.0, py - fy2)
                dist = (dx * dx + dy * dy) ** 0.5
                if fx1 - 0.12 <= px <= fx2 + 0.12 and fy1 - 0.12 <= py <= fy2 + 0.12:
                    return -10.0
                min_dist = min(min_dist, dist)
            for t in (0.20, 0.38):
                rx = px + (targ_xy[0] - px) * t
                ry = py + (targ_xy[1] - py) * t
                for f in tall_furn:
                    if f["x1"] <= rx <= f["x2"] and f["y1"] <= ry <= f["y2"]:
                        min_dist -= 2.0
            return min_dist

        candidates = [
            (x1 + mx, y1 + my),
            (x2 - mx, y1 + my),
            (x2 - mx, y2 - my),
            (x1 + mx, y2 - my),
            ((x1 + x2) * 0.5, y1 + my),
            ((x1 + x2) * 0.5, y2 - my),
            (x1 + mx, (y1 + y2) * 0.5),
            (x2 - mx, (y1 + y2) * 0.5),
        ]
        best_xy = max(candidates, key=lambda c: point_clear_score(c[0], c[1]))
        loc = (round(best_xy[0], 3), round(best_xy[1], 3), 1.62)
        targ = (round(targ_xy[0], 3), round(targ_xy[1], 3), 0.92)
        safe_id = slugify(rm["id"])
        folder_name = f"{idx:02d}_{safe_id}"
        views.append({
            "room_id": rm["id"],
            "room_name": rm.get("name", rm["id"]),
            "room_bounds": {"x1": x1, "y1": y1, "x2": x2, "y2": y2},
            "folder": folder_name,
            "filename": f"{folder_name}.png",
            "name": f"Cam_{safe_id}",
            "loc": loc,
            "target": targ,
            "lens": 16.5 if min(w, d) < 1.8 else 18.0,
            "clip_start": 0.12,
        })
        idx += 1

    return views


def set_roof_solar_visibility(visible):
    """Oculta placa solar e cobertura (07_Cobertura) nas vistas de corte interno / sem telhado completo."""
    col_roof = bpy.data.collections.get("07_Cobertura")
    if col_roof:
        col_roof.hide_render = not visible
        col_roof.hide_viewport = not visible
        for o in col_roof.objects:
            o.hide_render = not visible
            o.hide_viewport = not visible
    for o in bpy.data.objects:
        if any(k in o.name.lower() for k in ("usina_solar", "painel_solar", "solar_pv")):
            o.hide_render = not visible
            o.hide_viewport = not visible


def parse_cli_options(args):
    """
    Argumentos suportados:
      <project_spec.json> <out_dir> [--only id1,id2] [--use-saved-cameras]
    """
    positional = []
    only_filters = []
    use_saved_cameras = False

    i = 0
    while i < len(args):
        a = args[i]
        if a == "--only" and i + 1 < len(args):
            raw = args[i + 1]
            only_filters.extend([slugify(x) for x in raw.split(",") if x.strip()])
            i += 2
        elif a == "--use-saved-cameras":
            use_saved_cameras = True
            i += 1
        else:
            positional.append(a)
            i += 1

    return positional, only_filters, use_saved_cameras


def matches_only_filter(view, only_filters):
    if not only_filters:
        return True
    candidates = {
        slugify(view.get("room_id", "")),
        slugify(view.get("folder", "")),
        slugify(view.get("room_name", "")),
        slugify(os.path.splitext(view.get("filename", ""))[0]),
    }
    for flt in only_filters:
        if any(flt == c or flt in c for c in candidates if c):
            return True
    return False


def build_camera_metadata(view, cam_obj, scene, has_full_roof):
    rot_deg = [round(math.degrees(a), 3) for a in cam_obj.rotation_euler]
    return {
        "room_id": view.get("room_id"),
        "room_name": view.get("room_name"),
        "room_bounds": view.get("room_bounds"),
        "folder": view["folder"],
        "image_file": view["filename"],
        "camera_name": cam_obj.name,
        "location": [round(float(v), 4) for v in view["loc"]],
        "target": [round(float(v), 4) for v in view["target"]],
        "rotation_euler_deg": rot_deg,
        "lens_mm": float(cam_obj.data.lens),
        "clip_start": float(cam_obj.data.clip_start),
        "clip_end": float(cam_obj.data.clip_end),
        "resolution": [int(scene.render.resolution_x), int(scene.render.resolution_y)],
        "engine": str(scene.render.engine),
        "has_full_roof": bool(has_full_roof),
        "rendered_at": datetime.datetime.now().isoformat(timespec="seconds"),
    }


def render_all_views(spec_path, out_dir, only_filters=None, use_saved_cameras=False):
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    os.makedirs(out_dir, exist_ok=True)
    col_light = setup_lighting_and_world(spec)
    scene = bpy.context.scene
    views = build_dynamic_views(spec)

    # Nas fotos de corte interno / por cima sem telhado completo, ocultar placa solar e 07_Cobertura
    has_full_roof = bpy.data.collections.get("08_Fachada_e_Cobertura") is not None
    set_roof_solar_visibility(visible=has_full_roof)

    index_path = os.path.abspath(os.path.join(out_dir, "cameras_index.json"))
    existing_index = {}
    if os.path.exists(index_path):
        try:
            with open(index_path, "r", encoding="utf-8") as idx_f:
                old_data = json.load(idx_f)
                for item in old_data.get("views", []):
                    if item.get("folder"):
                        existing_index[item["folder"]] = item
        except Exception:
            existing_index = {}

    rendered_count = 0
    for v in views:
        if not matches_only_filter(v, only_filters or []):
            continue

        room_dir = os.path.abspath(os.path.join(out_dir, v["folder"]))
        os.makedirs(room_dir, exist_ok=True)
        cam_json_path = os.path.join(room_dir, "camera.json")

        # Se --use-saved-cameras estiver ativo e ja existir camera.json, reaproveita loc/target/lens exatos
        if use_saved_cameras and os.path.exists(cam_json_path):
            try:
                with open(cam_json_path, "r", encoding="utf-8") as cf:
                    saved = json.load(cf)
                if "location" in saved and "target" in saved:
                    v["loc"] = tuple(saved["location"])
                    v["target"] = tuple(saved["target"])
                    v["lens"] = float(saved.get("lens_mm", v["lens"]))
                    v["clip_start"] = float(saved.get("clip_start", v["clip_start"]))
                    print(f"[INFO] Reaproveitando camera salva: {cam_json_path}")
            except Exception as e:
                print(f"[WARN] Falha ao ler {cam_json_path}, usando camera calculada: {e}")

        cam = add_aimed_camera(v["name"], v["loc"], v["target"], v["lens"], col_light, v["clip_start"])
        scene.camera = cam

        out_path = os.path.join(room_dir, v["filename"])
        if os.path.exists(out_path):
            try:
                os.remove(out_path)
            except OSError:
                pass

        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)

        cam_meta = build_camera_metadata(v, cam, scene, has_full_roof)
        with open(cam_json_path, "w", encoding="utf-8") as cf:
            json.dump(cam_meta, cf, indent=2, ensure_ascii=False)

        existing_index[v["folder"]] = {
            **cam_meta,
            "relative_image_path": f"{v['folder']}/{v['filename']}",
            "relative_camera_json": f"{v['folder']}/camera.json",
        }
        rendered_count += 1
        print(f"[OK] Render salvo em pasta do ambiente: {out_path}")
        print(f"[OK] Posicao da camera salva em: {cam_json_path}")

    # Salva indice consolidado na raiz de renders/
    ordered_views = [existing_index[k] for k in sorted(existing_index.keys())]
    index_payload = {
        "project_name": spec.get("project_name", ""),
        "updated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "total_views": len(ordered_views),
        "views": ordered_views,
    }
    with open(index_path, "w", encoding="utf-8") as idx_f:
        json.dump(index_payload, idx_f, indent=2, ensure_ascii=False)

    # Restaura visibilidade de 07_Cobertura ao salvar, para que a fachada com telhado completo a exiba
    set_roof_solar_visibility(visible=True)
    bpy.ops.wm.save_mainfile()
    print(f"[OK] Concluido! {rendered_count} ambiente(s) renderizado(s). Indice salvo em: {index_path}")


if __name__ == "__main__":
    raw_args = get_script_args()
    positional, only_filters, use_saved = parse_cli_options(raw_args)
    if len(positional) < 2:
        print(
            "Uso: blender -b <house.blend> -P render_blender_views.py -- "
            "<project_spec.json> <out_dir> [--only suite_01,cozinha] [--use-saved-cameras]"
        )
        sys.exit(1)
    render_all_views(positional[0], positional[1], only_filters=only_filters, use_saved_cameras=use_saved)
