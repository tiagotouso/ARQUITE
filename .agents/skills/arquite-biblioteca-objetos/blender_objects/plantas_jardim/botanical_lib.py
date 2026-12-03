"""
botanical_lib.py — Biblioteca procedural de modelagem botânica no Blender (bpy)
para os 7 grupos de plantas ornamentais:
1. Árvores ornamentais (tronco, raízes, galhos 2 níveis, copa + flores/frutos)
2. Palmeiras (estipe anelado, simples/entouceirado/barrigudo, frondes pinadas ou leque)
3. Plantas tropicais folhosas (folhas grandes esculpidas + flores tropicais)
4. Arbustos e cercas vivas (colunar, arredondado, florido, dracena/pleomele)
5. Flores ornamentais (espigas, umbelas, roseta/bromélia, orquídea, margarida, lírio, vaso florido)
6. Suculentas e cactos (roseta Fibonacci, espada, colunar/candelabro/ouriço, jade, pendente)
7. Forrações, gramíneas, trepadeiras (com treliça) e plantas pendentes (vaso suspenso)
"""

from __future__ import annotations

import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if OBJS_DIR not in sys.path:
    sys.path.insert(0, OBJS_DIR)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402


# ---------------------------------------------------------------------------
# Materiais botânicos auxiliares
# ---------------------------------------------------------------------------

def mat_bot(name: str, rgb: tuple[float, float, float], roughness: float = 0.48, coat: float = 0.12):
    return sr.make_ceramic(name, color=(rgb[0], rgb[1], rgb[2], 1.0), roughness=roughness, coat_weight=coat)


def mat_bark(name: str, light: tuple[float, float, float], dark: tuple[float, float, float]):
    return sr.make_wood(
        name,
        color_light=(light[0], light[1], light[2], 1.0),
        color_dark=(dark[0], dark[1], dark[2], 1.0),
        roughness=0.86,
        grain_scale=10.0,
    )


# ---------------------------------------------------------------------------
# Recipientes (vaso, canteiro, base de solo, treliça, vaso pendente)
# ---------------------------------------------------------------------------

def add_pot(col, pal, radius: float = 0.17, height: float = 0.28, pot_style: str = "terracotta") -> float:
    """Cria vaso torneado com prato e terra; retorna a altura Z da superfície do solo."""
    if pot_style == "cream":
        mat = mat_bot("Pot_Cream", (0.86, 0.82, 0.76), roughness=0.35, coat=0.25)
    elif pot_style == "concrete":
        mat = pal["concrete"]
    elif pot_style == "dark":
        mat = mat_bot("Pot_Anthracite", (0.14, 0.15, 0.17), roughness=0.42, coat=0.18)
    elif pot_style == "white":
        mat = pal["porcelain"]
    else:
        mat = pal["terracotta"]

    r_bot = radius * 0.68
    saucer = [
        (0.0, 0.0), (r_bot * 1.18, 0.0), (r_bot * 1.32, 0.020),
        (r_bot * 1.26, 0.024), (r_bot * 1.10, 0.008), (0.0, 0.008),
    ]
    hc.create_lathe_mesh("Pot_Saucer", saucer, 36, col, mat)

    pot = [
        (0.0, 0.009),
        (r_bot, 0.009),
        (radius * 0.88, height * 0.52),
        (radius * 0.98, height * 0.88),
        (radius * 1.04, height * 0.91),
        (radius * 1.04, height),
        (radius * 0.92, height),
        (radius * 0.89, height * 0.88),
        (r_bot * 0.96, height * 0.78),
    ]
    hc.create_lathe_mesh("Pot_Body", pot, 40, col, mat)
    soil_z = height * 0.88
    hc.add_cylinder("Pot_Soil", (0.0, 0.0, soil_z), radius * 0.88, 0.025, col, pal["soil"], vertices=32)
    return soil_z + 0.008


def add_ground_mound(col, pal, radius: float = 0.42, height: float = 0.06, grass_ring: bool = True) -> float:
    """Base natural de solo/canteiro para árvores, palmeiras grandes e arbustos de jardim."""
    hc.add_cylinder("Soil_Base", (0.0, 0.0, height * 0.5), radius, height, col, pal["soil"], vertices=36, bevel_width=0.015)
    if grass_ring:
        hc.add_cylinder("Soil_Rim", (0.0, 0.0, height * 0.35), radius * 1.08, height * 0.7, col, pal["leaf_green"], vertices=36, bevel_width=0.012)
    return height * 0.85


def add_hanging_pot(col, pal, radius: float = 0.14, height: float = 0.16, hang_z: float = 0.72) -> float:
    """Vaso elevado em suporte tripé/arame para plantas pendentes caírem livremente até perto do chão."""
    mat_pot = mat_bot("Hang_Pot", (0.85, 0.81, 0.75), roughness=0.34, coat=0.25)
    mat_wire = pal["black_metal"]

    # Suporte de chão minimalista (anel + 3 pés finos) sustentando o vaso no alto
    for i in range(3):
        ang = math.radians(i * 120.0 + 30.0)
        p_top = Vector((math.cos(ang) * (radius * 0.96), math.sin(ang) * (radius * 0.96), hang_z + height * 0.55))
        p_bot = Vector((math.cos(ang) * (radius * 1.25), math.sin(ang) * (radius * 1.25), 0.006))
        hc.add_tube(f"Stand_Leg_{i}", p_top, p_bot, 0.0065, col, mat_wire, vertices=10)
    # Anel de apoio sob o vaso
    for i in range(18):
        a0 = math.radians(i * 20.0)
        a1 = math.radians((i + 1) * 20.0)
        r_ring = radius * 0.96
        hc.add_tube(
            f"Stand_Ring_{i}",
            Vector((math.cos(a0) * r_ring, math.sin(a0) * r_ring, hang_z + height * 0.55)),
            Vector((math.cos(a1) * r_ring, math.sin(a1) * r_ring, hang_z + height * 0.55)),
            0.006,
            col,
            mat_wire,
            vertices=8,
        )

    # Vaso cuia no topo do suporte
    pot = [
        (0.0, hang_z),
        (radius * 0.62, hang_z),
        (radius * 0.92, hang_z + height * 0.55),
        (radius * 1.02, hang_z + height),
        (radius * 0.90, hang_z + height),
        (radius * 0.84, hang_z + height * 0.85),
    ]
    hc.create_lathe_mesh("Hanging_Pot", pot, 36, col, mat_pot)
    soil_z = hang_z + height * 0.86
    hc.add_cylinder("Hanging_Soil", (0.0, 0.0, soil_z), radius * 0.84, 0.020, col, pal["soil"], vertices=28)
    return soil_z


def add_trellis(col, pal, width: float = 0.78, height: float = 1.65) -> float:
    """Floreira de madeira + treliça vertical atrás (+Y) para trepadeiras."""
    box_h = 0.28
    hc.add_box("Planter_Box", (0.0, 0.0, box_h * 0.5), (width, 0.30, box_h), col, pal["wood"], bevel_width=0.005)
    hc.add_box("Planter_Soil", (0.0, 0.0, box_h - 0.01), (width - 0.05, 0.25, 0.025), col, pal["soil"], bevel_width=0.003)

    ty = 0.11
    # Montantes verticais
    for i in range(4):
        tx = -width * 0.44 + i * (width * 0.88 / 3.0)
        hc.add_box(f"Trellis_V_{i}", (tx, ty, box_h + (height - box_h) * 0.5), (0.022, 0.020, height - box_h), col, pal["wood"], bevel_width=0.002)
    # Travessas horizontais
    for j in range(6):
        tz = box_h + 0.16 + j * ((height - box_h - 0.22) / 5.0)
        hc.add_box(f"Trellis_H_{j}", (0.0, ty - 0.006, tz), (width * 0.92, 0.016, 0.020), col, pal["wood"], bevel_width=0.002)
    return box_h


