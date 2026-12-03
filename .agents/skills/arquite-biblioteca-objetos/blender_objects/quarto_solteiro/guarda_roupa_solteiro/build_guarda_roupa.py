"""
build_guarda_roupa.py — Guarda-roupa de solteiro detalhado (1.20m x 0.54m x 2.05m)
3 portas (1 com espelho embutido), 2 gavetas inferiores externas, puxadores metálicos,
pés com sapatas, gancho lateral e acabamento traseiro realista (perfil H + parafusos).
Gera guarda_roupa_solteiro.blend + 000.png, 090.png, 180.png e 270.png.
"""

from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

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
# Helpers de construção de peças de marcenaria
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
    """Cria uma peça prismática (chapa/sarrafo/porta) com bevel e smooth."""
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
    """
    Cria um puxador metálico tipo alça/barra em -Y (face frontal da porta/gaveta).
    orientation: 'V' (vertical) ou 'H' (horizontal).
    """
    cx, cy, cz = center
    standoff = 0.022
    bar_r = 0.0065
    post_r = 0.0045
    post_offset = length * 0.38

    if orientation == "V":
        # Barra principal vertical
        add_box(
            f"{name_prefix}_Bar",
            (cx, cy - standoff, cz),
            (bar_r * 1.9, bar_r * 1.6, length),
            col,
            mat,
            bevel_width=0.002,
        )
        # Dois suportes de fixação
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
        # Barra principal horizontal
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
    frame_w: float = 0.048,
    recess: float = 0.006,
) -> None:
    """Cria uma porta estilo shaker (painel central recuado + moldura perimetral)."""
    w = x_max - x_min
    h = z_max - z_min
    cx = (x_min + x_max) * 0.5
    cz = (z_min + z_max) * 0.5
    cy_back = y_front + thickness * 0.5

    # Painel central levemente recuado
    inner_t = thickness - recess
    add_box(
        f"{name_prefix}_Panel",
        (cx, y_front + recess + inner_t * 0.5, cz),
        (w - frame_w * 1.7, inner_t, h - frame_w * 1.7),
        col,
        mat_door,
        bevel_width=0.0012,
    )
    # Montantes verticais (esquerdo e direito)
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
    # Travessas horizontais (superior e inferior)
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


