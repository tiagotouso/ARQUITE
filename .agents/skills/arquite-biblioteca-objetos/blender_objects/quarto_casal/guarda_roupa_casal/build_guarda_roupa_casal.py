"""
build_guarda_roupa_casal.py — Guarda-roupa de casal todo em madeira (2.20m x 0.58m x 2.20m)
6 portas estilo shaker (2 centrais com espelhos embutidos), 3 gavetas centrais externas,
cornija superior, puxadores metálicos preto fosco, 8 pés com sapatas, cabideiro lateral
e traseira realista com 3 painéis MDF, 2 perfis H, sarrafos e parafusos.
Gera guarda_roupa_casal.blend + 000.png, 090.png, 180.png e 270.png.
"""

from __future__ import annotations

import math
import os
import sys

import bpy

# Importa o helper studio_render.py da skill arquite-biblioteca-objetos
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
SKILL_SCRIPTS = os.path.join(
    WORKSPACE_ROOT, ".agents", "skills", "arquite-biblioteca-objetos", "scripts"
)
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

import studio_render as sr  # noqa: E402


# ---------------------------------------------------------------------------
# Helpers de marcenaria
# ---------------------------------------------------------------------------

def add_box(
    name: str,
    center: tuple[float, float, float],
    dims: tuple[float, float, float],
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    bevel_width: float = 0.0025,
    bevel_segments: int = 3,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    sr.link_to_collection(obj, col)
    if bevel_width > 0.0:
        sr.add_bevel(obj, width=bevel_width, segments=bevel_segments)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)
    return obj


def add_cylinder(
    name: str,
    center: tuple[float, float, float],
    radius: float,
    depth: float,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0),
    vertices: int = 24,
    bevel_width: float = 0.0,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth, location=center, rotation=rotation
    )
    obj = bpy.context.active_object
    obj.name = name
    sr.link_to_collection(obj, col)
    if bevel_width > 0.0:
        sr.add_bevel(obj, width=bevel_width, segments=2)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)
    return obj


def add_bar_handle(
    name_prefix: str,
    center: tuple[float, float, float],
    length: float,
    orientation: str,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
) -> None:
    cx, cy, cz = center
    standoff = 0.024
    bar_r = 0.0068
    post_r = 0.0046
    post_offset = length * 0.38

    if orientation == "V":
        add_box(
            f"{name_prefix}_Bar",
            (cx, cy - standoff, cz),
            (bar_r * 1.9, bar_r * 1.6, length),
            col,
            mat,
            bevel_width=0.002,
        )
        for s_idx, dz in enumerate((-post_offset, post_offset)):
            add_cylinder(
                f"{name_prefix}_Post_{s_idx}",
                (cx, cy - standoff * 0.5, cz + dz),
                radius=post_r,
                depth=standoff,
                col=col,
                mat=mat,
                rotation=(math.radians(90), 0.0, 0.0),
                bevel_width=0.0008,
            )
    else:
        add_box(
            f"{name_prefix}_Bar",
            (cx, cy - standoff, cz),
            (length, bar_r * 1.6, bar_r * 1.9),
            col,
            mat,
            bevel_width=0.002,
        )
        for s_idx, dx in enumerate((-post_offset, post_offset)):
            add_cylinder(
                f"{name_prefix}_Post_{s_idx}",
                (cx + dx, cy - standoff * 0.5, cz),
                radius=post_r,
                depth=standoff,
                col=col,
                mat=mat,
                rotation=(math.radians(90), 0.0, 0.0),
                bevel_width=0.0008,
            )


