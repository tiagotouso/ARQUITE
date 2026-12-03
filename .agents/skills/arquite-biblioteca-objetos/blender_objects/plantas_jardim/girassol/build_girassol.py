"""
Girassol Ornamental em Vaso de Terracota (0.64m x 0.64m x 1.18m)
Vaso de terracota torneado com prato e terra escura, 3 hastes robustas levemente arqueadas,
folhas largas em formato de coração e 3 flores de girassol altamente detalhadas:
duas camadas de pétalas amarelo-ouro pontiagudas, miolo marrom-escuro com sementes
em espiral de Fibonacci e cálice verde com brácteas na parte traseira.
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


def create_sunflower_petal(name: str, length: float, width: float, arch: float, col, mat) -> bpy.types.Object:
    """Cria uma pétala alongada e pontiaguda de girassol ao longo de +Z."""
    bm = bmesh.new()
    nx, nz = 4, 6
    grid = []
    for iz in range(nz + 1):
        v = iz / nz
        # Perfil lanceolado: estreito na base, largo no meio, ponta afiada no topo
        w_f = math.sin(v * math.pi) ** 0.78 * (1.0 - 0.15 * v)
        row = []
        for ix in range(nx + 1):
            u = (ix / nx) * 2.0 - 1.0
            x = u * (width * 0.5) * max(w_f, 0.04 if v > 0.9 else 0.25)
            # Leve sulco central + arqueamento suave para frente/trás
            y = -abs(u) * 0.0025 + math.sin(v * math.pi * 0.85) * arch - (v ** 2.2) * arch * 0.65
            z = v * length
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)

    for iz in range(nz):
        for ix in range(nx):
            bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    sr.link_to_collection(obj, col)
    solid = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    solid.thickness = 0.002
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)
    return obj


def create_heart_leaf(name: str, pos: Vector, yaw: float, pitch: float, scale: float, col, mat) -> None:
    """Folha larga em formato de coração típica de girassol."""
    bm = bmesh.new()
    pts = [
        (0.0, 0.0, 0.0),          # 0 base pecíolo
        (-0.048, -0.008, 0.006),  # 1 lobo esq
        (0.048, -0.008, 0.006),   # 2 lobo dir
        (-0.072, 0.045, 0.008),   # 3 lateral esq
        (0.0, 0.048, -0.004),     # 4 nervura meio 1
        (0.072, 0.045, 0.008),    # 5 lateral dir
        (-0.052, 0.105, 0.004),   # 6 superior esq
        (0.0, 0.108, -0.006),     # 7 nervura meio 2
        (0.052, 0.105, 0.004),    # 8 superior dir
        (0.0, 0.165, -0.022),     # 9 ponta caída
    ]
    v = [bm.verts.new((x * scale, y * scale, z * scale)) for x, y, z in pts]
    bm.faces.new((v[0], v[4], v[3], v[1]))
    bm.faces.new((v[0], v[2], v[5], v[4]))
    bm.faces.new((v[3], v[4], v[7], v[6]))
    bm.faces.new((v[4], v[5], v[8], v[7]))
    bm.faces.new((v[6], v[7], v[9]))
    bm.faces.new((v[7], v[8], v[9]))

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    sr.link_to_collection(obj, col)
    solid = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    solid.thickness = 0.0028
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)
    obj.location = pos
    obj.rotation_euler = (math.radians(pitch), 0.0, yaw)


def create_sunflower_head(
    prefix: str,
    center: Vector,
    face_euler: tuple[float, float, float],
    scale: float,
    col,
    mat_petal_gold,
    mat_petal_orange,
    mat_center_dark,
    mat_seed_ring,
    mat_calyx,
) -> None:
    """
    Cria a cabeça completa do girassol apontando inicialmente para -Y (antes de face_euler).
    """
    rot_m = Euler(face_euler, "XYZ").to_matrix().to_4x4()
    disc_r = 0.068 * scale

    # 1. Disco central marrom-escuro achatado (miolo)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=14, radius=disc_r, location=center)
    disc = bpy.context.active_object
    disc.name = f"{prefix}_Disc"
    disc.scale = (1.0, 0.28, 1.0)
    disc.rotation_euler = face_euler
    sr.link_to_collection(disc, col)
    sr.smooth_object(disc)
    sr.assign_material(disc, mat_center_dark)

    # 2. Textura de sementes em espiral de Fibonacci na face frontal (-Y) do disco
    bm_seeds = bmesh.new()
    golden_angle = math.radians(137.508)
    num_seeds = 65
    for k in range(num_seeds):
        r_frac = math.sqrt((k + 0.5) / num_seeds)
        r = r_frac * (disc_r * 0.90)
        ang = k * golden_angle
        sx = math.cos(ang) * r
        sz = math.sin(ang) * r
        # Acompanhar curvatura suave do disco em -Y
        sy = -disc_r * 0.27 * math.sqrt(max(0.05, 1.0 - (r / disc_r) ** 2))
        bmesh.ops.create_icosphere(
            bm_seeds,
            subdivisions=1,
            radius=0.0052 * scale,
            matrix=Matrix.Translation((sx, sy, sz)),
        )
    seed_mesh = bpy.data.meshes.new(f"{prefix}_Seeds_Mesh")
    bm_seeds.to_mesh(seed_mesh)
    bm_seeds.free()
    seed_obj = bpy.data.objects.new(f"{prefix}_Seeds", seed_mesh)
    sr.link_to_collection(seed_obj, col)
    seed_obj.matrix_world = Matrix.Translation(center) @ rot_m
    sr.smooth_object(seed_obj)
    sr.assign_material(seed_obj, mat_seed_ring)

    # 3. Receptáculo verde na traseira (+Y)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=disc_r * 0.92, location=center + (rot_m @ Vector((0, 0.014 * scale, 0))))
    back_cup = bpy.context.active_object
    back_cup.name = f"{prefix}_BackCup"
    back_cup.scale = (1.0, 0.36, 1.0)
    back_cup.rotation_euler = face_euler
    sr.link_to_collection(back_cup, col)
    sr.smooth_object(back_cup)
    sr.assign_material(back_cup, mat_calyx)

    # 4. Duas camadas alternadas de pétalas amarelas/douradas ao redor do disco
    petal_layers = [
        (20, 0.0, -0.004 * scale, 0.072 * scale, 0.024 * scale, 0.010 * scale, 6.0, mat_petal_gold),
        (20, 9.0, 0.006 * scale, 0.078 * scale, 0.026 * scale, 0.014 * scale, -7.0, mat_petal_orange),
    ]
    for l_idx, (count, phase_deg, y_off, plen, pwid, arch, tilt_y_deg, p_mat) in enumerate(petal_layers):
        for i in range(count):
            ang = math.radians(phase_deg + i * (360.0 / count))
            local_pos = Vector((math.cos(ang) * (disc_r * 0.88), y_off, math.sin(ang) * (disc_r * 0.88)))
            # A pétala cresce em +Z; rotacionar no plano XZ em torno de Y para apontar radialmente para fora
            local_rot = (
                Matrix.Rotation(math.pi * 0.5 - ang, 4, "Y")
                @ Matrix.Rotation(math.radians(tilt_y_deg), 4, "X")
            )
            petal = create_sunflower_petal(f"{prefix}_P{l_idx}_{i}", plen, pwid, arch, col, p_mat)
            petal.matrix_world = Matrix.Translation(center) @ rot_m @ Matrix.Translation(local_pos) @ local_rot

    # 5. Anel de brácteas verdes atrás das pétalas (+Y)
    for b_idx in range(14):
        ang = math.radians(b_idx * (360.0 / 14.0))
        local_pos = Vector((math.cos(ang) * (disc_r * 0.78), 0.018 * scale, math.sin(ang) * (disc_r * 0.78)))
        local_rot = (
            Matrix.Rotation(math.pi * 0.5 - ang, 4, "Y")
            @ Matrix.Rotation(math.radians(-18.0), 4, "X")
        )
        bract = create_sunflower_petal(f"{prefix}_Bract_{b_idx}", 0.044 * scale, 0.018 * scale, 0.008 * scale, col, mat_calyx)
        bract.matrix_world = Matrix.Translation(center) @ rot_m @ Matrix.Translation(local_pos) @ local_rot


def build_stem(prefix: str, pts: list[Vector], r0: float, r1: float, col, mat) -> None:
    n = len(pts) - 1
    for i in range(n):
        t = (i + 0.5) / n
        r = r0 * (1.0 - t) + r1 * t
        hc.add_tube(f"{prefix}_Seg_{i}", pts[i], pts[i + 1], r, col, mat, vertices=14)


def build(col, pal) -> None:
    # Materiais específicos do girassol
    mat_gold = sr.make_ceramic("Sunflower_Petal_Gold", color=(0.98, 0.74, 0.02, 1.0), roughness=0.44, coat_weight=0.08)
    mat_orange = sr.make_ceramic("Sunflower_Petal_Warm", color=(0.92, 0.58, 0.02, 1.0), roughness=0.46, coat_weight=0.06)
    mat_center = sr.make_ceramic("Sunflower_Center_Dark", color=(0.09, 0.045, 0.018, 1.0), roughness=0.82, coat_weight=0.0)
    mat_seeds = sr.make_ceramic("Sunflower_Seeds", color=(0.18, 0.095, 0.035, 1.0), roughness=0.72, coat_weight=0.04)
    mat_stem = sr.make_ceramic("Sunflower_Stem", color=(0.18, 0.36, 0.10, 1.0), roughness=0.62, coat_weight=0.04)
    mat_leaf = sr.make_ceramic("Sunflower_Leaf", color=(0.12, 0.31, 0.08, 1.0), roughness=0.48, coat_weight=0.08)
    mat_pot = pal["terracotta"]

    # 1. Prato + Vaso de terracota clássico com borda larga
    saucer_profile = [
        (0.0, 0.0), (0.145, 0.0), (0.168, 0.026), (0.160, 0.030), (0.138, 0.010), (0.0, 0.010),
    ]
    hc.create_lathe_mesh("Terracotta_Saucer", saucer_profile, 40, col, mat_pot)

    pot_profile = [
        (0.0, 0.011),
        (0.118, 0.011),
        (0.155, 0.16),
        (0.182, 0.28),
        (0.195, 0.290),
        (0.195, 0.335),
        (0.172, 0.338),
        (0.165, 0.295),
        (0.145, 0.265),
    ]
    hc.create_lathe_mesh("Terracotta_Pot", pot_profile, 48, col, mat_pot)
    hc.add_cylinder("Pot_Soil", (0.0, 0.0, 0.295), 0.164, 0.032, col, pal["soil"], vertices=36)

    # 2. Três hastes de girassol em alturas diferentes, com folhas largas e flores voltadas para frente (-Y)
    flowers_spec = [
        # (nome, pontos do caule, orientacao_flor_deg, escala_flor)
        (
            "Main",
            [Vector((0.0, 0.02, 0.29)), Vector((-0.02, 0.04, 0.56)), Vector((-0.01, 0.03, 0.86)), Vector((0.0, -0.02, 1.05))],
            (-10.0, 0.0, 4.0),
            1.15,
        ),
        (
            "Left",
            [Vector((-0.05, 0.0, 0.29)), Vector((-0.11, 0.01, 0.52)), Vector((-0.17, -0.02, 0.74)), Vector((-0.19, -0.06, 0.86))],
            (-12.0, 0.0, 26.0),
            0.92,
        ),
        (
            "Right",
            [Vector((0.05, -0.01, 0.29)), Vector((0.12, 0.0, 0.48)), Vector((0.17, -0.03, 0.66)), Vector((0.19, -0.07, 0.76))],
            (-14.0, 0.0, -28.0),
            0.85,
        ),
    ]

    for idx, (label, pts, f_deg, f_scale) in enumerate(flowers_spec):
        build_stem(f"Stem_{label}", pts, 0.014, 0.010, col, mat_stem)

        # Folhas grandes alternadas ao longo de cada haste
        leaf_nodes = [
            (pts[1], math.radians(40 + idx * 110), 34.0, 1.15),
            (pts[1].lerp(pts[2], 0.55), math.radians(215 + idx * 105), 28.0, 1.05),
            (pts[2], math.radians(125 + idx * 95), 24.0, 0.88),
        ]
        for l_i, (l_pos, l_yaw, l_pitch, l_sc) in enumerate(leaf_nodes):
            # Pecíolo ligando o caule à folha
            petiole_end = l_pos + Vector((math.cos(l_yaw + math.pi * 0.5) * 0.04, math.sin(l_yaw + math.pi * 0.5) * 0.04, 0.018))
            hc.add_tube(f"Petiole_{label}_{l_i}", l_pos, petiole_end, 0.0045, col, mat_stem, vertices=8)
            create_heart_leaf(f"Leaf_{label}_{l_i}", petiole_end, l_yaw, l_pitch, l_sc, col, mat_leaf)

        # Cabeça do girassol no topo
        create_sunflower_head(
            f"Sunflower_{label}",
            center=pts[-1],
            face_euler=tuple(math.radians(a) for a in f_deg),
            scale=f_scale,
            col=col,
            mat_petal_gold=mat_gold,
            mat_petal_orange=mat_orange,
            mat_center_dark=mat_center,
            mat_seed_ring=mat_seeds,
            mat_calyx=mat_stem,
        )


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Girassol")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "girassol", elevation_deg=18.0)


if __name__ == "__main__":
    main()