def build_wardrobe(col: bpy.types.Collection) -> None:
    # ------------------------------------------------------------------
    # Materiais PBR
    # ------------------------------------------------------------------
    mat_wood = sr.make_wood(
        "Wood_Freijo",
        color_light=(0.42, 0.25, 0.13, 1.0),
        color_dark=(0.20, 0.11, 0.05, 1.0),
        roughness=0.38,
        grain_scale=4.5,
    )
    mat_back_mdf = sr.make_wood(
        "MDF_Back_Natural",
        color_light=(0.56, 0.44, 0.31, 1.0),
        color_dark=(0.42, 0.32, 0.22, 1.0),
        roughness=0.68,
        grain_scale=10.0,
    )
    mat_door_offwhite = sr.make_ceramic(
        "Laca_OffWhite_Acetinada",
        color=(0.86, 0.84, 0.80, 1.0),
        roughness=0.28,
        coat_weight=0.18,
    )
    mat_metal_black = sr.make_metal(
        "Metal_Preto_Fosco",
        color=(0.06, 0.06, 0.065, 1.0),
        roughness=0.34,
        brushed=True,
    )
    mat_steel = sr.make_metal(
        "Metal_Inox_Parafuso",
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
    W = 1.20       # largura total
    D = 0.54       # profundidade da carcaça
    H = 2.05       # altura total
    t = 0.022      # espessura das chapas estruturais
    foot_h = 0.075 # altura dos pés
    pad_h = 0.008  # altura da sapata de borracha
    base_z = foot_h
    top_t = 0.026
    body_h = H - base_z - top_t

    half_w = W * 0.5
    half_d = D * 0.5
    y_front_body = -half_d
    y_back_body = half_d

    # ------------------------------------------------------------------
    # 1. Pés estruturais com sapatas de borracha + rodapé recuado
    # ------------------------------------------------------------------
    foot_xs = (-half_w + 0.065, 0.0, half_w - 0.065)
    foot_ys = (-half_d + 0.065, half_d - 0.065)
    for ix, fx in enumerate(foot_xs):
        for iy, fy in enumerate(foot_ys):
            # Sapata de borracha em contato com o chão
            add_cylinder(
                f"Foot_Pad_{ix}_{iy}",
                (fx, fy, pad_h * 0.5),
                radius=0.020,
                depth=pad_h,
                col=col,
                mat=mat_rubber,
            )
            # Pé metálico/escuro levemente robusto
            add_box(
                f"Foot_{ix}_{iy}",
                (fx, fy, pad_h + (foot_h - pad_h) * 0.5),
                (0.044, 0.044, foot_h - pad_h),
                col,
                mat_metal_black,
                bevel_width=0.003,
            )

    # Travessa/rodapé recuado sob a base
    add_box(
        "Plinth_Front",
        (0.0, y_front_body + 0.045, base_z - 0.028),
        (W - 0.12, 0.020, 0.056),
        col,
        mat_wood,
        bevel_width=0.002,
    )
    add_box(
        "Plinth_Back",
        (0.0, y_back_body - 0.045, base_z - 0.028),
        (W - 0.12, 0.020, 0.056),
        col,
        mat_wood,
        bevel_width=0.002,
    )

    # ------------------------------------------------------------------
    # 2. Carcaça principal (Laterais, Base, Tampo com leve beiral, Divisória)
    # ------------------------------------------------------------------
    # Base inferior
    add_box(
        "Carcass_Bottom",
        (0.0, 0.0, base_z + t * 0.5),
        (W, D, t),
        col,
        mat_wood,
        bevel_width=0.0025,
    )
    # Laterais esquerda e direita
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
    # Tampo superior com leve overhang frontal/lateral (+8 mm) e cornija limpa
    add_box(
        "Carcass_Top",
        (0.0, -0.004, H - top_t * 0.5),
        (W + 0.014, D + 0.012, top_t),
        col,
        mat_wood,
        bevel_width=0.003,
    )
    # Divisória interna vertical (entre seção esquerda 2 portas e direita 1 porta)
    div_x = half_w - (W / 3.0)
    add_box(
        "Carcass_Divider",
        (div_x, 0.01, side_cz),
        (0.018, D - 0.04, side_h),
        col,
        mat_wood,
        bevel_width=0.001,
    )

    # ------------------------------------------------------------------
    # 3. Traseira realista (180°): 2 chapas de MDF + perfil H + sarrafos + parafusos
    # ------------------------------------------------------------------
    back_y = y_back_body - 0.010
    back_t = 0.006
    inner_w = W - 2.0 * t
    inner_h = side_h
    panel_w = inner_w * 0.5 - 0.004

    # Duas chapas de fundo
    add_box(
        "Back_Panel_L",
        (-panel_w * 0.5 - 0.004, back_y, side_cz),
        (panel_w, back_t, inner_h),
        col,
        mat_back_mdf,
        bevel_width=0.0005,
    )
    add_box(
        "Back_Panel_R",
        (panel_w * 0.5 + 0.004, back_y, side_cz),
        (panel_w, back_t, inner_h),
        col,
        mat_back_mdf,
        bevel_width=0.0005,
    )
    # Perfil H central de união
    add_box(
        "Back_H_Profile",
        (0.0, back_y + 0.002, side_cz),
        (0.018, 0.010, inner_h),
        col,
        mat_wood,
        bevel_width=0.001,
    )
    # Sarrafos horizontais traseiros de travamento (topo, meio, base)
    for idx, bz in enumerate((base_z + t + 0.04, side_cz, H - top_t - 0.04)):
        add_box(
            f"Back_Brace_{idx}",
            (0.0, back_y + 0.005, bz),
            (inner_w, 0.009, 0.055),
            col,
            mat_wood,
            bevel_width=0.001,
        )
    # Parafusos metálicos ao longo das bordas traseiras
    screw_zs = [base_z + 0.08 + i * 0.30 for i in range(7)]
    for sz_i, sz in enumerate(screw_zs):
        for sx_i, sx in enumerate((-half_w + t * 0.5, 0.0, half_w - t * 0.5)):
            add_cylinder(
                f"Back_Screw_{sz_i}_{sx_i}",
                (sx, y_back_body + 0.001, sz),
                radius=0.004,
                depth=0.003,
                col=col,
                mat=mat_steel,
                rotation=(math.radians(90), 0.0, 0.0),
                vertices=12,
            )

    # ------------------------------------------------------------------
    # 4. Frente (0° em -Y): 3 portas + 2 gavetas inferiores externas
    # ------------------------------------------------------------------
    door_t = 0.020
    gap = 0.004
    y_door_front = y_front_body - door_t  # face externa das portas/gavetas

    # Limites horizontais das 3 colunas de portas (cobrindo parcialmente as laterais)
    x_left_edge = -half_w + 0.004
    x_right_edge = half_w - 0.004
    col_w = (x_right_edge - x_left_edge - 2.0 * gap) / 3.0

    x0_min = x_left_edge
    x0_max = x0_min + col_w
    x1_min = x0_max + gap
    x1_max = x1_min + col_w
    x2_min = x1_max + gap
    x2_max = x_right_edge

    # Altura total da área frontal (acima da base até abaixo do tampo)
    z_bot_front = base_z + 0.004
    z_top_front = H - top_t - 0.004

    # 2 gavetas inferiores na seção esquerda (colunas 0 + 1)
    drawer_h = 0.215
    z_d1_min = z_bot_front
    z_d1_max = z_d1_min + drawer_h
    z_d2_min = z_d1_max + gap
    z_d2_max = z_d2_min + drawer_h

    # Portas 1 e 2 (acima das gavetas)
    z_doors_left_min = z_d2_max + gap

    # Porta 1 (esquerda) e Porta 2 (centro) estilo shaker em madeira freijó
    add_shaker_door(
        "Door_Left",
        x0_min, x0_max, z_doors_left_min, z_top_front,
        y_door_front, door_t, col, mat_wood,
    )
    add_shaker_door(
        "Door_Center",
        x1_min, x1_max, z_doors_left_min, z_top_front,
        y_door_front, door_t, col, mat_wood,
    )

    # Porta 3 (direita — altura total, moldura em madeira + espelho embutido!)
    add_shaker_door(
        "Door_Right",
        x2_min, x2_max, z_bot_front, z_top_front,
        y_door_front, door_t, col, mat_wood,
        frame_w=0.044,
        recess=0.007,
    )
    # Espelho embutido na porta direita
    mirror_margin = 0.046
    mirror_w = (x2_max - x2_min) - 2.0 * mirror_margin
    mirror_h = (z_top_front - z_bot_front) - 2.0 * mirror_margin
    add_box(
        "Door_Right_Mirror",
        ((x2_min + x2_max) * 0.5, y_door_front + 0.0045, (z_bot_front + z_top_front) * 0.5),
        (mirror_w, 0.004, mirror_h),
        col,
        mat_mirror,
        bevel_width=0.0008,
    )

    # 2 Gavetas inferiores externas (largura das 2 portas da esquerda)
    drawer_w = x1_max - x0_min
    drawer_cx = (x0_min + x1_max) * 0.5
    for d_idx, (zd_min, zd_max) in enumerate(((z_d1_min, z_d1_max), (z_d2_min, z_d2_max))):
        add_box(
            f"Drawer_Front_{d_idx}",
            (drawer_cx, y_door_front + door_t * 0.5, (zd_min + zd_max) * 0.5),
            (drawer_w, door_t, zd_max - zd_min),
            col,
            mat_wood,
            bevel_width=0.0025,
        )
        # Puxador horizontal centralizado em cada gaveta
        add_bar_handle(
            f"Drawer_Handle_{d_idx}",
            (drawer_cx, y_door_front, (zd_min + zd_max) * 0.5),
            length=0.22,
            orientation="H",
            col=col,
            mat=mat_metal_black,
        )

    # Puxadores verticais longos nas 3 portas
    handle_z = 1.12
    # Porta esquerda: puxador perto da borda direita
    add_bar_handle(
        "Door_Handle_L",
        (x0_max - 0.026, y_door_front, handle_z),
        length=0.28,
        orientation="V",
        col=col,
        mat=mat_metal_black,
    )
    # Porta central: puxador perto da borda esquerda (par simétrico com a esquerda)
    add_bar_handle(
        "Door_Handle_C",
        (x1_min + 0.026, y_door_front, handle_z),
        length=0.28,
        orientation="V",
        col=col,
        mat=mat_metal_black,
    )
    # Porta direita (espelho): puxador perto da borda esquerda da porta
    add_bar_handle(
        "Door_Handle_R",
        (x2_min + 0.024, y_door_front, handle_z),
        length=0.28,
        orientation="V",
        col=col,
        mat=mat_metal_black,
    )

    # Fechadura cilíndrica discreta na porta central (abaixo do puxador)
    add_cylinder(
        "Door_Lock_Rim",
        (x1_min + 0.026, y_door_front - 0.0015, handle_z - 0.21),
        radius=0.011,
        depth=0.004,
        col=col,
        mat=mat_steel,
        rotation=(math.radians(90), 0.0, 0.0),
    )
    add_box(
        "Door_Lock_Slot",
        (x1_min + 0.026, y_door_front - 0.0038, handle_z - 0.21),
        (0.0025, 0.0015, 0.009),
        col,
        mat_metal_black,
        bevel_width=0.0,
    )

    # ------------------------------------------------------------------
    # 5. Detalhes laterais (90° em +X e 270° em -X): cabideiro lateral + tapa-furos
    # ------------------------------------------------------------------
    # Cabideiro lateral metálico com 2 pinos na lateral direita (+X)
    hook_z = 1.48
    add_box(
        "Side_Hook_Plate",
        (half_w + 0.004, 0.0, hook_z),
        (0.008, 0.16, 0.036),
        col,
        mat_metal_black,
        bevel_width=0.0018,
    )
    for p_idx, py in enumerate((-0.048, 0.048)):
        add_cylinder(
            f"Side_Hook_Peg_{p_idx}",
            (half_w + 0.026, py, hook_z),
            radius=0.006,
            depth=0.040,
            col=col,
            mat=mat_metal_black,
            rotation=(0.0, math.radians(90), 0.0),
            bevel_width=0.0015,
        )
        add_cylinder(
            f"Side_Hook_Cap_{p_idx}",
            (half_w + 0.046, py, hook_z),
            radius=0.010,
            depth=0.006,
            col=col,
            mat=mat_steel,
            rotation=(0.0, math.radians(90), 0.0),
            bevel_width=0.001,
        )

    # Tapa-furos circulares discretos nas duas laterais (fixação das prateleiras/base)
    cap_zs = (base_z + t * 0.5, 0.54, 1.05, 1.56, H - top_t - 0.02)
    cap_ys = (-half_d + 0.08, half_d - 0.08)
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
    col = sr.create_collection("Guarda_Roupa_Solteiro")
    build_wardrobe(col)
    sr.finalize_and_render(
        collection=col,
        output_dir=out_dir,
        asset_name="guarda_roupa_solteiro",
        resolution=(1200, 1200),
        engine="CYCLES",
        samples=48,
        elevation_deg=14.0,
        angles=(0, 90, 180, 270),
        margin_factor=0.98,
    )


if __name__ == "__main__":
    main()
