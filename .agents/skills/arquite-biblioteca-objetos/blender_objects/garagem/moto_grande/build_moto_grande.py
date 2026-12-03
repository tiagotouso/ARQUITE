"""
07 — Moto Grande Esportiva / Naked 1000cc (0.82m x 2.12m x 1.12m)
Pneus esportivos largos com discos duplos de freio, garfo invertido dourado,
tanque esculpido vermelho metálico, bloco de motor aparente, escapamento lateral
cromado, guidão com retrovisores, farol LED frontal, banco bipartido e rabeta
esportiva com lanterna vermelha. Frente aponta para -Y.
"""

from __future__ import annotations

import math
import os
import sys

from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GARAGEM_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if GARAGEM_DIR not in sys.path:
    sys.path.insert(0, GARAGEM_DIR)

import garagem_common as gc  # noqa: E402
from garagem_common import sr  # noqa: E402


def add_tube(name: str, p1: Vector, p2: Vector, radius: float, col, mat) -> None:
    vec = p2 - p1
    mid = (p1 + p2) * 0.5
    rot = vec.to_track_quat("Z", "Y").to_euler()
    gc.add_cylinder(name, (mid.x, mid.y, mid.z), radius, vec.length, col, mat, rotation=(rot.x, rot.y, rot.z), vertices=24)


def add_moto_wheel(name: str, cy: float, radius: float, width: float, col, pal) -> None:
    rot = (0.0, math.radians(90), 0.0)
    gc.add_cylinder(f"{name}_Tire", (0.0, cy, radius), radius, width, col, pal["tire"], rotation=rot, vertices=44, bevel_width=width * 0.28)
    rim_r = radius * 0.66
    gc.add_cylinder(f"{name}_Rim", (0.0, cy, radius), rim_r, width * 1.02, col, pal["alloy"], rotation=rot, vertices=36, bevel_width=0.006)
    gc.add_cylinder(f"{name}_Inner", (0.0, cy, radius), rim_r * 0.84, width * 1.04, col, pal["black_metal"], rotation=rot, vertices=32)
    gc.add_cylinder(f"{name}_Hub", (0.0, cy, radius), rim_r * 0.26, width * 1.08, col, pal["alloy"], rotation=rot, vertices=24)
    for s_idx in range(5):
        ang = math.radians(s_idx * 72)
        gc.add_box(
            f"{name}_Spoke_{s_idx}",
            (0.0, cy + math.cos(ang) * rim_r * 0.42, radius + math.sin(ang) * rim_r * 0.42),
            (width * 1.05, rim_r * 0.82, 0.022),
            col,
            pal["alloy"],
            bevel_width=0.003,
            rotation=(ang, 0.0, 0.0),
        )
    for side in (-1.0, 1.0):
        gc.add_cylinder(f"{name}_Disc_{side}", (side * (width * 0.54), cy, radius), rim_r * 0.72, 0.008, col, pal["brake_disc"], rotation=rot, vertices=32)


