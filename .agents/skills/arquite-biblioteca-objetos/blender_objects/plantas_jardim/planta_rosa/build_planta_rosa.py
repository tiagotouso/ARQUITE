"""
Planta Rosa — Roseira Ornamental em Vaso de Cerâmica (0.58m x 0.58m x 0.78m)
Vaso cerâmico torneado com prato coletor, terra escura, caules lenhosos curvados,
folhas compostas em verde-escuro e rosas detalhadas com múltiplas camadas de pétalas
em espiral (vermelho-carmim e rosa-veludo) e sépalas verdes.
"""

from __future__ import annotations

import math
import os
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


def create_curved_petal(
    name: str,
    width: float,
    height: float,
    cup_depth: float,
    curl_back: float,
    col,
    mat,
) -> bpy.types.Object:
    """Cria uma pétala de rosa curvada em taça com borda superior levemente dobrada para fora."""
    bm = bmesh.new()
    nx, nz = 6, 7
    verts_grid = []
    for iz in range(nz + 1):
        v = iz / nz  # 0 = base, 1 = ponta superior
        # Largura da pétala (estreita na base, arredondada e larga perto do topo)
        w_factor = math.sin(v * math.pi * 0.85) ** 0.72 * (1.0 - 0.12 * (v ** 3))
        row = []
        for ix in range(nx + 1):
            u = (ix / nx) * 2.0 - 1.0  # -1 .. +1
            x = u * (width * 0.5) * max(w_factor, 0.12)
            # Curvatura em taça ao longo de X + curvatura para fora no topo
            cup = (1.0 - u * u) * cup_depth * math.sin(v * math.pi)
            out_curl = (v ** 2.6) * curl_back
            y = -cup + out_curl
            z = v * height + (1.0 - abs(u)) * 0.004 * math.sin(v * math.pi)
            row.append(bm.verts.new((x, y, z)))
        verts_grid.append(row)

    for iz in range(nz):
        for ix in range(nx):
            bm.faces.new((
                verts_grid[iz][ix],
                verts_grid[iz][ix + 1],
                verts_grid[iz + 1][ix + 1],
                verts_grid[iz + 1][ix],
            ))

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    sr.link_to_collection(obj, col)
    solid = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    solid.thickness = 0.0022
    solid.offset = 0.0
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)
    return obj


def create_rose_head(
    prefix: str,
    center: Vector,
    tilt_euler: tuple[float, float, float],
    scale: float,
    col,
    petal_outer_mat,
    petal_inner_mat,
    sepal_mat,
) -> None:
    """Monta uma rosa completa com 3 anéis de pétalas em espiral + cálice/sépalas verdes."""
    rot_m = Euler(tilt_euler, "XYZ").to_matrix().to_4x4()

    # Miolo enrolado central (botão interno)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.014 * scale, location=center + (rot_m @ Vector((0, 0, 0.018 * scale))))
    core = bpy.context.active_object
    core.name = f"{prefix}_Core"
    core.scale = (0.85, 0.85, 1.35)
    core.rotation_euler = tilt_euler
    sr.link_to_collection(core, col)
    sr.smooth_object(core)
    sr.assign_material(core, petal_inner_mat)

    # 3 camadas concêntricas de pétalas (interna fechada, média semiaberta, externa aberta)
    layers = [
        (5, 0.011 * scale, 0.030 * scale, 0.036 * scale, 0.008 * scale, 0.005 * scale, 14.0, petal_inner_mat, 0.0),
        (7, 0.018 * scale, 0.044 * scale, 0.046 * scale, 0.010 * scale, 0.013 * scale, 30.0, petal_outer_mat, 28.0),
        (8, 0.024 * scale, 0.056 * scale, 0.052 * scale, 0.011 * scale, 0.022 * scale, 50.0, petal_outer_mat, 14.0),
    ]

    for l_idx, (count, rad, pw, ph, cup, curl, open_deg, p_mat, phase_deg) in enumerate(layers):
        for i in range(count):
            ang = math.radians(phase_deg + i * (360.0 / count))
            local_pos = Vector((math.cos(ang) * rad, math.sin(ang) * rad, 0.004 * scale * l_idx))
            # Rotacionar pétala em torno de Z para apontar para fora e inclinar para abrir
            local_rot = (
                Matrix.Rotation(ang - math.pi * 0.5, 4, "Z")
                @ Matrix.Rotation(math.radians(-open_deg), 4, "X")
            )
            world_mat = Matrix.Translation(center) @ rot_m @ Matrix.Translation(local_pos) @ local_rot

            petal = create_curved_petal(
                f"{prefix}_P{l_idx}_{i}",
                width=pw,
                height=ph,
                cup_depth=cup,
                curl_back=curl,
                col=col,
                mat=p_mat,
            )
            petal.matrix_world = world_mat

    # Cálice / receptáculo verde na base da flor
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.016 * scale, location=center + (rot_m @ Vector((0, 0, -0.008 * scale))))
    calyx = bpy.context.active_object
    calyx.name = f"{prefix}_Calyx"
    calyx.scale = (1.0, 1.0, 0.85)
    calyx.rotation_euler = tilt_euler
    sr.link_to_collection(calyx, col)
    sr.smooth_object(calyx)
    sr.assign_material(calyx, sepal_mat)

    # 5 sépalas pontiagudas sob a rosa
    for s_idx in range(5):
        ang = math.radians(s_idx * 72.0 + 18.0)
        local_pos = Vector((math.cos(ang) * 0.015 * scale, math.sin(ang) * 0.015 * scale, -0.004 * scale))
        local_rot = (
            Matrix.Rotation(ang - math.pi * 0.5, 4, "Z")
            @ Matrix.Rotation(math.radians(-105.0), 4, "X")
        )
        sepal = create_curved_petal(
            f"{prefix}_Sepal_{s_idx}",
            width=0.014 * scale,
            height=0.036 * scale,
            cup_depth=0.002 * scale,
            curl_back=0.006 * scale,
            col=col,
            mat=sepal_mat,
        )
        sepal.matrix_world = Matrix.Translation(center) @ rot_m @ Matrix.Translation(local_pos) @ local_rot