# ---------------------------------------------------------------------------
# Primitivas de folhas e flores em bmesh (rápidas e detalhadas)
# ---------------------------------------------------------------------------

def add_bmesh_cluster_spheres(name: str, spheres: list[tuple[Vector, float, tuple[float, float, float]]], col, mat, subdiv: int = 2) -> None:
    """Agrupa múltiplas esferas/folhagens em um único objeto mesh para render ultra-rápido."""
    if not spheres:
        return
    bm = bmesh.new()
    for pos, rad, sc in spheres:
        m = Matrix.Translation(pos) @ Matrix.Diagonal((sc[0], sc[1], sc[2], 1.0))
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=rad, matrix=m)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    sr.link_to_collection(obj, col)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)


def add_blade_group(
    name: str,
    blades: list[tuple[Vector, float, float, float, float, float]],
    col,
    mat,
    thickness: float = 0.003,
) -> None:
    """
    Cria um conjunto de folhas/lâminas arqueadas em um único objeto mesh.
    Cada item em blades: (base_pos, yaw_rad, pitch_deg, length, width, arch_drop).
    """
    if not blades:
        return
    bm = bmesh.new()
    segs = 5
    for pos, yaw, pitch_deg, length, width, arch in blades:
        rot = Matrix.Translation(pos) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(math.radians(pitch_deg), 4, "X")
        rows = []
        for s in range(segs + 1):
            t = s / segs
            w = width * math.sin(t * math.pi * 0.92) ** 0.72 * (1.0 - 0.15 * t)
            if s == segs:
                w = width * 0.04
            y = t * length
            z = math.sin(t * math.pi * 0.75) * (arch * 0.35) - (t ** 2.1) * arch
            v_l = bm.verts.new(rot @ Vector((-w * 0.5, y, z)))
            v_m = bm.verts.new(rot @ Vector((0.0, y, z - width * 0.08 * math.sin(t * math.pi))))
            v_r = bm.verts.new(rot @ Vector((w * 0.5, y, z)))
            rows.append((v_l, v_m, v_r))
        for s in range(segs):
            bm.faces.new((rows[s][0], rows[s][1], rows[s + 1][1], rows[s + 1][0]))
            bm.faces.new((rows[s][1], rows[s][2], rows[s + 1][2], rows[s + 1][1]))

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    sr.link_to_collection(obj, col)
    if thickness > 0:
        sol = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
        sol.thickness = thickness
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)


def add_tubes_merged(name: str, segs: list[tuple[Vector, Vector, float]], col, mat, sides: int = 8) -> None:
    """Cria múltiplos tubos/galhos/caules em um único mesh (rápido e limpo)."""
    if not segs:
        return
    bm = bmesh.new()
    for p1, p2, r in segs:
        vec = p2 - p1
        length = vec.length
        if length < 1e-5:
            continue
        mid = (p1 + p2) * 0.5
        rot = vec.to_track_quat("Z", "Y").to_matrix().to_4x4()
        m = Matrix.Translation(mid) @ rot
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=sides,
            radius1=r,
            radius2=r * 0.88,
            depth=length,
            matrix=m,
        )
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    sr.link_to_collection(obj, col)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)


# ---------------------------------------------------------------------------
# 1. ÁRVORES ORNAMENTAIS
# ---------------------------------------------------------------------------

def build_ornamental_tree(col, pal, spec: dict) -> None:
    rng = random.Random(spec.get("seed", 42))
    H = spec.get("height", 2.8)
    crown_style = spec.get("crown_style", "round")  # round | umbrella | weeping | columnar | twisted
    leaf_rgb = spec.get("leaf_rgb", (0.13, 0.34, 0.10))
    flower_rgbs = spec.get("flower_rgbs", [])
    fruit_rgb = spec.get("fruit_rgb", None)
    cauliflory = spec.get("cauliflory", False)  # jabuticabeira: frutos no tronco!
    bottlebrush = spec.get("bottlebrush", False)  # escova-de-garrafa
    bark_light = spec.get("bark_light", (0.28, 0.20, 0.13))
    bark_dark = spec.get("bark_dark", (0.14, 0.09, 0.06))

    base_z = add_ground_mound(col, pal, radius=0.45, height=0.07)
    m_bark = mat_bark("Tree_Bark", bark_light, bark_dark)
    m_leaf = mat_bot("Tree_Leaf", leaf_rgb, roughness=0.52, coat=0.08)

    # Tronco principal com leve curvatura natural + raízes na base
    trunk_h = H * (0.48 if crown_style == "umbrella" else 0.42)
    r_base = H * 0.042
    trunk_pts = [Vector((0.0, 0.0, base_z))]
    cur = Vector((0.0, 0.0, base_z))
    twist_amp = 0.11 if crown_style == "twisted" else 0.04
    for s in range(1, 5):
        t = s / 4.0
        dx = math.sin(t * 2.8 + rng.uniform(-0.3, 0.3)) * twist_amp * H * 0.35
        dy = math.cos(t * 2.2) * twist_amp * H * 0.25
        cur = Vector((dx, dy, base_z + trunk_h * t))
        trunk_pts.append(cur)

    segs = []
    # Raízes superficiais
    for r_i in range(5):
        ang = math.radians(r_i * 72 + rng.uniform(-12, 12))
        p_out = Vector((math.cos(ang) * r_base * 2.4, math.sin(ang) * r_base * 2.4, base_z))
        p_in = trunk_pts[0] + Vector((0.0, 0.0, r_base * 1.4))
        segs.append((p_in, p_out, r_base * 0.55))

    for i in range(len(trunk_pts) - 1):
        t = i / (len(trunk_pts) - 1)
        segs.append((trunk_pts[i], trunk_pts[i + 1], r_base * (1.0 - 0.32 * t)))

    # Galhos primários e secundários
    n_main = 6 if crown_style == "umbrella" else 5
    canopy_centers = []
    top_trunk = trunk_pts[-1]
    for b in range(n_main):
        ang = math.radians(b * (360.0 / n_main) + rng.uniform(-16, 16))
        spread = H * (0.38 if crown_style == "umbrella" else (0.18 if crown_style == "columnar" else 0.28))
        rise = H * (0.24 if crown_style == "umbrella" else 0.34)
        p_mid = top_trunk + Vector((math.cos(ang) * spread * 0.55, math.sin(ang) * spread * 0.55, rise * 0.55))
        p_end = top_trunk + Vector((math.cos(ang) * spread, math.sin(ang) * spread, rise + rng.uniform(-0.08, 0.10)))
        segs.append((top_trunk, p_mid, r_base * 0.48))
        segs.append((p_mid, p_end, r_base * 0.30))
        canopy_centers.append(p_end)

        # Sub-galhos
        for sub in (-1, 1):
            s_ang = ang + sub * 0.55
            s_end = p_mid + Vector((math.cos(s_ang) * spread * 0.52, math.sin(s_ang) * spread * 0.52, rise * 0.45))
            segs.append((p_mid, s_end, r_base * 0.20))
            canopy_centers.append(s_end)

    canopy_centers.append(top_trunk + Vector((0.0, 0.0, H * 0.44)))
    add_tubes_merged("Tree_Trunk_Branches", segs, col, m_bark, sides=10)

    # Copa de folhagem
    leaf_clusters = []
    flower_clusters: dict[int, list] = {i: [] for i in range(len(flower_rgbs))}
    fruit_clusters = []

    foliage_density = spec.get("foliage_density", 1.0)  # ipê florido tem menos folha e mais flor
    for c_pt in canopy_centers:
        n_l = max(1, int(3 * foliage_density))
        for _ in range(n_l):
            off = Vector((rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22), rng.uniform(-0.12, 0.16)))
            rad = rng.uniform(0.19, 0.28) * (H / 2.6)
            sc = (1.35, 1.35, 0.62) if crown_style == "umbrella" else (1.1, 1.1, 0.88)
            leaf_clusters.append((c_pt + off, rad, sc))

        if flower_rgbs:
            n_fl = 5 if foliage_density < 0.7 else 3
            for _ in range(n_fl):
                fi = rng.randrange(len(flower_rgbs))
                off = Vector((rng.uniform(-0.26, 0.26), rng.uniform(-0.26, 0.26), rng.uniform(-0.08, 0.22)))
                if bottlebrush:
                    flower_clusters[fi].append((c_pt + off, rng.uniform(0.032, 0.045), (0.65, 0.65, 2.3)))
                else:
                    flower_clusters[fi].append((c_pt + off, rng.uniform(0.085, 0.145) * (H / 2.6), (1.15, 1.15, 0.82)))

        if fruit_rgb and not cauliflory:
            for _ in range(4):
                off = Vector((rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22), rng.uniform(-0.16, 0.08)))
                fruit_clusters.append((c_pt + off, 0.024, (1.0, 1.0, 1.0)))

    # Jabuticabeira: frutos pretos brilhantes diretamente no tronco e galhos grossos!
    if cauliflory and fruit_rgb:
        for i in range(len(trunk_pts) - 1):
            for k in range(8):
                t = rng.uniform(0.15, 0.95)
                p = trunk_pts[i].lerp(trunk_pts[i + 1], t)
                ang = rng.uniform(0, math.tau)
                rr = r_base * (1.0 - 0.25 * (i / 3.0))
                fruit_clusters.append((p + Vector((math.cos(ang) * rr, math.sin(ang) * rr, 0.0)), 0.016, (1.0, 1.0, 1.0)))

    add_bmesh_cluster_spheres("Tree_Foliage", leaf_clusters, col, m_leaf, subdiv=2)
    for fi, rgb in enumerate(flower_rgbs):
        m_fl = mat_bot(f"Tree_Flower_{fi}", rgb, roughness=0.44, coat=0.10)
        add_bmesh_cluster_spheres(f"Tree_Flowers_{fi}", flower_clusters[fi], col, m_fl, subdiv=2)
    if fruit_rgb and fruit_clusters:
        m_fr = mat_bot("Tree_Fruit", fruit_rgb, roughness=0.16, coat=0.65)
        add_bmesh_cluster_spheres("Tree_Fruits", fruit_clusters, col, m_fr, subdiv=1)


