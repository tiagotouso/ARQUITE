"""
Exemplo de referência da skill arquite-biblioteca-objetos:
Caneca de cerâmica artesanal com pires, alça ergonômica, anel de base e colher de inox.
Gera .blend + 4 fotos (0°, 90°, 180°, 270°).
"""

from __future__ import annotations

import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

# Importa o helper studio_render.py da pasta scripts/ da skill
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_SCRIPTS = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "scripts"))
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

import studio_render as sr  # noqa: E402


def create_lathe_mesh(
    name: str,
    profile_rz: list[tuple[float, float]],
    segments: int = 64,
    col: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Cria uma malha por revolução a partir de uma lista de pontos (raio, z)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()

    rings = []
    for r, z in profile_rz:
        if r <= 1e-6:
            v = bm.verts.new((0.0, 0.0, z))
            rings.append([v])
        else:
            ring = []
            for i in range(segments):
                ang = (2.0 * math.pi * i) / segments
                ring.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), z)))
            rings.append(ring)

    for idx in range(len(rings) - 1):
        r0 = rings[idx]
        r1 = rings[idx + 1]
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
    if col is not None:
        col.objects.link(obj)
    else:
        bpy.context.scene.collection.objects.link(obj)
    return obj


def build_mug_set(col: bpy.types.Collection) -> None:
    # Materiais
    mat_ceramic = sr.make_ceramic("Ceramic_Cream", color=(0.88, 0.83, 0.75, 1.0), roughness=0.14)
    mat_rim = sr.make_ceramic("Ceramic_Rim_Terracotta", color=(0.48, 0.25, 0.16, 1.0), roughness=0.22)
    mat_coffee = sr.make_ceramic("Coffee_Liquid", color=(0.06, 0.025, 0.012, 1.0), roughness=0.05, coat_weight=0.9)
    mat_steel = sr.make_metal("Spoon_Stainless", color=(0.82, 0.83, 0.85, 1.0), roughness=0.14, brushed=False)

    # 1. Pires de cerâmica (diâmetro ~15 cm, altura ~2 cm)
    saucer_profile = [
        (0.0, 0.002),
        (0.036, 0.002),
        (0.040, 0.000),  # anel de apoio no chão
        (0.045, 0.000),
        (0.048, 0.003),
        (0.068, 0.012),
        (0.076, 0.019),  # borda externa
        (0.075, 0.021),
        (0.072, 0.021),  # lábio superior
        (0.062, 0.013),
        (0.044, 0.007),  # rebaixo central para encaixe da caneca
        (0.038, 0.006),
        (0.0, 0.006),
    ]
    saucer = create_lathe_mesh("Saucer", saucer_profile, segments=72, col=col)
    sr.add_subsurf(saucer, levels=1, render_levels=2)
    sr.smooth_object(saucer)
    sr.assign_material(saucer, mat_ceramic)

    # 2. Corpo da caneca (apoiado no rebaixo do pires em z=0.006)
    z0 = 0.0065
    mug_profile = [
        (0.0, z0 + 0.003),
        (0.031, z0 + 0.003),
        (0.034, z0 + 0.000),  # pé da caneca
        (0.037, z0 + 0.000),
        (0.039, z0 + 0.006),
        (0.042, z0 + 0.025),  # leve bojo orgânico
        (0.043, z0 + 0.055),
        (0.042, z0 + 0.088),
        (0.043, z0 + 0.095),  # lábio levemente aberto
        (0.041, z0 + 0.097),
        (0.0385, z0 + 0.095),  # parede interna
        (0.0375, z0 + 0.055),
        (0.036, z0 + 0.016),
        (0.030, z0 + 0.010),
        (0.0, z0 + 0.009),
    ]
    mug = create_lathe_mesh("Mug_Body", mug_profile, segments=72, col=col)
    sr.add_subsurf(mug, levels=1, render_levels=2)
    sr.smooth_object(mug)
    sr.assign_material(mug, mat_ceramic)

    # 3. Friso decorativo terracota na borda da caneca
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.0412,
        minor_radius=0.0022,
        major_segments=72,
        minor_segments=16,
        location=(0.0, 0.0, z0 + 0.0958),
    )
    rim = bpy.context.active_object
    rim.name = "Mug_Rim_Accent"
    sr.link_to_collection(rim, col)
    sr.smooth_object(rim)
    sr.assign_material(rim, mat_rim)

    # 4. Café dentro da caneca (superfície levemente côncava com menisco)
    coffee_profile = [
        (0.0, z0 + 0.080),
        (0.032, z0 + 0.080),
        (0.0375, z0 + 0.0815),
        (0.0382, z0 + 0.080),
        (0.0382, z0 + 0.075),
        (0.0, z0 + 0.075),
    ]
    coffee = create_lathe_mesh("Coffee_Surface", coffee_profile, segments=64, col=col)
    sr.smooth_object(coffee)
    sr.assign_material(coffee, mat_coffee)

    # 5. Alça ergonômica em +X (perfil ovalado suave via Bezier)
    curve_data = bpy.data.curves.new("Mug_Handle_Curve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.resolution_u = 24
    curve_data.bevel_depth = 0.0062
    curve_data.bevel_resolution = 10
    curve_data.use_fill_caps = True

    spline = curve_data.splines.new("BEZIER")
    pts = [
        (Vector((0.039, 0.0, z0 + 0.078)), Vector((0.032, 0.0, z0 + 0.080)), Vector((0.058, 0.0, z0 + 0.082))),
        (Vector((0.071, 0.0, z0 + 0.056)), Vector((0.072, 0.0, z0 + 0.072)), Vector((0.070, 0.0, z0 + 0.038))),
        (Vector((0.038, 0.0, z0 + 0.024)), Vector((0.058, 0.0, z0 + 0.020)), Vector((0.030, 0.0, z0 + 0.026))),
    ]
    spline.bezier_points.add(len(pts) - 1)
    for i, (co, hl, hr) in enumerate(pts):
        bp = spline.bezier_points[i]
        bp.co = co
        bp.handle_left = hl
        bp.handle_right = hr

    handle = bpy.data.objects.new("Mug_Handle", curve_data)
    col.objects.link(handle)
    handle.scale = (1.0, 0.72, 1.0)  # seção levemente achatada para conforto
    sr.assign_material(handle, mat_ceramic)

    # 6. Colher de inox apoiada sobre a aba do pires (lado frontal-esquerdo)
    # Concha da colher
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.011, location=(-0.056, -0.020, 0.020))
    bowl = bpy.context.active_object
    bowl.name = "Spoon_Bowl"
    sr.link_to_collection(bowl, col)
    bowl.scale = (1.35, 0.82, 0.24)
    bowl.rotation_euler = (math.radians(8), math.radians(-14), math.radians(-38))
    sr.smooth_object(bowl)
    sr.assign_material(bowl, mat_steel)

    # Cabo da colher (apoiado acima da borda do pires sem atravessá-lo)
    spoon_curve = bpy.data.curves.new("Spoon_Handle_Curve", type="CURVE")
    spoon_curve.dimensions = "3D"
    spoon_curve.bevel_depth = 0.0020
    spoon_curve.bevel_resolution = 6
    spoon_curve.use_fill_caps = True
    sp = spoon_curve.splines.new("BEZIER")
    sp.bezier_points.add(1)
    sp.bezier_points[0].co = Vector((-0.048, -0.026, 0.021))
    sp.bezier_points[0].handle_left = Vector((-0.056, -0.020, 0.020))
    sp.bezier_points[0].handle_right = Vector((-0.028, -0.042, 0.022))
    sp.bezier_points[1].co = Vector((0.020, -0.072, 0.024))
    sp.bezier_points[1].handle_left = Vector((0.000, -0.060, 0.023))
    sp.bezier_points[1].handle_right = Vector((0.032, -0.078, 0.025))

    spoon_handle = bpy.data.objects.new("Spoon_Handle", spoon_curve)
    col.objects.link(spoon_handle)
    sr.assign_material(spoon_handle, mat_steel)


def main() -> None:
    out_dir = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.join(SCRIPT_DIR, "output_mug")
    sr.reset_scene()
    col = sr.create_collection("Coffee_Mug_Set")
    build_mug_set(col)
    sr.finalize_and_render(
        collection=col,
        output_dir=out_dir,
        asset_name="coffee_mug_set",
        resolution=(1024, 1024),
        engine="CYCLES",
        samples=32,
        elevation_deg=22.0,
        angles=(0, 90, 180, 270),
    )


if __name__ == "__main__":
    main()
