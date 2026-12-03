"""
Anima a posicao do Sol e da Lua das 4 Estacoes (Verao, Outono, Inverno e Primavera)
diretamente no Blender 3D (Casa_3D_Completa.blend) a partir dos 4 pontos do terreno,
renderizando quadros comparativos de insolacao e sombra 3D real.
"""

import bpy
import json
import math
import os
import sys
from mathutils import Vector

SEASONS = [
    ("01_Verao", "Verão (21/Dez)", -23.44, +18.5),
    ("02_Outono", "Outono (20/Mar)", 0.0, -4.0),
    ("03_Inverno", "Inverno (21/Jun)", +23.44, -23.0),
    ("04_Primavera", "Primavera (22/Set)", 0.0, +6.0),
]


def get_script_args():
    argv = sys.argv
    if "--" in argv:
        return argv[argv.index("--") + 1 :]
    return []


def compute_sun_vector(lat_deg, decl_deg, hour_solar, north_angle_deg=0.0):
    lat = math.radians(lat_deg)
    decl = math.radians(decl_deg)
    h_angle = math.radians((hour_solar - 12.0) * 15.0)
    sin_alt = max(-1.0, min(1.0, math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(h_angle)))
    alt = math.asin(sin_alt)
    v_east = -math.cos(decl) * math.sin(h_angle)
    v_north = math.sin(decl) * math.cos(lat) - math.cos(decl) * math.sin(lat) * math.cos(h_angle)
    az_true = (math.degrees(math.atan2(v_east, v_north)) + 360.0) % 360.0
    az_plan = math.radians((az_true - north_angle_deg + 360.0) % 360.0)
    return Vector((math.sin(az_plan) * math.cos(alt), math.cos(az_plan) * math.cos(alt), math.sin(alt)))


def main():
    args = get_script_args()
    if len(args) < 2:
        print("Uso: blender -b <Casa_3D_Completa.blend> -P animate_blender_sun_moon.py -- <project_spec.json> <out_dir>")
        sys.exit(1)

    spec_path, out_dir = os.path.abspath(args[0]), os.path.abspath(args[1])
    os.makedirs(out_dir, exist_ok=True)
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    sc = spec.get("site_coordinates", {})
    lat_deg = float(sc.get("latitude", -23.55))
    north_deg = float(sc.get("north_angle_deg", 0.0))
    lot_w = float(spec["lot"]["width"])
    lot_l = float(spec["lot"]["length"])

    scene = bpy.context.scene
    sun = bpy.data.objects.get("Sol_Principal")
    if sun is None:
        sdata = bpy.data.lights.new(name="Sol_Principal", type="SUN")
        sdata.use_shadow = True
        sun = bpy.data.objects.new(name="Sol_Principal", object_data=sdata)
        scene.collection.objects.link(sun)

    cam = bpy.data.objects.get("Cam_Estudo_Solar_3D")
    if cam is None:
        cdata = bpy.data.cameras.new("Cam_Estudo_Solar_3D")
        cdata.lens = 24.0
        cam = bpy.data.objects.new("Cam_Estudo_Solar_3D", cdata)
        scene.collection.objects.link(cam)
    cam.location = Vector((-6.0, -6.5, max(14.0, lot_l * 0.62)))
    cam.rotation_euler = (Vector((lot_w * 0.5, lot_l * 0.5, 1.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.image_settings.file_format = "PNG"

    frame = 1
    for s_key, s_label, decl_sun, decl_moon in SEASONS:
        for h_val, h_tag, is_moon in [(9.0, "09h_Manha", False), (15.5, "15h30_Tarde", False), (14.0, "22h_Lua_Cheia", True)]:
            vec = compute_sun_vector(lat_deg, decl_moon if is_moon else decl_sun, h_val, north_deg)
            sun.location = Vector((lot_w * 0.5, lot_l * 0.5, 0.0)) + vec * 25.0
            sun.rotation_euler = (-vec).to_track_quat("-Z", "Y").to_euler()
            sun.data.energy = 0.45 if is_moon else 4.2
            sun.data.color = (0.55, 0.72, 1.0) if is_moon else (1.0, 0.93, 0.82)
            sun.keyframe_insert(data_path="rotation_euler", frame=frame)
            sun.data.keyframe_insert(data_path="energy", frame=frame)
            sun.data.keyframe_insert(data_path="color", frame=frame)

            scene.frame_set(frame)
            out_p = os.path.join(out_dir, f"Blender_Sombra_{s_key}_{h_tag}.png")
            scene.render.filepath = out_p
            bpy.ops.render.render(write_still=True)
            print(f"[OK] Render 3D Sombra ({s_label} - {h_tag}): {out_p}")
            frame += 10

    bpy.ops.wm.save_mainfile()


if __name__ == "__main__":
    main()