# ---------------------------------------------------------------------------
# 2. PALMEIRAS
# ---------------------------------------------------------------------------

def build_palm_tree(col, pal, spec: dict) -> None:
    rng = random.Random(spec.get("seed", 101))
    H = spec.get("height", 2.6)
    stems = spec.get("stems", 1)  # 1 = solitária, 3-5 = entouceirada (Areca, Ráfis)
    style = spec.get("palm_style", "pinnate")  # pinnate | fan | traveler | bottle
    leaf_rgb = spec.get("leaf_rgb", (0.12, 0.34, 0.11))
    trunk_rgb = spec.get("trunk_rgb", (0.34, 0.28, 0.22))
    in_pot = spec.get("in_pot", False)

    if in_pot:
        base_z = add_pot(col, pal, radius=0.22, height=0.36, pot_style="cream")
    else:
        base_z = add_ground_mound(col, pal, radius=0.42, height=0.07)

    m_trunk = mat_bark("Palm_Trunk", trunk_rgb, (trunk_rgb[0] * 0.55, trunk_rgb[1] * 0.55, trunk_rgb[2] * 0.55))
    m_leaf = mat_bot("Palm_Leaf", leaf_rgb, roughness=0.38, coat=0.16)
    m_crown = mat_bot("Palm_Crownshaft", (0.18, 0.38, 0.14), roughness=0.45, coat=0.10)

    trunk_segs = []
    blades = []

    for s_i in range(stems):
        if stems == 1:
            ox, oy = 0.0, 0.0
            sh = H
            lean_x, lean_y = rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06)
        else:
            ang = math.radians(s_i * (360.0 / stems) + 20)
            ox, oy = math.cos(ang) * 0.07, math.sin(ang) * 0.07
            sh = H * rng.uniform(0.75, 1.05)
            lean_x, lean_y = math.cos(ang) * 0.18, math.sin(ang) * 0.18

        r0 = 0.095 if style == "bottle" else (0.045 if stems > 1 else 0.075)
        n_rings = 7
        pts = []
        for k in range(n_rings + 1):
            t = k / n_rings
            px = ox + lean_x * (t ** 1.3)
            py = oy + lean_y * (t ** 1.3)
            pz = base_z + sh * 0.65 * t
            pts.append(Vector((px, py, pz)))
        for k in range(n_rings):
            t = (k + 0.5) / n_rings
            if style == "bottle":
                # Tronco barrigudo característico da Palmeira Garrafa
                r = r0 * (0.85 + 0.78 * math.sin(t * math.pi * 0.85))
            else:
                r = r0 * (1.0 - 0.35 * t)
            trunk_segs.append((pts[k], pts[k + 1], r))

        crown_pt = pts[-1]
        # Palmito / crownshaft no topo
        if style != "traveler":
            hc.add_cylinder(f"Crownshaft_{s_i}", (crown_pt.x, crown_pt.y, crown_pt.z + 0.08), r0 * 0.62, 0.22, col, m_crown, vertices=14)

        if style == "traveler":
            # Árvore-do-viajante: folhas gigantes dispostas em LEQUE PLANO no plano XZ!
            n_f = 11
            for fi in range(n_f):
                frac = (fi / (n_f - 1)) * 2.0 - 1.0  # -1 .. +1
                ang_fan = frac * math.radians(78.0)
                stem_len = 0.75 * (1.0 - 0.18 * abs(frac))
                p_end = crown_pt + Vector((math.sin(ang_fan) * stem_len, 0.0, math.cos(ang_fan) * stem_len))
                trunk_segs.append((crown_pt, p_end, 0.018))
                # Folha larga de bananeira na ponta
                yaw = math.radians(-90.0 if frac >= 0 else 90.0)
                pitch = 90.0 - abs(math.degrees(ang_fan)) - 12.0
                blades.append((p_end, yaw, pitch, 0.78, 0.24, 0.18))
        elif style == "fan":
            # Palmeira Leque / Palmeira Azul: pecíolos radiais com folhas em leque na ponta
            n_fronds = 11
            for fi in range(n_fronds):
                ang = math.radians(fi * (360.0 / n_fronds) + rng.uniform(-8, 8))
                elev = math.radians(22 + (fi % 3) * 18)
                pet_len = 0.45 * (sh / 2.2)
                p_tip = crown_pt + Vector((math.cos(ang) * math.cos(elev) * pet_len, math.sin(ang) * math.cos(elev) * pet_len, math.sin(elev) * pet_len))
                trunk_segs.append((crown_pt, p_tip, 0.013))
                # 7 dedos em leque saindo da ponta do pecíolo
                for d in range(-3, 4):
                    blades.append((p_tip, ang - math.pi * 0.5 + d * 0.24, 15.0 + (fi % 3) * 12.0, 0.44 * (sh / 2.2), 0.075, 0.14))
        else:
            # Palmeira pinada (Areca, Fênix, Imperial, Ráfis, Garrafa): frondes arqueadas
            n_fronds = 10 if stems == 1 else 7
            for fi in range(n_fronds):
                ang = math.radians(fi * (360.0 / n_fronds) + rng.uniform(-10, 10))
                pitch = 20.0 + (fi % 3) * 18.0
                flen = (0.95 if stems == 1 else 0.68) * (sh / 2.2)
                fwid = 0.22 if stems == 1 else 0.16
                blades.append((crown_pt + Vector((0, 0, 0.12)), ang - math.pi * 0.5, pitch, flen, fwid, flen * 0.42))
                # Folíolos laterais extras para volume rico
                for side in (-0.18, 0.18):
                    blades.append((crown_pt + Vector((0, 0, 0.12)), ang - math.pi * 0.5 + side, pitch - 5.0, flen * 0.85, fwid * 0.55, flen * 0.36))

    add_tubes_merged("Palm_Stems", trunk_segs, col, m_trunk, sides=10)
    add_blade_group("Palm_Fronds", blades, col, m_leaf, thickness=0.004)


