import bpy
import json
import math
import os
import sys
from mathutils import Vector


def get_args():
    argv = sys.argv
    if "--" in argv:
        return argv[argv.index("--") + 1 :]
    return []


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(t):
    # Quintic smootherstep (C2 continuous) for zero vertical/horizontal jerk
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def ease_out_cubic(t):
    # Slow-motion ease-out deceleration for final return to front facade
    return 1.0 - (1.0 - t) ** 3


def check_camera_clearance(scene, loc_vec, tgt_vec, min_dist=0.75):
    """5-ray physical raycast anti-obstruction check to prevent close-up shots of doors, wardrobes or walls."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    fwd = (tgt_vec - loc_vec).normalized()
    up = Vector((0.0, 0.0, 1.0))
    right = fwd.cross(up)
    if right.length < 1e-4:
        right = Vector((1.0, 0.0, 0.0))
    else:
        right.normalize()
    up_cam = right.cross(fwd).normalized()

    dirs = [
        fwd,
        (fwd + right * 0.25).normalized(),
        (fwd - right * 0.25).normalized(),
        (fwd + up_cam * 0.15).normalized(),
        (fwd - up_cam * 0.15).normalized(),
    ]
    min_hit = 999.0
    for d in dirs:
        hit, hit_loc, _, _, _, _ = scene.ray_cast(depsgraph, loc_vec + d * 0.05, d, distance=min_dist + 0.25)
        if hit:
            dist = (hit_loc - loc_vec).length
            if dist < min_hit:
                min_hit = dist
    return min_hit >= min_dist, min_hit


def setup_fast_eevee(res_x=1280, res_y=720, samples=8):
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = eng
            break
        except Exception:
            pass
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 95
    if hasattr(scene, "eevee"):
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = samples
        if hasattr(scene.eevee, "use_raytracing"):
            scene.eevee.use_raytracing = False
    scene.view_settings.view_transform = (
        "AgX"
        if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items]
        else "Filmic"
    )
    scene.view_settings.exposure = 0.0


def set_daylight():
    scene = bpy.context.scene
    if not scene.world:
        scene.world = bpy.data.worlds.new("World")
    scene.world.use_nodes = True
    nt = scene.world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.48, 0.74, 0.98, 1.0)
    bg.inputs["Strength"].default_value = 1.2
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    for obj in list(bpy.data.objects):
        if obj.type == "LIGHT":
            bpy.data.objects.remove(obj, do_unlink=True)

    sun_data = bpy.data.lights.new("Sol_Tour", type="SUN")
    sun_data.energy = 4.0
    sun_data.color = (1.0, 0.97, 0.92)
    sun_obj = bpy.data.objects.new("Sol_Tour", sun_data)
    sun_obj.rotation_euler = (math.radians(48), math.radians(15), math.radians(-38))
    scene.collection.objects.link(sun_obj)

    # Soft interior fill lights (shadow disabled on fill lights to avoid shadow buffer overflow & keep speed high)
    for i, (lx, ly, lz, pwr) in enumerate([
        (3.3, 8.7, 2.65, 95.0), (6.7, 8.4, 2.65, 95.0),
        (3.3, 13.3, 2.65, 110.0), (6.8, 14.9, 2.65, 80.0),
        (4.2, 17.5, 2.65, 90.0), (3.4, 8.4, 5.75, 110.0),
        (6.8, 7.6, 5.75, 90.0), (3.2, 12.0, 5.75, 100.0),
        (3.3, 17.4, 5.75, 100.0), (6.7, 17.4, 5.75, 100.0),
    ]):
        ld = bpy.data.lights.new(f"Fill_Tour_{i}", type="POINT")
        ld.energy = pwr
        ld.color = (1.0, 0.96, 0.90)
        if hasattr(ld, "use_shadow"):
            ld.use_shadow = False
        lo = bpy.data.objects.new(f"Fill_Tour_{i}", ld)
        lo.location = (lx, ly, lz)
        scene.collection.objects.link(lo)


def set_col_vis(names, visible):
    for n in names:
        c = bpy.data.collections.get(n)
        if c:
            c.hide_render = not visible
            c.hide_viewport = not visible


def render_multifloor_cache(out_dir, fps=24):
    """
    Single-pass 3D render cache for multi-floor houses / sobrados:
    1. Floor 1 (Terreo) indoor/outdoor walkthrough
    2. Floor 2 (Superior) indoor walkthrough
    3. 360 Orbit of Floor 1 (Open cutaway - upper floors & roof hidden)
    4. 360 Orbit of Floor 2 (Open cutaway - roof hidden)
    5. 360 Orbit of Complete House with Roof (All visible)
    """
    os.makedirs(out_dir, exist_ok=True)
    setup_fast_eevee(1280, 720, samples=8)
    set_daylight()

    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("Multifloor_Tour_Cam")
    cam_data.lens = 22
    cam_data.clip_start = 0.05
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new("Multifloor_Tour_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    upper_cols = ["02_Superior_Paredes_e_Pisos", "03_Superior_Portas_e_Janelas", "04_Superior_Mobilia"]
    roof_cols = ["08_Fachada_e_Cobertura", "07_Cobertura"]

    # Walkthrough segments: (dur_s, lens, p0, p1, t0, t1, floor, phase, title, subtitle)
    # Strict rules: constant Z per segment (zero vertical jitter), separate take per room (never cross dividing walls/wardrobes)
    walk_segments = [
        # --- 1o PISO (TERREO) ---
        (2.5, 22, (2.40, 7.20, 1.55), (4.10, 8.55, 1.55), (6.40, 9.00, 1.28), (7.10, 8.60, 1.28),
         "terreo", "walk_p1", "1o PISO — SALA DE ESTAR E JANTAR", "Conceito Aberto Integrado com Escada Moderna em U"),
        (2.5, 20, (4.55, 14.90, 1.55), (3.15, 12.25, 1.55), (2.15, 12.40, 1.20), (2.40, 14.60, 1.20),
         "terreo", "walk_p1", "1o PISO — COZINHA INTEGRADA", "Bancada em L, Ilha Gourmet e Acesso a Area Gourmet"),
        (2.5, 21, (2.05, 18.85, 1.65), (7.80, 22.80, 1.65), (5.50, 17.20, 1.25), (3.80, 18.40, 1.25),
         "terreo", "walk_p1", "1o PISO — AREA GOURMET, PISCINA E LAZER", "Pergolado, Deck Cumaru, Piscina e Banheiro de Lazer"),
        # --- 2o PISO (SUPERIOR) ---
        (2.5, 20, (5.35, 9.75, 4.68), (4.20, 7.45, 4.68), (2.55, 8.15, 4.30), (2.25, 8.35, 4.30),
         "superior", "walk_p2", "2o PISO — SUITE MASTER (CASAL)", "Cama Queen, Varanda em Balanco e Tijolinho Aparente"),
        (2.0, 18, (6.20, 8.20, 4.68), (7.05, 7.95, 4.68), (7.90, 7.10, 4.38), (7.90, 7.55, 4.38),
         "superior", "walk_p2", "2o PISO — CLOSET MASTER", "Marcenaria Aberta em L com Divisorias e Cabideiros"),
        (2.0, 20, (4.50, 10.65, 4.68), (3.95, 11.45, 4.68), (2.45, 12.15, 4.30), (2.35, 12.40, 4.30),
         "superior", "walk_p2", "2o PISO — SUITE 02", "Privacidade, Conforto e Banheiro Exclusivo"),
        # Separate safe takes for each single bedroom (NEVER cross dividing wall/wardrobe between bedrooms!)
        (2.0, 20, (4.05, 16.05, 4.68), (3.55, 16.55, 4.68), (2.25, 18.20, 4.30), (2.25, 18.00, 4.30),
         "superior", "walk_p2", "2o PISO — QUARTO DE SOLTEIRO 01", "Cama, Escrivaninha de Estudos e Guarda-Roupa Planejado"),
        (2.0, 20, (5.95, 16.05, 4.68), (6.45, 16.55, 4.68), (7.75, 18.20, 4.30), (7.75, 18.00, 4.30),
         "superior", "walk_p2", "2o PISO — QUARTO DE SOLTEIRO 02", "Layout Simetrico com Vista para a Piscina"),
    ]

    meta = []
    frame_idx = 0

    # Ensure all floors & roof visible during interior walkthrough
    set_col_vis(upper_cols, True)
    set_col_vis(roof_cols, True)
    scene.render.filepath = os.path.join(os.path.abspath(out_dir), "frame_#####.jpg")

    walk_start = frame_idx
    for dur, lens, p0, p1, t0, t1, fl, phase, title, sub in walk_segments:
        n_f = int(round(dur * fps))
        for k in range(n_f):
            u = smoothstep(k / max(1, n_f - 1))
            loc_v = Vector((lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u), p0[2]))  # Locked constant Z
            tgt_v = Vector((lerp(t0[0], t1[0], u), lerp(t0[1], t1[1], u), t0[2]))  # Locked constant target Z
            cam_obj.location = loc_v
            cam_obj.rotation_euler = (tgt_v - loc_v).to_track_quat("-Z", "Y").to_euler()
            cam_data.lens = lens
            cam_obj.keyframe_insert(data_path="location", frame=frame_idx)
            cam_obj.keyframe_insert(data_path="rotation_euler", frame=frame_idx)
            cam_data.keyframe_insert(data_path="lens", frame=frame_idx)
            meta.append({
                "frame": frame_idx, "file": f"frame_{frame_idx:05d}.jpg",
                "x": loc_v.x, "y": loc_v.y, "tx": tgt_v.x, "ty": tgt_v.y,
                "floor": fl, "phase": phase, "title": title, "subtitle": sub,
            })
            frame_idx += 1

    scene.frame_start = walk_start
    scene.frame_end = frame_idx - 1
    bpy.ops.render.render(animation=True)

    # --- PROGRESSIVE 360 ORBITS AT 0.8x SPEED ---
    # 0.8x speed => 225 frames = 9.375s per full 360 orbit at 24 FPS (1.6 deg/frame, ultra-smooth, constant Z)
    n_orbit = 225
    orbits = [
        # Orbit 1: 1o Piso Aberto (hide upper floors + roof)
        ("orbit_360_p1", "terreo", False, False, (5.0, 12.5, 1.2), 14.5, 12.0, 28,
         "VISTA 360° — 1o PISO (PAVIMENTO TERREO)", "Corte Aberto 360° (0.8x): Garagem, Salas, Cozinha, Gourmet e Piscina"),
        # Orbit 2: 2o Piso Aberto (show upper floors, hide roof)
        ("orbit_360_p2", "superior", True, False, (5.0, 12.5, 4.0), 14.5, 14.0, 28,
         "VISTA 360° — 2o PISO (PAVIMENTO SUPERIOR)", "Corte Aberto 360° (0.8x): 2 Suites, Closet, 2 Quartos de Solteiro e Varanda"),
        # Orbit 3: Casa Completa com Telhado (show everything)
        ("orbit_360_roof", "terreo", True, True, (5.0, 12.5, 3.2), 16.5, 12.5, 28,
         "VISTA 360° — CASA COMPLETA COM TELHADO", "Sobrado em Tijolinho Aparente e Muro de Bloco de Cimento (10x25m)"),
    ]

    last_orbit_loc = None
    last_orbit_tgt = None
    for phase, fl, show_upper, show_roof, center, radius, z_cam, lens, title, sub in orbits:
        set_col_vis(upper_cols, show_upper)
        set_col_vis(roof_cols, show_roof)
        cx, cy, cz = center
        orb_start = frame_idx
        for k in range(n_orbit):
            # Start from front-left 3/4 (-120 deg) and complete full 360 deg at constant angular speed
            ang = math.radians(-120.0 + (360.0 * k / n_orbit))
            lx = cx + radius * math.cos(ang)
            ly = cy + radius * math.sin(ang)
            loc_v = Vector((lx, ly, z_cam))
            tgt_v = Vector((cx, cy, cz))
            cam_obj.location = loc_v
            cam_obj.rotation_euler = (tgt_v - loc_v).to_track_quat("-Z", "Y").to_euler()
            cam_data.lens = lens
            cam_obj.keyframe_insert(data_path="location", frame=frame_idx)
            cam_obj.keyframe_insert(data_path="rotation_euler", frame=frame_idx)
            cam_data.keyframe_insert(data_path="lens", frame=frame_idx)
            meta.append({
                "frame": frame_idx, "file": f"frame_{frame_idx:05d}.jpg",
                "x": lx, "y": ly, "tx": cx, "ty": cy,
                "floor": fl, "phase": phase, "title": title, "subtitle": sub,
            })
            last_orbit_loc = loc_v
            last_orbit_tgt = tgt_v
            frame_idx += 1
        scene.frame_start = orb_start
        scene.frame_end = frame_idx - 1
        bpy.ops.render.render(animation=True)

    # --- FINAL SLOW-MOTION RETURN TO FRONT FACADE ---
    # Smoothly descends from end of 360 roof orbit back to hero front facade in slow motion (84 frames = 3.5s)
    set_col_vis(upper_cols, True)
    set_col_vis(roof_cols, True)
    front_hero_loc = Vector((5.0, -8.5, 2.3))
    front_hero_tgt = Vector((5.0, 5.5, 3.3))
    n_return = 84
    ret_start = frame_idx
    for k in range(n_return):
        u = ease_out_cubic(k / max(1, n_return - 1))
        loc_v = last_orbit_loc.lerp(front_hero_loc, u)
        tgt_v = last_orbit_tgt.lerp(front_hero_tgt, u)
        cam_obj.location = loc_v
        cam_obj.rotation_euler = (tgt_v - loc_v).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = 26
        cam_obj.keyframe_insert(data_path="location", frame=frame_idx)
        cam_obj.keyframe_insert(data_path="rotation_euler", frame=frame_idx)
        cam_data.keyframe_insert(data_path="lens", frame=frame_idx)
        meta.append({
            "frame": frame_idx, "file": f"frame_{frame_idx:05d}.jpg",
            "x": loc_v.x, "y": loc_v.y, "tx": tgt_v.x, "ty": tgt_v.y,
            "floor": "terreo", "phase": "final_front_slowmo",
            "title": "FACHADA PRINCIPAL — ENCERRAMENTO",
            "subtitle": "Sobrado Moderno em Tijolinho Aparente e Bloco de Cimento (10x25m)",
        })
        frame_idx += 1
    scene.frame_start = ret_start
    scene.frame_end = frame_idx - 1
    bpy.ops.render.render(animation=True)

    # Restore full visibility
    set_col_vis(upper_cols, True)
    set_col_vis(roof_cols, True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)

    with open(os.path.join(out_dir, "tour_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f)
    print(f"[OK] Cache Multi-Pavimento 24 FPS concluido: {frame_idx} frames em {out_dir}")


if __name__ == "__main__":
    args = get_args()
    out_cache = args[0] if args else "_render_cache_3d"
    render_multifloor_cache(out_cache, fps=24)