def add_shaker_door(
    name_prefix: str,
    x_min: float,
    x_max: float,
    z_min: float,
    z_max: float,
    y_front: float,
    thickness: float,
    col: bpy.types.Collection,
    mat_door: bpy.types.Material,
    frame_w: float = 0.044,
    recess: float = 0.0065,
) -> None:
    w = x_max - x_min
    h = z_max - z_min
    cx = (x_min + x_max) * 0.5
    cz = (z_min + z_max) * 0.5
    cy_back = y_front + thickness * 0.5

    inner_t = thickness - recess
    add_box(
        f"{name_prefix}_Panel",
        (cx, y_front + recess + inner_t * 0.5, cz),
        (w - frame_w * 1.7, inner_t, h - frame_w * 1.7),
        col,
        mat_door,
        bevel_width=0.0012,
    )
    add_box(
        f"{name_prefix}_Stile_L",
        (x_min + frame_w * 0.5, cy_back, cz),
        (frame_w, thickness, h),
        col,
        mat_door,
        bevel_width=0.002,
    )
    add_box(
        f"{name_prefix}_Stile_R",
        (x_max - frame_w * 0.5, cy_back, cz),
        (frame_w, thickness, h),
        col,
        mat_door,
        bevel_width=0.002,
    )
    inner_w = w - 2.0 * frame_w + 0.002
    add_box(
        f"{name_prefix}_Rail_Top",
        (cx, cy_back, z_max - frame_w * 0.5),
        (inner_w, thickness, frame_w),
        col,
        mat_door,
        bevel_width=0.002,
    )
    add_box(
        f"{name_prefix}_Rail_Bot",
        (cx, cy_back, z_min + frame_w * 0.5),
        (inner_w, thickness, frame_w),
        col,
        mat_door,
        bevel_width=0.002,
    )