# ---------------------------------------------------------------------------
# 3. PLANTAS TROPICAIS FOLHOSAS
# ---------------------------------------------------------------------------

def build_tropical_foliage(col, pal, spec: dict) -> None:
    rng = random.Random(spec.get("seed", 202))
    leaf_rgb = spec.get("leaf_rgb", (0.10, 0.32, 0.10))
    leaf_len = spec.get("leaf_len", 0.42)
    leaf_wid = spec.get("leaf_wid", 0.24)
    n_leaves = spec.get("n_leaves", 10)
    trop_flower = spec.get("trop_flower", None)  # "strelitzia" | "anthurium" | None
    pot_style = spec.get("pot_style", "cream")

    soil_z = add_pot(col, pal, radius=0.18, height=0.30, pot_style=pot_style)
    m_leaf = mat_bot("Trop_Leaf", leaf_rgb, roughness=0.30, coat=0.28)
    m_stem = mat_bot("Trop_Stem", (leaf_rgb[0] * 1.15, leaf_rgb[1] * 1.15, leaf_rgb[2]), roughness=0.45, coat=0.10)

    segs = []
    blades = []
    for i in range(n_leaves):
        ang = math.radians(i * (360.0 / n_leaves) + rng.uniform(-12, 12))
        ring = 0.04 + (i % 3) * 0.025
        p0 = Vector((math.cos(ang) * ring * 0.5, math.sin(ang) * ring * 0.5, soil_z))
        h_stem = rng.uniform(0.24, 0.46)
        spread = rng.uniform(0.10, 0.22)
        p1 = Vector((math.cos(ang) * spread, math.sin(ang) * spread, soil_z + h_stem))
        segs.append((p0, p1, 0.009))
        blades.append((p1, ang - math.pi * 0.5, rng.uniform(12, 34), leaf_len * rng.uniform(0.85, 1.12), leaf_wid * rng.uniform(0.85, 1.12), leaf_len * 0.35))

    if trop_flower == "anthurium":
        m_red = mat_bot("Anthurium_Spathe", (0.78, 0.03, 0.05), roughness=0.16, coat=0.75)
        m_spadix = mat_bot("Anthurium_Spadix", (0.94, 0.80, 0.15), roughness=0.45, coat=0.10)
        spathe_blades = []
        spadix_segs = []
        for k in range(5):
            ang = math.radians(k * 72 + 15)
            p0 = Vector((0.0, 0.0, soil_z))
            p1 = Vector((math.cos(ang) * 0.09, math.sin(ang) * 0.09, soil_z + rng.uniform(0.32, 0.48)))
            segs.append((p0, p1, 0.006))
            spathe_blades.append((p1, ang - math.pi * 0.5, 22.0, 0.16, 0.13, 0.04))
            spadix_segs.append((p1 + Vector((0, 0, 0.01)), p1 + Vector((math.cos(ang) * 0.04, math.sin(ang) * 0.04, 0.095)), 0.009))
        add_blade_group("Anthurium_Spathes", spathe_blades, col, m_red, thickness=0.003)
        add_tubes_merged("Anthurium_Spadices", spadix_segs, col, m_spadix, sides=10)

    elif trop_flower == "strelitzia":
        m_orange = mat_bot("Strelitzia_Orange", (0.96, 0.36, 0.02), roughness=0.35, coat=0.18)
        m_blue = mat_bot("Strelitzia_Blue", (0.12, 0.18, 0.72), roughness=0.32, coat=0.20)
        or_blades = []
        bl_blades = []
        for k in range(3):
            ang = math.radians(k * 120 - 30)
            p0 = Vector((0.0, 0.0, soil_z))
            p1 = Vector((math.cos(ang) * 0.08, math.sin(ang) * 0.08, soil_z + 0.56 + k * 0.06))
            segs.append((p0, p1, 0.009))
            # Bráctea horizontal + pétalas laranjas erguidas como pássaro
            for j in range(3):
                or_blades.append((p1, ang - math.pi * 0.5 + (j - 1) * 0.16, 48.0 + j * 10.0, 0.16, 0.036, 0.02))
            bl_blades.append((p1 + Vector((0, 0, 0.01)), ang - math.pi * 0.5, 18.0, 0.12, 0.032, 0.01))
        add_blade_group("Strelitzia_Orange_Petals", or_blades, col, m_orange, thickness=0.003)
        add_blade_group("Strelitzia_Blue_Petals", bl_blades, col, m_blue, thickness=0.003)

    add_tubes_merged("Trop_Stems", segs, col, m_stem, sides=8)
    add_blade_group("Trop_Leaves", blades, col, m_leaf, thickness=0.0035)


# ---------------------------------------------------------------------------
# 4. ARBUSTOS E CERCAS VIVAS
# ---------------------------------------------------------------------------

