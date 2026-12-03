"""
Quadro Decorativo 02 — Paisagem Montanhas ao Entardecer (1.10m x 0.04m x 0.65m)
Formato horizontal panorâmico com moldura fina em alumínio preto fosco, fundo em tom
creme suave, sol dourado em relevo e 3 camadas de montanhas estilizadas em degradê
(azul-acinzentado, verde-petróleo e grafite), com fundo MDF e 2 ganchos traseiros.
"""

from __future__ import annotations

import math
import os
import sys

import bmesh
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SALA_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if SALA_DIR not in sys.path:
    sys.path.insert(0, SALA_DIR)

import sala_common as sc  # noqa: E402
from sala_common import sr  # noqa: E402


def add_mountain_layer(name: str, pts_xz: list[tuple[float, float]], y_front: float, depth: float, col, mat) -> None:
    bm = bmesh.new()
    front = [bm.verts.new((x, y_front, z)) for x, z in pts_xz]
    back = [bm.verts.new((x, y_front + depth, z)) for x, z in pts_xz]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    n = len(pts_xz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((back[i], back[j], front[j], front[i]))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    sr.link_to_collection(obj, col)
    sr.smooth_object(obj)
    sr.assign_material(obj, mat)


def build(col, pal) -> None:
    W, H, D = 1.10, 0.65, 0.036
    fw = 0.024
    iw, ih = W - 2 * fw, H - 2 * fw

    mat_sky = sr.make_ceramic("Art_Sky_Warm", color=(0.94, 0.88, 0.80, 1.0), roughness=0.72, coat_weight=0.0)
    mat_sun = sr.make_metal("Art_Sun_Gold", color=(0.92, 0.72, 0.24, 1.0), roughness=0.28, brushed=True)
    mat_m1 = sr.make_ceramic("Art_Mtn_Far", color=(0.48, 0.58, 0.64, 1.0), roughness=0.68, coat_weight=0.0)
    mat_m2 = sr.make_ceramic("Art_Mtn_Mid", color=(0.24, 0.38, 0.44, 1.0), roughness=0.66, coat_weight=0.0)
    mat_m3 = sr.make_ceramic("Art_Mtn_Near", color=(0.12, 0.18, 0.22, 1.0), roughness=0.65, coat_weight=0.0)

    # 1. Moldura fina preta em alumínio
    sc.add_box("Frame_Top", (0.0, 0.0, H - fw * 0.5), (W, D, fw), col, pal["black_metal"], bevel_width=0.002)
    sc.add_box("Frame_Bot", (0.0, 0.0, fw * 0.5), (W, D, fw), col, pal["black_metal"], bevel_width=0.002)
    sc.add_box("Frame_L", (-W * 0.5 + fw * 0.5, 0.0, H * 0.5), (fw, D, ih + 0.002), col, pal["black_metal"], bevel_width=0.002)
    sc.add_box("Frame_R", (W * 0.5 - fw * 0.5, 0.0, H * 0.5), (fw, D, ih + 0.002), col, pal["black_metal"], bevel_width=0.002)

    # 2. Fundo MDF + 2 ganchos traseiros (180°)
    sc.add_box("Back_MDF", (0.0, D * 0.5 - 0.005, H * 0.5), (iw + 0.01, 0.008, ih + 0.01), col, pal["back_mdf"], bevel_width=0.001)
    for sx in (-0.34, 0.34):
        sc.add_box(f"Back_Hanger_{sx:+.2f}", (sx, D * 0.5 + 0.002, H - 0.08), (0.06, 0.006, 0.018), col, pal["chrome"], bevel_width=0.001)

    # 3. Fundo céu + sol dourado + 3 camadas de montanhas em relevo (-Y)
    sc.add_box("Canvas_Sky", (0.0, -0.002, H * 0.5), (iw, 0.006, ih), col, mat_sky, bevel_width=0.001)
    sc.add_cylinder("Art_Sun", (0.20, -0.006, H * 0.67), 0.095, 0.004, col, mat_sun, rotation=(math.radians(90), 0.0, 0.0), vertices=48)

    hx = iw * 0.5 - 0.002
    z0 = fw + 0.002
    # Montanha distante
    add_mountain_layer("Mtn_Far", [(-hx, z0), (hx, z0), (hx, 0.34), (0.34, 0.44), (0.08, 0.36), (-0.18, 0.49), (-hx, 0.36)], -0.007, 0.004, col, mat_m1)
    # Montanha intermediária
    add_mountain_layer("Mtn_Mid", [(-hx, z0), (hx, z0), (hx, 0.27), (0.24, 0.35), (-0.02, 0.25), (-0.30, 0.38), (-hx, 0.26)], -0.010, 0.004, col, mat_m2)
    # Montanha próxima
    add_mountain_layer("Mtn_Near", [(-hx, z0), (hx, z0), (hx, 0.16), (0.14, 0.25), (-0.12, 0.17), (-0.38, 0.24), (-hx, 0.15)], -0.013, 0.004, col, mat_m3)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Quadro_Paisagem_Montanhas")
    pal = sc.build_sala_palette()
    build(col, pal)
    sc.render_sala_asset(col, SCRIPT_DIR, "quadro_paisagem_montanhas", elevation_deg=10.0)


if __name__ == "__main__":
    main()