def build_double_wardrobe(col: bpy.types.Collection) -> None:
    # ------------------------------------------------------------------
    # Materiais PBR (todo em madeira freijó/nogueira quente + ferragens)
    # ------------------------------------------------------------------
    mat_wood = sr.make_wood(
        "Wood_Freijo_Casal",
        color_light=(0.39, 0.22, 0.11, 1.0),
        color_dark=(0.18, 0.095, 0.042, 1.0),
        roughness=0.36,
        grain_scale=4.0,
    )
    mat_back_mdf = sr.make_wood(
        "MDF_Back_Natural",
        color_light=(0.54, 0.42, 0.30, 1.0),
        color_dark=(0.40, 0.30, 0.20, 1.0),
        roughness=0.68,
        grain_scale=8.0,
    )
    mat_metal_black = sr.make_metal(
        "Metal_Preto_Fosco",
        color=(0.055, 0.055, 0.06, 1.0),
        roughness=0.32,
        brushed=True,
    )
    mat_steel = sr.make_metal(
        "Metal_Inox",
        color=(0.76, 0.78, 0.80, 1.0),
        roughness=0.22,
        brushed=False,
    )
    mat_mirror = sr.make_metal(
        "Espelho_Prata",
        color=(0.94, 0.96, 0.97, 1.0),
        roughness=0.015,
        brushed=False,
    )
    mat_rubber = sr.make_rubber("Sapata_Borracha")

    # ------------------------------------------------------------------
    # Dimensões globais (em metros) — frente aponta para -Y
    # ------------------------------------------------------------------
    W = 2.20        # largura total (6 portas)
    D = 0.58        # profundidade da carcaça
    H = 2.20        # altura total (incluindo cornija)
    t = 0.024       # espessura das chapas estruturais
    foot_h = 0.075  # altura dos pés
    pad_h = 0.008   # altura da sapata de borracha
    base_z = foot_h
    top_t = 0.026
    crown_h = 0.028 # moldura/cornija superior
    top_z = H - crown_h - top_t
    body_h = top_z - base_z

    half_w = W * 0.5
    half_d = D * 0.5
    y_front_body = -half_d
    y_back_body = half_d

    # ------------------------------------------------------------------
    # 1. 8 Pés estruturais com sapatas de borracha + rodapé recuado
    # ------------------------------------------------------------------
    foot_xs = (-half_w + 0.075, -W / 6.0, W / 6.0, half_w - 0.075)
    foot_ys = (-half_d + 0.070, half_d - 0.070)
    for ix, fx in enumerate(foot_xs):
        for iy, fy in enumerate(foot_ys):
            add_cylinder(
                f"Foot_Pad_{ix}_{iy}",
                (fx, fy, pad_h * 0.5),
                radius=0.021,
                depth=pad_h,
                col=col,
                mat=mat_rubber,
            )
            add_box(
                f"Foot_{ix}_{iy}",
                (fx, fy, pad_h + (foot_h - pad_h) * 0.5),
                (0.046, 0.046, foot_h - pad_h),
                col,
                mat_metal_black,
                bevel_width=0.003,
            )

    # Rodapé recuado frontal e traseiro
    add_box(
        "Plinth_Front",
        (0.0, y_front_body + 0.045, base_z - 0.028),
        (W - 0.14, 0.022, 0.056),
        col,
        mat_wood,
        bevel_width=0.002,
    )
    add_box(
        "Plinth_Back",
        (0.0, y_back_body - 0.045, base_z - 0.028),
        (W - 0.14, 0.022, 0.056),
        col,
        mat_wood,
        bevel_width=0.002,
    )

    # ------------------------------------------------------------------
    # 2. Carcaça principal (Base, Laterais, Tampo, Cornija, 2 Divisórias)
    # ------------------------------------------------------------------
    add_box(
        "Carcass_Bottom",
        (0.0, 0.0, base_z + t * 0.5),
        (W, D, t),
        col,
        mat_wood,
        bevel_width=0.0025,
    )
    side_h = body_h - t
    side_cz = base_z + t + side_h * 0.5
    add_box(
        "Carcass_Side_L",
        (-half_w + t * 0.5, 0.0, side_cz),
        (t, D, side_h),
        col,
        mat_wood,
        bevel_width=0.0025,
    )
    add_box(
        "Carcass_Side_R",
        (half_w - t * 0.5, 0.0, side_cz),
        (t, D, side_h),
        col,
        mat_wood,
        bevel_width=0.0025,
    )
    # Tampo superior principal
    add_box(
        "Carcass_Top",
        (0.0, -0.005, top_z + top_t * 0.5),
        (W + 0.016, D + 0.014, top_t),
        col,
        mat_wood,
        bevel_width=0.003,
    )
    # Cornija superior em degrau (acabamento elegante de guarda-roupa de casal)
    add_box(
        "Carcass_Crown",
        (0.0, -0.009, H - crown_h * 0.5),
        (W + 0.030, D + 0.024, crown_h),
        col,
        mat_wood,
        bevel_width=0.0035,
    )
    # Duas divisórias internas (separando os 3 módulos: Esq / Centro / Dir)
    for d_idx, div_x in enumerate((-W / 6.0, W / 6.0)):
        add_box(
            f"Carcass_Divider_{d_idx}",
            (div_x, 0.01, side_cz),
            (0.020, D - 0.04, side_h),
            col,
            mat_wood,
            bevel_width=0.001,
        )

    # ------------------------------------------------------------------
    # 3. Traseira realista (180°): 3 painéis MDF + 2 perfis H + sarrafos + parafusos
    # ------------------------------------------------------------------
    back_y = y_back_body - 0.011
    back_t = 0.006
    inner_w = W - 2.0 * t
    inner_h = side_h
    panel_w = (inner_w - 0.024) / 3.0

    for p_idx, px in enumerate((-panel_w - 0.010, 0.0, panel_w + 0.010)):
        add_box(
            f"Back_Panel_{p_idx}",
            (px, back_y, side_cz),
            (panel_w, back_t, inner_h),
            col,
            mat_back_mdf,
            bevel_width=0.0005,
        )

    # 2 Perfis H verticais nas junções
    h_xs = (-W / 6.0, W / 6.0)
    for h_idx, hx in enumerate(h_xs):
        add_box(
            f"Back_H_Profile_{h_idx}",
            (hx, back_y + 0.002, side_cz),
            (0.020, 0.010, inner_h),
            col,
            mat_wood,
            bevel_width=0.001,
        )

    # 3 Sarrafos horizontais de travamento
    for b_idx, bz in enumerate((base_z + t + 0.04, side_cz, top_z - 0.04)):
        add_box(
            f"Back_Brace_{b_idx}",
            (0.0, back_y + 0.005, bz),
            (inner_w, 0.009, 0.058),
            col,
            mat_wood,
            bevel_width=0.001,
        )

    # Parafusos metálicos ao longo das laterais e perfis H
    screw_zs = [base_z + 0.08 + i * 0.33 for i in range(7)]
    screw_xs = (-half_w + t * 0.5, -W / 6.0, W / 6.0, half_w - t * 0.5)
    for sz_i, sz in enumerate(screw_zs):
        for sx_i, sx in enumerate(screw_xs):
            add_cylinder(
                f"Back_Screw_{sz_i}_{sx_i}",
                (sx, y_back_body + 0.001, sz),
                radius=0.0042,
                depth=0.003,
                col=col,
                mat=mat_steel,
                rotation=(math.radians(90), 0.0, 0.0),
                vertices=12,
            )

    # ------------------------------------------------------------------
    # 4. Frente (0° em -Y): 6 portas shaker + 2 espelhos centrais + 3 gavetas centrais
    # ------------------------------------------------------------------
    door_t = 0.022
    gap = 0.004
    y_door_front = y_front_body - door_t

    x_left_edge = -half_w + 0.005
    x_right_edge = half_w - 0.005
    col_w = (x_right_edge - x_left_edge - 5.0 * gap) / 6.0

    # Intervalos X das 6 portas (0..5)
    cols = []
    for i in range(6):
        xmin = x_left_edge + i * (col_w + gap)
        cols.append((xmin, xmin + col_w))

    z_bot_front = base_z + 0.004
    z_top_front = top_z - 0.004

    # 3 Gavetas externas centrais (colunas 2 + 3)
    drawer_h = 0.195
    z_d1_min = z_bot_front
    z_d1_max = z_d1_min + drawer_h
    z_d2_min = z_d1_max + gap
    z_d2_max = z_d2_min + drawer_h
    z_d3_min = z_d2_max + gap
    z_d3_max = z_d3_min + drawer_h

    z_center_doors_min = z_d3_max + gap

    # Portas 0, 1 (esquerda, altura total) e 4, 5 (direita, altura total)
    for idx in (0, 1, 4, 5):
        xmin, xmax = cols[idx]
        add_shaker_door(
            f"Door_{idx}",
            xmin, xmax, z_bot_front, z_top_front,
            y_door_front, door_t, col, mat_wood,
            frame_w=0.044,
        )

    # Portas centrais 2 e 3 (acima das 3 gavetas) com espelhos verticais embutidos
    for idx in (2, 3):
        xmin, xmax = cols[idx]
        add_shaker_door(
            f"Door_{idx}_MirrorFrame",
            xmin, xmax, z_center_doors_min, z_top_front,
            y_door_front, door_t, col, mat_wood,
            frame_w=0.040,
            recess=0.007,
        )
        m_margin = 0.042
        m_w = (xmax - xmin) - 2.0 * m_margin
        m_h = (z_top_front - z_center_doors_min) - 2.0 * m_margin
        add_box(
            f"Door_{idx}_Mirror",
            ((xmin + xmax) * 0.5, y_door_front + 0.0045, (z_center_doors_min + z_top_front) * 0.5),
            (m_w, 0.004, m_h),
            col,
            mat_mirror,
            bevel_width=0.0008,
        )

    # 3 Gavetas centrais em madeira
    drawer_w = cols[3][1] - cols[2][0]
    drawer_cx = (cols[2][0] + cols[3][1]) * 0.5
    drawer_bands = ((z_d1_min, z_d1_max), (z_d2_min, z_d2_max), (z_d3_min, z_d3_max))
    for d_idx, (zd_min, zd_max) in enumerate(drawer_bands):
        add_box(
            f"Drawer_Front_{d_idx}",
            (drawer_cx, y_door_front + door_t * 0.5, (zd_min + zd_max) * 0.5),
            (drawer_w, door_t, zd_max - zd_min),
            col,
            mat_wood,
            bevel_width=0.0025,
        )
        add_bar_handle(
            f"Drawer_Handle_{d_idx}",
            (drawer_cx, y_door_front, (zd_min + zd_max) * 0.5),
            length=0.24,
            orientation="H",
            col=col,
            mat=mat_metal_black,
        )

    # Puxadores verticais em pares nas 6 portas
    handle_z = 1.20
    # Par esquerdo: porta 0 (borda direita) e porta 1 (borda esquerda)
    add_bar_handle("Handle_0", (cols[0][1] - 0.024, y_door_front, handle_z), 0.30, "V", col, mat_metal_black)
    add_bar_handle("Handle_1", (cols[1][0] + 0.024, y_door_front, handle_z), 0.30, "V", col, mat_metal_black)
    # Par central (espelhos): porta 2 (borda direita) e porta 3 (borda esquerda)
    add_bar_handle("Handle_2", (cols[2][1] - 0.022, y_door_front, handle_z), 0.30, "V", col, mat_metal_black)
    add_bar_handle("Handle_3", (cols[3][0] + 0.022, y_door_front, handle_z), 0.30, "V", col, mat_metal_black)
    # Par direito: porta 4 (borda direita) e porta 5 (borda esquerda)
    add_bar_handle("Handle_4", (cols[4][1] - 0.024, y_door_front, handle_z), 0.30, "V", col, mat_metal_black)
    add_bar_handle("Handle_5", (cols[5][0] + 0.024, y_door_front, handle_z), 0.30, "V", col, mat_metal_black)

    # Fechadura cilíndrica discreta na porta 3 (central direita)
    add_cylinder(
        "Door_Lock_Rim",
        (cols[3][0] + 0.022, y_door_front - 0.0015, handle_z - 0.22),
        radius=0.011,
        depth=0.004,
        col=col,
        mat=mat_steel,
        rotation=(math.radians(90), 0.0, 0.0),
    )
    add_box(
        "Door_Lock_Slot",
        (cols[3][0] + 0.022, y_door_front - 0.0038, handle_z - 0.22),
        (0.0025, 0.0015, 0.009),
        col,
        mat_metal_black,
        bevel_width=0.0,
    )

    # ------------------------------------------------------------------
    # 5. Detalhes laterais (90° em +X e 270° em -X): cabideiro + tapa-furos
    # ------------------------------------------------------------------
    hook_z = 1.56
    add_box(
        "Side_Hook_Plate",
        (half_w + 0.004, 0.0, hook_z),
        (0.008, 0.18, 0.038),
        col,
        mat_metal_black,
        bevel_width=0.0018,
    )
    for p_idx, py in enumerate((-0.055, 0.055)):
        add_cylinder(
            f"Side_Hook_Peg_{p_idx}",
            (half_w + 0.028, py, hook_z),
            radius=0.006,
            depth=0.044,
            col=col,
            mat=mat_metal_black,
            rotation=(0.0, math.radians(90), 0.0),
            bevel_width=0.0015,
        )
        add_cylinder(
            f"Side_Hook_Cap_{p_idx}",
            (half_w + 0.050, py, hook_z),
            radius=0.010,
            depth=0.006,
            col=col,
            mat=mat_steel,
            rotation=(0.0, math.radians(90), 0.0),
            bevel_width=0.001,
        )

    cap_zs = (base_z + t * 0.5, 0.56, 1.10, 1.64, top_z - 0.02)
    cap_ys = (-half_d + 0.085, half_d - 0.085)
    for side_sign, side_label in ((-1.0, "L"), (1.0, "R")):
        for cz_i, cz_val in enumerate(cap_zs):
            for cy_i, cy_val in enumerate(cap_ys):
                add_cylinder(
                    f"Side_Cap_{side_label}_{cz_i}_{cy_i}",
                    (side_sign * (half_w + 0.0006), cy_val, cz_val),
                    radius=0.0055,
                    depth=0.0015,
                    col=col,
                    mat=mat_wood,
                    rotation=(0.0, math.radians(90), 0.0),
                    vertices=16,
                )


def main() -> None:
    out_dir = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else SCRIPT_DIR
    sr.reset_scene()
    col = sr.create_collection("Guarda_Roupa_Casal")
    build_double_wardrobe(col)
    sr.finalize_and_render(
        collection=col,
        output_dir=out_dir,
        asset_name="guarda_roupa_casal",
        resolution=(1200, 1200),
        engine="CYCLES",
        samples=48,
        elevation_deg=13.0,
        angles=(0, 90, 180, 270),
        margin_factor=0.98,
    )


if __name__ == "__main__":
    main()