def build_shrub(col, pal, spec: dict) -> None:
    rng = random.Random(spec.get("seed", 303))
    style = spec.get("shrub_style", "bush")  # bush | hedge | dracaena
    leaf_rgb = spec.get("leaf_rgb", (0.14, 0.36, 0.11))
    flower_rgb = spec.get("flower_rgb", None)
    H = spec.get("height", 0.95)
    pot_style = spec.get("pot_style", "terracotta")

    if style == "hedge":
        # Cerca viva / Podocarpo em floreira retangular
        hc.add_box("Hedge_Planter", (0.0, 0.0, 0.14), (1.10, 0.38, 0.28), col, pal["concrete"], bevel_width=0.006)
        hc.add_box("Hedge_Soil", (0.0, 0.0, 0.27), (1.04, 0.32, 0.02), col, pal["soil"])
        m_leaf = mat_bot("Hedge_Leaf", leaf_rgb, roughness=0.52, coat=0.08)
        spheres = []
        for ix in range(7):
            x = -0.44 + ix * (0.88 / 6.0)
            for iz in range(4):
                z = 0.40 + iz * ((H - 0.18) / 3.5)
                spheres.append((Vector((x + rng.uniform(-0.04, 0.04), rng.uniform(-0.05, 0.05), z)), rng.uniform(0.13, 0.17), (1.0, 0.9, 1.15)))
        add_bmesh_cluster_spheres("Hedge_Foliage", spheres, col, m_leaf, subdiv=2)
        return

    soil_z = add_pot(col, pal, radius=0.19, height=0.30, pot_style=pot_style)
    m_leaf = mat_bot("Shrub_Leaf", leaf_rgb, roughness=0.45, coat=0.14)
    m_stem = mat_bark("Shrub_Stem", (0.30, 0.22, 0.15), (0.16, 0.11, 0.07))

    if style == "dracaena":
        # Dracena / Pleomele: 3 caules lenhosos com tufos de folhas pontiagudas no topo
        segs = []
        blades = []
        tops = [
            (Vector((0.0, 0.0, soil_z + H * 0.72)), 0.0),
            (Vector((-0.09, -0.04, soil_z + H * 0.54)), 2.1),
            (Vector((0.09, 0.05, soil_z + H * 0.44)), 4.2),
        ]
        for t_idx, (tp, ph) in enumerate(tops):
            p0 = Vector((tp.x * 0.35, tp.y * 0.35, soil_z))
            segs.append((p0, tp, 0.018))
            for k in range(18):
                ang = ph + k * math.radians(137.5)
                pitch = 12.0 + (k / 18.0) * 58.0
                blades.append((tp + Vector((0, 0, -0.08 + (k / 18.0) * 0.12)), ang, pitch, 0.26, 0.042, 0.09))
        add_tubes_merged("Dracaena_Stems", segs, col, m_stem, sides=10)
        add_blade_group("Dracaena_Leaves", blades, col, m_leaf, thickness=0.003)
        return

    # Arbusto ramificado cheio de folhas + flores opcionais
    segs = []
    spheres = []
    flowers = []
    for i in range(6):
        ang = math.radians(i * 60 + rng.uniform(-12, 12))
        p0 = Vector((0.0, 0.0, soil_z))
        p1 = Vector((math.cos(ang) * 0.14, math.sin(ang) * 0.14, soil_z + H * rng.uniform(0.32, 0.58)))
        segs.append((p0, p1, 0.011))
        for _ in range(3):
            off = Vector((rng.uniform(-0.10, 0.10), rng.uniform(-0.10, 0.10), rng.uniform(-0.04, 0.14)))
            spheres.append((p1 + off, rng.uniform(0.11, 0.16), (1.05, 1.05, 0.92)))
        if flower_rgb:
            for _ in range(4):
                off = Vector((rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14), rng.uniform(0.02, 0.18)))
                flowers.append((p1 + off, rng.uniform(0.036, 0.056), (1.0, 1.0, 0.85)))

    spheres.append((Vector((0.0, 0.0, soil_z + H * 0.55)), 0.16, (1.1, 1.1, 0.95)))
    add_tubes_merged("Shrub_Stems", segs, col, m_stem, sides=8)
    add_bmesh_cluster_spheres("Shrub_Foliage", spheres, col, m_leaf, subdiv=2)
    if flower_rgb and flowers:
        m_fl = mat_bot("Shrub_Flower", flower_rgb, roughness=0.40, coat=0.14)
        add_bmesh_cluster_spheres("Shrub_Flowers", flowers, col, m_fl, subdiv=2)


# ---------------------------------------------------------------------------
# 5. FLORES ORNAMENTAIS
# ---------------------------------------------------------------------------