def add_rose_leaf(name: str, pos: Vector, yaw: float, pitch: float, scale: float, col, mat) -> None:
    """Cria um folíolo oval pontiagudo de roseira com leve dobra central."""
    bm = bmesh.new()
    pts = [
        (0.0, 0.0, 0.0),
        (-0.016, 0.020, 0.003),
        (0.0, 0.022, -0.001),
        (0.016, 0.020, 0.003),
        (-0.019, 0.048, 0.004),
        (0.0, 0.050, 0.0),
        (0.019, 0.048, 0.004),
        (0.0, 0.076, -0.005),
    ]
    v = [bm.verts.new((x * scale, y * scale, z * scale)) for x, y, z in pts]
    bm.faces.new((v[0], v[2], v[1]))
    bm.faces.new((v[0], v[3], v[2]))
    bm.faces.new((v[1], v[2], v[5], v[4]))
    bm.faces.new((v[2], v[3], v[6], v[5]))
    bm.faces.new((v[4], v[5], v[7]))
    bm.faces.new((v[5], v[6], v[7]))

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    sr.link_to_collection(obj, col)
    solid = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    solid.thickness = 0.002
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)

    obj.location = pos
    obj.rotation_euler = (math.radians(pitch), 0.0, yaw)


def build_curved_stem(prefix: str, points: list[Vector], r_base: float, r_top: float, col, mat) -> None:
    n = len(points) - 1
    for i in range(n):
        t = (i + 0.5) / n
        r = r_base * (1.0 - t) + r_top * t
        hc.add_tube(f"{prefix}_Seg_{i}", points[i], points[i + 1], r, col, mat, vertices=12)