def build(col, pal) -> None:
    R_f, R_r = 0.31, 0.32
    y_front, y_rear = -0.72, 0.72
    paint = pal["paint_moto_red"]
    mat_gold = sr.make_metal("Moto_Fork_Gold", color=(0.82, 0.62, 0.16, 1.0), roughness=0.22, brushed=False)

    # 1. Rodas esportivas largas (traseira bem larga 0.19m, dianteira 0.13m)
    add_moto_wheel("Front_Wheel", y_front, R_f, 0.13, col, pal)
    add_moto_wheel("Rear_Wheel", y_rear, R_r, 0.19, col, pal)

    # 2. Garfo dianteiro invertido dourado + para-lama dianteiro
    for side in (-1.0, 1.0):
        add_tube(f"Fork_{side}", Vector((side * 0.095, y_front, R_f)), Vector((side * 0.095, -0.42, 0.92)), 0.024, col, mat_gold)
    gc.add_box("Front_Fender", (0.0, y_front + 0.02, R_f * 2.0 + 0.02), (0.15, 0.34, 0.035), col, paint, bevel_width=0.012, rotation=(math.radians(-18), 0.0, 0.0))

    # 3. Bloco de motor esportivo + radiador + balança traseira
    gc.add_box("Engine_Block", (0.0, -0.06, 0.42), (0.34, 0.46, 0.38), col, pal["cast_iron"], bevel_width=0.024)
    gc.add_cylinder("Clutch_Cover", (0.175, -0.02, 0.38), 0.10, 0.04, col, pal["dark_alloy"], rotation=(0.0, math.radians(90), 0.0), bevel_width=0.008)
    gc.add_box("Radiator", (0.0, -0.36, 0.52), (0.32, 0.05, 0.24), col, pal["black_metal"], bevel_width=0.006, rotation=(math.radians(-18), 0.0, 0.0))
    # Balança traseira
    for side in (-1.0, 1.0):
        add_tube(f"Swingarm_{side}", Vector((side * 0.12, 0.18, 0.36)), Vector((side * 0.12, y_rear, R_r)), 0.024, col, pal["dark_alloy"])

    # 4. Tanque esculpido vermelho metálico + carenagens laterais + banco bipartido + rabeta
    gc.add_box("Fuel_Tank", (0.0, -0.14, 0.80), (0.38, 0.56, 0.28), col, paint, bevel_width=0.085, bevel_segments=5, rotation=(math.radians(8), 0.0, 0.0))
    gc.add_cylinder("Tank_Cap", (0.0, -0.18, 0.94), 0.042, 0.012, col, pal["chrome"])
    # Banco piloto + subquadro + rabeta esportiva ascendente + banco garupa
    gc.add_box("Rider_Seat", (0.0, 0.26, 0.74), (0.28, 0.36, 0.085), col, pal["rubber"], bevel_width=0.028, bevel_segments=4, rotation=(math.radians(4), 0.0, 0.0))
    # Subquadro metálico ligando motor/banco à rabeta
    for side in (-1.0, 1.0):
        add_tube(f"Subframe_Top_{side}", Vector((side * 0.11, 0.05, 0.66)), Vector((side * 0.09, 0.76, 0.86)), 0.016, col, pal["black_metal"])
        add_tube(f"Subframe_Low_{side}", Vector((side * 0.11, 0.14, 0.48)), Vector((side * 0.09, 0.68, 0.82)), 0.014, col, pal["black_metal"])
    gc.add_box("Tail_Fairing", (0.0, 0.64, 0.84), (0.24, 0.52, 0.15), col, paint, bevel_width=0.042, bevel_segments=4, rotation=(math.radians(16), 0.0, 0.0))
    gc.add_box("Passenger_Seat", (0.0, 0.60, 0.91), (0.19, 0.28, 0.055), col, pal["rubber"], bevel_width=0.020, rotation=(math.radians(16), 0.0, 0.0))
    # Lanterna traseira LED vermelha + suporte de placa
    gc.add_box("Taillight", (0.0, 0.90, 0.92), (0.14, 0.03, 0.055), col, pal["taillight"], bevel_width=0.008)
    gc.add_box("Plate_Holder", (0.0, 0.88, 0.72), (0.16, 0.02, 0.14), col, pal["plate_white"], bevel_width=0.002, rotation=(math.radians(22), 0.0, 0.0))

    # 5. Escapamento esportivo lateral cromado (lado direito +X)
    add_tube("Exhaust_Header", Vector((0.15, -0.18, 0.26)), Vector((0.20, 0.26, 0.28)), 0.024, col, pal["chrome"])
    add_tube("Exhaust_Muffler", Vector((0.21, 0.26, 0.28)), Vector((0.22, 0.70, 0.44)), 0.048, col, pal["inox"])

    # 6. Frente (-Y): farol LED agressivo + bolha/carenagem frontal + guidão + retrovisores
    gc.add_box("Headlight_Cowl", (0.0, -0.54, 0.84), (0.24, 0.20, 0.22), col, paint, bevel_width=0.042, rotation=(math.radians(-18), 0.0, 0.0))
    gc.add_box("Headlight_LED", (0.0, -0.64, 0.83), (0.18, 0.03, 0.10), col, pal["headlight"], bevel_width=0.012, rotation=(math.radians(-18), 0.0, 0.0))
    gc.add_box("Windscreen", (0.0, -0.48, 1.01), (0.22, 0.016, 0.18), col, pal["car_glass"], bevel_width=0.006, rotation=(math.radians(-38), 0.0, 0.0))

    # Guidão + manoplas + retrovisores
    gc.add_cylinder("Handlebar", (0.0, -0.40, 0.95), 0.014, 0.74, col, pal["black_metal"], rotation=(0.0, math.radians(90), 0.0))
    for side in (-1.0, 1.0):
        gc.add_cylinder(f"Grip_{side}", (side * 0.30, -0.40, 0.95), 0.020, 0.14, col, pal["rubber"], rotation=(0.0, math.radians(90), 0.0), bevel_width=0.004)
        add_tube(f"Mirror_Stem_{side}", Vector((side * 0.24, -0.40, 0.95)), Vector((side * 0.34, -0.42, 1.07)), 0.006, col, pal["black_metal"])
        gc.add_box(f"Mirror_{side}", (side * 0.37, -0.42, 1.08), (0.11, 0.032, 0.068), col, pal["black_plastic"], bevel_width=0.010)
    # Pezinho lateral esquerdo
    add_tube("Kickstand", Vector((-0.14, 0.06, 0.26)), Vector((-0.26, 0.14, 0.01)), 0.010, col, pal["black_metal"])


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Moto_Grande")
    pal = gc.build_garagem_palette()
    build(col, pal)
    gc.render_garagem_asset(col, SCRIPT_DIR, "moto_grande", elevation_deg=15.0)


if __name__ == "__main__":
    main()