def build_flower_plant(col, pal, spec: dict) -> None:
    rng = random.Random(spec.get("seed", 404))
    ftype = spec.get("flower_type", "mound")  # spike | umbel | rosette | orchid | daisy | lily | mound
    flower_rgb = spec.get("flower_rgb", (0.85, 0.20, 0.35))
    flower_rgb2 = spec.get("flower_rgb2", None)
    leaf_rgb = spec.get("leaf_rgb", (0.14, 0.36, 0.12))
    pot_style = spec.get("pot_style", "cream")

    soil_z = add_pot(col, pal, radius=0.15, height=0.24, pot_style=pot_style)
    m_leaf = mat_bot("Flower_Leaf", leaf_rgb, roughness=0.44, coat=0.12)
    m_fl = mat_bot("Flower_Primary", flower_rgb, roughness=0.38, coat=0.14)
    m_fl2 = mat_bot("Flower_Secondary", flower_rgb2 or (0.96, 0.82, 0.10), roughness=0.42, coat=0.10)

    segs = []
    blades = []
    spheres = []

    if ftype == "spike":
        # Lavanda, Alpínia, Helicônia: folhagem basal + hastes verticais com espigas florais
        for i in range(18):
            ang = math.radians(i * 20)
            blades.append((Vector((math.cos(ang) * 0.04, math.sin(ang) * 0.04, soil_z)), ang - math.pi * 0.5, 42.0, 0.24, 0.025, 0.08))
        for k in range(9):
            ang = math.radians(k * 40 + rng.uniform(-8, 8))
            rad = rng.uniform(0.02, 0.08)
            h = rng.uniform(0.36, 0.52)
            p0 = Vector((math.cos(ang) * rad * 0.5, math.sin(ang) * rad * 0.5, soil_z))
            p1 = Vector((math.cos(ang) * rad * 1.4, math.sin(ang) * rad * 1.4, soil_z + h))
            segs.append((p0, p1, 0.0045))
            # Espiga de florinhas no topo
            for s in range(6):
                t = 0.65 + s * 0.07
                sp = p0.lerp(p1, t)
                spheres.append((sp, 0.018 * (1.15 - s * 0.08), (0.95, 0.95, 1.35)))

    elif ftype == "umbel":
        # Agapanto, Hortênsia: folhas arqueadas + hastes com grandes bolas/umbelas florais
        for i in range(14):
            ang = math.radians(i * (360 / 14))
            blades.append((Vector((math.cos(ang) * 0.03, math.sin(ang) * 0.03, soil_z)), ang - math.pi * 0.5, 34.0, 0.30, 0.042, 0.12))
        for k in range(5):
            ang = math.radians(k * 72 + 12)
            r = 0.06 if k > 0 else 0.0
            h = 0.52 if k == 0 else rng.uniform(0.38, 0.46)
            p0 = Vector((math.cos(ang) * r * 0.4, math.sin(ang) * r * 0.4, soil_z))
            p1 = Vector((math.cos(ang) * r * 1.5, math.sin(ang) * r * 1.5, soil_z + h))
            segs.append((p0, p1, 0.0065))
            # Umbela composta por 12 florinhas em esfera
            for j in range(12):
                fa = j * math.radians(137.5)
                fz = -1.0 + 2.0 * (j + 0.5) / 12.0
                fr = math.sqrt(max(0.0, 1.0 - fz * fz))
                off = Vector((math.cos(fa) * fr, math.sin(fa) * fr, fz)) * 0.055
                spheres.append((p1 + off, 0.026, (1.0, 1.0, 1.0)))

    elif ftype == "rosette":
        # Bromélia: roseta de folhas largas + bráctea colorida em estrela no centro
        for k in range(18):
            ang = k * math.radians(137.5)
            pitch = 16.0 + (k / 18.0) * 44.0
            blades.append((Vector((0, 0, soil_z + 0.02)), ang, pitch, 0.30 - k * 0.004, 0.068, 0.10))
        bract_blades = []
        for k in range(12):
            ang = k * math.radians(137.5)
            bract_blades.append((Vector((0, 0, soil_z + 0.10)), ang, 38.0 + (k / 12.0) * 35.0, 0.18, 0.048, 0.04))
        add_blade_group("Bromelia_Bracts", bract_blades, col, m_fl, thickness=0.003)

    elif ftype == "orchid":
        # Orquídea Phalaenopsis: 4 folhas basais grossas + 2 hastes arqueadas com flores de pétalas
        for i in range(5):
            ang = math.radians(i * 72 + 10)
            blades.append((Vector((0, 0, soil_z + 0.01)), ang, 16.0, 0.20, 0.075, 0.06))
        fl_blades = []
        centers = []
        for st in (-1, 1):
            pts = [
                Vector((st * 0.02, 0.0, soil_z)),
                Vector((st * 0.04, 0.01, soil_z + 0.24)),
                Vector((st * 0.10, -0.02, soil_z + 0.44)),
                Vector((st * 0.18, -0.06, soil_z + 0.48)),
                Vector((st * 0.24, -0.08, soil_z + 0.42)),
            ]
            for j in range(len(pts) - 1):
                segs.append((pts[j], pts[j + 1], 0.0045))
            # 4 flores ao longo da parte arqueada
            for fp in (pts[2], pts[2].lerp(pts[3], 0.55), pts[3], pts[4]):
                centers.append((fp + Vector((0, -0.01, 0)), 0.012, (1.0, 1.0, 1.0)))
                for p_i in range(5):
                    pa = math.radians(p_i * 72)
                    fl_blades.append((fp, pa, 10.0, 0.052, 0.036, 0.01))
        add_blade_group("Orchid_Petals", fl_blades, col, m_fl, thickness=0.0025)
        add_bmesh_cluster_spheres("Orchid_Labellum", centers, col, m_fl2, subdiv=1)

    elif ftype == "daisy":
        # Gérbera / Margarida: disco central + pétalas radiais
        for i in range(12):
            ang = math.radians(i * 30)
            blades.append((Vector((math.cos(ang) * 0.03, math.sin(ang) * 0.03, soil_z)), ang - math.pi * 0.5, 24.0, 0.19, 0.055, 0.06))
        pet_blades = []
        centers = []
        for k in range(5):
            ang = math.radians(k * 72 - 15)
            r = 0.08 if k > 0 else 0.0
            h = 0.34 if k == 0 else rng.uniform(0.24, 0.30)
            p0 = Vector((math.cos(ang) * r * 0.3, math.sin(ang) * r * 0.3, soil_z))
            p1 = Vector((math.cos(ang) * r, math.sin(ang) * r, soil_z + h))
            segs.append((p0, p1, 0.005))
            centers.append((p1, 0.024, (1.0, 1.0, 0.45)))
            for p_i in range(16):
                pa = math.radians(p_i * (360 / 16))
                pet_blades.append((p1, pa, 6.0, 0.068, 0.016, 0.012))
        add_blade_group("Daisy_Petals", pet_blades, col, m_fl, thickness=0.002)
        add_bmesh_cluster_spheres("Daisy_Centers", centers, col, m_fl2, subdiv=2)

    elif ftype == "lily":
        # Lírio / Lírio-da-paz: folhas lanceoladas + flores em taça/espata
        for i in range(12):
            ang = math.radians(i * 30)
            blades.append((Vector((math.cos(ang) * 0.03, math.sin(ang) * 0.03, soil_z)), ang - math.pi * 0.5, 32.0, 0.32, 0.085, 0.11))
        fl_blades = []
        centers = []
        for k in range(4):
            ang = math.radians(k * 90 + 20)
            p0 = Vector((0.0, 0.0, soil_z))
            p1 = Vector((math.cos(ang) * 0.08, math.sin(ang) * 0.08, soil_z + 0.38 + (k % 2) * 0.07))
            segs.append((p0, p1, 0.006))
            centers.append((p1 + Vector((0, 0, 0.025)), 0.012, (0.8, 0.8, 3.2)))
            for p_i in range(5):
                pa = math.radians(p_i * 72 + k * 15)
                fl_blades.append((p1, pa, 46.0, 0.11, 0.048, 0.025))
        add_blade_group("Lily_Petals", fl_blades, col, m_fl, thickness=0.0025)
        add_bmesh_cluster_spheres("Lily_Stamens", centers, col, m_fl2, subdiv=1)

    else:
        # Vaso florido cheio (Begônia, Gerânio, Petúnia, Onze-horas, Cravina, Vinca, Amor-perfeito)
        leaf_spheres = []
        fl_spheres2 = []
        for i in range(10):
            ang = math.radians(i * 36)
            r = rng.uniform(0.05, 0.12)
            leaf_spheres.append((Vector((math.cos(ang) * r, math.sin(ang) * r, soil_z + rng.uniform(0.06, 0.14))), rng.uniform(0.065, 0.095), (1.1, 1.1, 0.78)))
        for k in range(14):
            ang = k * math.radians(137.5)
            r = math.sqrt((k + 0.5) / 14.0) * 0.14
            z = soil_z + 0.13 + (1.0 - r / 0.16) * 0.10 + rng.uniform(-0.02, 0.03)
            spheres.append((Vector((math.cos(ang) * r, math.sin(ang) * r, z)), rng.uniform(0.032, 0.046), (1.1, 1.1, 0.65)))
            if flower_rgb2 and k % 2 == 0:
                fl_spheres2.append((Vector((math.cos(ang) * r, math.sin(ang) * r, z + 0.016)), 0.018, (1.0, 1.0, 0.65)))
        add_bmesh_cluster_spheres("Mound_Leaves", leaf_spheres, col, m_leaf, subdiv=2)
        if fl_spheres2:
            add_bmesh_cluster_spheres("Mound_Flowers_Accent", fl_spheres2, col, m_fl2, subdiv=1)

    add_tubes_merged("Flower_Stems", segs, col, m_leaf, sides=8)
    add_blade_group("Flower_Leaves", blades, col, m_leaf, thickness=0.003)
    if spheres:
        add_bmesh_cluster_spheres("Flower_Blooms", spheres, col, m_fl, subdiv=2)


# ---------------------------------------------------------------------------
# 6. SUCULENTAS E CACTOS
# ---------------------------------------------------------------------------