def build(col, pal) -> None:
    # Materiais exclusivos da roseira
    mat_rose_red = sr.make_ceramic("Rose_Petal_Red", color=(0.72, 0.04, 0.11, 1.0), roughness=0.42, coat_weight=0.14)
    mat_rose_deep = sr.make_ceramic("Rose_Petal_Deep", color=(0.48, 0.015, 0.06, 1.0), roughness=0.48, coat_weight=0.10)
    mat_rose_pink = sr.make_ceramic("Rose_Petal_Pink", color=(0.86, 0.18, 0.34, 1.0), roughness=0.42, coat_weight=0.14)
    mat_rose_pink_in = sr.make_ceramic("Rose_Petal_Pink_In", color=(0.68, 0.08, 0.22, 1.0), roughness=0.46, coat_weight=0.10)
    mat_stem = sr.make_ceramic("Rose_Stem_Green", color=(0.12, 0.28, 0.09, 1.0), roughness=0.58, coat_weight=0.05)
    mat_leaf = sr.make_ceramic("Rose_Leaf_Dark", color=(0.08, 0.24, 0.07, 1.0), roughness=0.34, coat_weight=0.22)
    mat_pot = sr.make_ceramic("Rose_Pot_Cream", color=(0.84, 0.79, 0.72, 1.0), roughness=0.36, coat_weight=0.25)

    # 1. Prato coletor + Vaso de cerâmica creme torneado com borda grossa
    saucer_profile = [
        (0.0, 0.0), (0.125, 0.0), (0.145, 0.022), (0.138, 0.026), (0.118, 0.009), (0.0, 0.009),
    ]
    hc.create_lathe_mesh("Pot_Saucer", saucer_profile, 40, col, mat_pot)

    pot_profile = [
        (0.0, 0.010),
        (0.105, 0.010),
        (0.135, 0.12),
        (0.158, 0.24),
        (0.168, 0.275),
        (0.175, 0.285),
        (0.175, 0.310),
        (0.155, 0.312),
        (0.148, 0.280),
        (0.125, 0.250),
    ]
    hc.create_lathe_mesh("Rose_Pot", pot_profile, 48, col, mat_pot)

    # Terra escura no topo do vaso
    hc.add_cylinder("Pot_Soil", (0.0, 0.0, 0.272), 0.148, 0.028, col, pal["soil"], vertices=36)

    # 2. Caules principais, folhas e 7 rosas em alturas e direções variadas
    stems_spec = [
        # (topo_x, topo_y, topo_z, tilt_deg, scale, is_pink)
        (0.00, -0.02, 0.72, (12, 0, 0), 1.15, False),
        (-0.14, -0.09, 0.63, (22, -16, 20), 1.05, True),
        (0.15, -0.07, 0.65, (20, 18, -15), 1.08, False),
        (-0.12, 0.12, 0.64, (-20, -14, 140), 1.02, False),
        (0.13, 0.11, 0.60, (-22, 16, -135), 0.98, True),
        (0.01, -0.17, 0.52, (34, 4, 5), 0.92, True),
        (-0.02, 0.18, 0.54, (-30, -4, 175), 0.95, False),
    ]

    for idx, (tx, ty, tz, tilt_deg, sc_f, is_pink) in enumerate(stems_spec):
        p0 = Vector((tx * 0.20, ty * 0.20, 0.27))
        p1 = Vector((tx * 0.55, ty * 0.55, 0.27 + (tz - 0.27) * 0.42))
        p2 = Vector((tx * 0.88, ty * 0.88, 0.27 + (tz - 0.27) * 0.78))
        p3 = Vector((tx, ty, tz))
        build_curved_stem(f"Stem_{idx}", [p0, p1, p2, p3], 0.0075, 0.0042, col, mat_stem)

        # Folhas ao longo de cada caule (2 nós por caule, 3 folíolos por nó)
        for node_i, node_p in enumerate((p1, p2)):
            base_yaw = math.atan2(ty, tx) - math.pi * 0.5 + (node_i * 1.6 + idx * 0.9)
            for lf_i, d_ang in enumerate((-0.55, 0.0, 0.55)):
                add_rose_leaf(
                    f"Leaf_{idx}_{node_i}_{lf_i}",
                    node_p + Vector((0.0, 0.0, -0.01 * lf_i)),
                    yaw=base_yaw + d_ang,
                    pitch=28.0 + node_i * 8.0,
                    scale=0.95 + (0.15 if lf_i == 1 else 0.0),
                    col=col,
                    mat=mat_leaf,
                )

        # Cabeça da rosa no topo
        tilt_rad = tuple(math.radians(a) for a in tilt_deg)
        create_rose_head(
            f"Rose_{idx}",
            center=p3,
            tilt_euler=tilt_rad,
            scale=sc_f,
            col=col,
            petal_outer_mat=mat_rose_pink if is_pink else mat_rose_red,
            petal_inner_mat=mat_rose_pink_in if is_pink else mat_rose_deep,
            sepal_mat=mat_stem,
        )

    # 3. Folhagem de preenchimento na base (próximo à terra do vaso)
    for b_idx in range(10):
        ang = math.radians(b_idx * 36.0)
        pos = Vector((math.cos(ang) * 0.075, math.sin(ang) * 0.075, 0.305 + (b_idx % 2) * 0.035))
        add_rose_leaf(f"Base_Leaf_{b_idx}", pos, yaw=ang - math.pi * 0.5, pitch=38.0, scale=1.15, col=col, mat=mat_leaf)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Planta_Rosa")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "planta_rosa", elevation_deg=22.0)


if __name__ == "__main__":
    main()