def build_succulent_or_cactus(col, pal, spec: dict) -> None:
    rng = random.Random(spec.get("seed", 505))
    stype = spec.get("succ_type", "rosette")  # rosette | agave | sword | columnar | candelabro | barrel | jade | trailing
    body_rgb = spec.get("body_rgb", (0.24, 0.44, 0.28))
    accent_rgb = spec.get("accent_rgb", None)
    pot_style = spec.get("pot_style", "terracotta")

    if stype == "trailing":
        soil_z = add_hanging_pot(col, pal, radius=0.13, height=0.15, hang_z=0.58)
    else:
        soil_z = add_pot(col, pal, radius=0.14, height=0.20, pot_style=pot_style)

    m_body = mat_bot("Succ_Body", body_rgb, roughness=0.46, coat=0.14)
    m_acc = mat_bot("Succ_Accent", accent_rgb or (0.88, 0.22, 0.28), roughness=0.42, coat=0.15)

    if stype in ("rosette", "agave"):
        # Roseta em espiral de Fibonacci (Echeveria, Rosa-de-pedra, Agave, Babosa)
        is_agave = stype == "agave"
        n_leaves = 22 if is_agave else 28
        blades = []
        for k in range(n_leaves):
            t = k / n_leaves
            ang = k * math.radians(137.508)
            pitch = (78.0 - t * 62.0) if is_agave else (72.0 - t * 64.0)
            length = (0.14 + t * 0.28) if is_agave else (0.04 + t * 0.11)
            width = (0.048 + t * 0.025) if is_agave else (0.032 + t * 0.030)
            blades.append((Vector((0.0, 0.0, soil_z + 0.01 + (1.0 - t) * 0.03)), ang, pitch, length, width, 0.05 if is_agave else 0.015))
        add_blade_group("Succ_Rosette", blades, col, m_body, thickness=0.008 if not is_agave else 0.010)

    elif stype == "sword":
        # Espada-de-são-jorge: lâminas verticais eretas e levemente torcidas
        blades = []
        for k in range(11):
            ang = math.radians(k * (360 / 11) + rng.uniform(-10, 10))
            r = rng.uniform(0.015, 0.075)
            h = rng.uniform(0.42, 0.68)
            blades.append((Vector((math.cos(ang) * r, math.sin(ang) * r, soil_z)), ang, rng.uniform(76, 87), h, 0.068, 0.03))
        add_blade_group("Sword_Leaves", blades, col, m_body, thickness=0.006)

    elif stype in ("columnar", "candelabro"):
        # Cacto Mandacaru / Candelabro com costelas e braços
        def add_ribbed_col(prefix, base_p: Vector, top_p: Vector, rad: float):
            hc.add_tube(f"{prefix}_Core", base_p, top_p, rad * 0.85, col, m_body, vertices=12)
            vec = top_p - base_p
            for ri in range(6):
                ra = math.radians(ri * 60)
                off = Vector((math.cos(ra) * rad * 0.42, math.sin(ra) * rad * 0.42, 0.0))
                hc.add_tube(f"{prefix}_Rib_{ri}", base_p + off, top_p + off, rad * 0.36, col, m_body, vertices=8)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=rad * 0.88, location=top_p)
            cap = bpy.context.active_object
            cap.name = f"{prefix}_Cap"
            sr.link_to_collection(cap, col)
            sr.smooth_object(cap)
            sr.assign_material(cap, m_body)

        add_ribbed_col("Main", Vector((0, 0, soil_z)), Vector((0, 0, soil_z + 0.62)), 0.055)
        arms = 4 if stype == "candelabro" else 2
        for a in range(arms):
            ang = math.radians(a * (360 / arms) + 30)
            z_start = soil_z + 0.22 + (a % 2) * 0.12
            p_out = Vector((math.cos(ang) * 0.14, math.sin(ang) * 0.14, z_start + 0.04))
            p_up = p_out + Vector((0, 0, 0.24 + (a % 2) * 0.06))
            hc.add_tube(f"Arm_H_{a}", Vector((0, 0, z_start)), p_out, 0.036, col, m_body, vertices=10)
            add_ribbed_col(f"Arm_{a}", p_out, p_up, 0.038)

    elif stype == "barrel":
        # Cacto Ouriço esférico com costelas
        c_pos = Vector((0, 0, soil_z + 0.105))
        spheres = [(c_pos, 0.115, (1.0, 1.0, 0.92))]
        for r in range(10):
            ang = math.radians(r * 36)
            spheres.append((c_pos + Vector((math.cos(ang) * 0.065, math.sin(ang) * 0.065, 0.0)), 0.062, (0.85, 0.85, 1.35)))
        add_bmesh_cluster_spheres("Barrel_Cactus", spheres, col, m_body, subdiv=2)
        if accent_rgb:
            add_bmesh_cluster_spheres("Barrel_Crown", [(c_pos + Vector((0, 0, 0.105)), 0.035, (1.2, 1.2, 0.5))], col, m_acc, subdiv=2)

    elif stype == "jade":
        # Planta-jade / Sedum / Kalanchoe / Coroa-de-cristo: caule lenhoso + folhinhas carnudas + flores opcionais
        m_stem = mat_bark("Jade_Stem", (0.36, 0.26, 0.18), (0.22, 0.15, 0.10))
        segs = []
        leaves = []
        flowers = []
        for b in range(5):
            ang = math.radians(b * 72 + 15)
            p0 = Vector((0, 0, soil_z))
            p1 = Vector((math.cos(ang) * 0.09, math.sin(ang) * 0.09, soil_z + rng.uniform(0.14, 0.24)))
            segs.append((p0, p1, 0.012))
            for k in range(6):
                off = Vector((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), rng.uniform(-0.02, 0.08)))
                leaves.append((p1 + off, 0.026, (1.2, 0.85, 0.55)))
            if accent_rgb:
                for k in range(4):
                    off = Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), rng.uniform(0.04, 0.10)))
                    flowers.append((p1 + off, 0.018, (1.0, 1.0, 0.75)))
        add_tubes_merged("Jade_Stems", segs, col, m_stem, sides=8)
        add_bmesh_cluster_spheres("Jade_Leaves", leaves, col, m_body, subdiv=1)
        if flowers:
            add_bmesh_cluster_spheres("Jade_Flowers", flowers, col, m_acc, subdiv=1)

    elif stype == "trailing":
        # Rabo-de-burro / Colar-de-pérolas: cordões de bolinhas caindo do vaso suspenso
        beads = []
        for s in range(14):
            ang = math.radians(s * (360 / 14) + rng.uniform(-8, 8))
            drop_len = rng.uniform(0.32, 0.56)
            n_b = 14
            for k in range(n_b):
                t = k / (n_b - 1)
                r = 0.115 + math.sin(t * 1.4) * 0.04
                z = soil_z + 0.02 - t * drop_len
                beads.append((Vector((math.cos(ang) * r, math.sin(ang) * r, z)), 0.013 if accent_rgb is None else 0.010, (1.0, 1.0, 1.15)))
        add_bmesh_cluster_spheres("Trailing_Beads", beads, col, m_body, subdiv=1)


# ---------------------------------------------------------------------------
# 7. FORRAÇÕES E GRAMÍNEAS
# ---------------------------------------------------------------------------

def build_groundcover_or_grass(col, pal, spec: dict) -> None:
    rng = random.Random(spec.get("seed", 606))
    gtype = spec.get("grass_type", "turf")  # turf | clumping | plume
    leaf_rgb = spec.get("leaf_rgb", (0.16, 0.42, 0.12))
    flower_rgb = spec.get("flower_rgb", None)
    plume_rgb = spec.get("plume_rgb", (0.86, 0.80, 0.68))

    m_leaf = mat_bot("Grass_Leaf", leaf_rgb, roughness=0.52, coat=0.08)

    if gtype == "turf":
        # Placa/tapete de forração natural (0.70m x 0.70m) com solo abaixo e dezenas de folhinhas/folhagem
        hc.add_box("Turf_Soil", (0.0, 0.0, 0.020), (0.72, 0.72, 0.040), col, pal["soil"], bevel_width=0.008)
        blades = []
        flowers = []
        for i in range(95):
            x = rng.uniform(-0.32, 0.32)
            y = rng.uniform(-0.32, 0.32)
            yaw = rng.uniform(0, math.tau)
            blades.append((Vector((x, y, 0.036)), yaw, rng.uniform(22, 65), rng.uniform(0.06, 0.11), rng.uniform(0.024, 0.046), 0.03))
            if flower_rgb and i % 5 == 0:
                flowers.append((Vector((x, y, 0.095)), 0.016, (1.1, 1.1, 0.65)))
        add_blade_group("Turf_Blades", blades, col, m_leaf, thickness=0.0025)
        if flower_rgb and flowers:
            m_fl = mat_bot("Turf_Flowers", flower_rgb, roughness=0.42, coat=0.10)
            add_bmesh_cluster_spheres("Turf_Flower_Dots", flowers, col, m_fl, subdiv=1)
    else:
        # Touceira de gramínea ornamental (Liríope, Moréia, Capim-do-texas, Capim-dos-pampas, Rabo-de-gato)
        base_z = add_ground_mound(col, pal, radius=0.26, height=0.05, grass_ring=False)
        blades = []
        n_b = 42
        h_blade = spec.get("blade_len", 0.58)
        for i in range(n_b):
            ang = math.radians(i * (360 / n_b) + rng.uniform(-6, 6))
            r = rng.uniform(0.01, 0.10)
            blades.append((Vector((math.cos(ang) * r, math.sin(ang) * r, base_z)), ang - math.pi * 0.5, rng.uniform(35, 72), h_blade * rng.uniform(0.75, 1.15), 0.024, h_blade * 0.42))
        add_blade_group("Grass_Clump", blades, col, m_leaf, thickness=0.002)

        if gtype == "plume" or flower_rgb:
            segs = []
            plumes = []
            m_pl = mat_bot("Grass_Plume", flower_rgb or plume_rgb, roughness=0.68, coat=0.0)
            n_p = 7
            h_plume = spec.get("plume_height", 1.15)
            for k in range(n_p):
                ang = math.radians(k * (360 / n_p) + 15)
                r = rng.uniform(0.02, 0.09)
                p0 = Vector((math.cos(ang) * r * 0.4, math.sin(ang) * r * 0.4, base_z))
                p1 = Vector((math.cos(ang) * r * 2.0, math.sin(ang) * r * 2.0, base_z + h_plume * rng.uniform(0.82, 1.05)))
                segs.append((p0, p1, 0.0045))
                for s in range(5):
                    sp = p0.lerp(p1, 0.72 + s * 0.07)
                    plumes.append((sp, 0.038 * (1.15 - s * 0.12), (0.85, 0.85, 2.2)))
            add_tubes_merged("Plume_Stalks", segs, col, m_leaf, sides=6)
            add_bmesh_cluster_spheres("Plume_Heads", plumes, col, m_pl, subdiv=2)


# ---------------------------------------------------------------------------
# 8. TREPADEIRAS E PLANTAS PENDENTES
# ---------------------------------------------------------------------------

def build_climber_or_hanging(col, pal, spec: dict) -> None:
    rng = random.Random(spec.get("seed", 707))
    ctype = spec.get("climb_type", "trellis")  # trellis | hanging
    leaf_rgb = spec.get("leaf_rgb", (0.12, 0.34, 0.10))
    flower_rgb = spec.get("flower_rgb", None)

    m_leaf = mat_bot("Vine_Leaf", leaf_rgb, roughness=0.44, coat=0.14)
    m_stem = mat_bot("Vine_Stem", (0.16, 0.28, 0.10), roughness=0.62, coat=0.04)

    if ctype == "trellis":
        soil_z = add_trellis(col, pal, width=0.80, height=1.62)
        segs = []
        leaves = []
        flowers = []
        # 4 ramos trepando em zigue-zague pela treliça
        for v_i in range(4):
            vx = -0.26 + v_i * 0.175
            pts = []
            for s in range(7):
                t = s / 6.0
                px = vx + math.sin(t * 4.5 + v_i) * 0.09
                py = 0.07 + math.sin(t * 3.0) * 0.03
                pz = soil_z + t * 1.28
                pts.append(Vector((px, py, pz)))
            for s in range(len(pts) - 1):
                segs.append((pts[s], pts[s + 1], 0.007))
                mid = pts[s].lerp(pts[s + 1], 0.5)
                for _ in range(3):
                    off = Vector((rng.uniform(-0.08, 0.08), rng.uniform(-0.06, 0.02), rng.uniform(-0.05, 0.05)))
                    leaves.append((mid + off, rng.uniform(0.055, 0.085), (1.1, 0.75, 1.0)))
                if flower_rgb:
                    for _ in range(2):
                        off = Vector((rng.uniform(-0.09, 0.09), rng.uniform(-0.08, -0.02), rng.uniform(-0.04, 0.06)))
                        flowers.append((mid + off, rng.uniform(0.032, 0.052), (1.0, 0.8, 1.0)))
        add_tubes_merged("Vine_Stems", segs, col, m_stem, sides=8)
        add_bmesh_cluster_spheres("Vine_Foliage", leaves, col, m_leaf, subdiv=1)
        if flower_rgb and flowers:
            m_fl = mat_bot("Vine_Flowers", flower_rgb, roughness=0.38, coat=0.14)
            add_bmesh_cluster_spheres("Vine_Blooms", flowers, col, m_fl, subdiv=2)
    else:
        # Planta pendente em vaso elevado com suporte (Samambaia, Renda-portuguesa, Jiboia-pendente, Aspargo)
        soil_z = add_hanging_pot(col, pal, radius=0.15, height=0.16, hang_z=0.62)
        blades = []
        n_fronds = spec.get("n_fronds", 26)
        flen = spec.get("frond_len", 0.52)
        fwid = spec.get("frond_wid", 0.085)
        for i in range(n_fronds):
            ang = math.radians(i * (360 / n_fronds) + rng.uniform(-8, 8))
            tier = i % 3
            pitch = 34.0 if tier == 0 else (8.0 if tier == 1 else -18.0)
            drop = flen * (0.55 if tier == 0 else (0.78 if tier == 1 else 0.95))
            r0 = 0.03 + tier * 0.035
            blades.append((Vector((math.cos(ang) * r0, math.sin(ang) * r0, soil_z + 0.02)), ang - math.pi * 0.5, pitch, flen * rng.uniform(0.82, 1.12), fwid, drop))
        add_blade_group("Hanging_Fronds", blades, col, m_leaf, thickness=0.0025)


# ---------------------------------------------------------------------------
# Dispatcher unificado
# ---------------------------------------------------------------------------

def build_plant_from_spec(col, pal, spec: dict) -> None:
    kind = spec["kind"]
    if kind == "tree":
        build_ornamental_tree(col, pal, spec)
    elif kind == "palm":
        build_palm_tree(col, pal, spec)
    elif kind == "tropical":
        build_tropical_foliage(col, pal, spec)
    elif kind == "shrub":
        build_shrub(col, pal, spec)
    elif kind == "flower":
        build_flower_plant(col, pal, spec)
    elif kind == "succulent":
        build_succulent_or_cactus(col, pal, spec)
    elif kind == "grass":
        build_groundcover_or_grass(col, pal, spec)
    elif kind == "climber":
        build_climber_or_hanging(col, pal, spec)
    else:
        raise ValueError(f"Tipo botânico desconhecido: {kind}")
