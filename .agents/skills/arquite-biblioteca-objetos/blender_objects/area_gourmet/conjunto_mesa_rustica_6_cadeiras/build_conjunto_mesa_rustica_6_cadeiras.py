"""
Área Gourmet 10 — Conjunto Mesa Grande de Madeira Rústica com 6 Cadeiras Rústicas
Mesa maciça de 2.40m x 1.04m acompanhada de 6 cadeiras rústicas com encosto em X
(2 em cada lateral longa + 1 em cada cabeceira).
"""

from __future__ import annotations

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GOURMET_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
OBJS_DIR = os.path.abspath(os.path.join(GOURMET_DIR, ".."))
for p in (
    OBJS_DIR,
    os.path.join(GOURMET_DIR, "mesa_madeira_rustica_grande"),
    os.path.join(GOURMET_DIR, "cadeira_madeira_rustica"),
):
    if p not in sys.path:
        sys.path.insert(0, p)

import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402
from build_mesa_madeira_rustica_grande import build_rustic_table  # noqa: E402
from build_cadeira_madeira_rustica import build_rustic_chair  # noqa: E402


def build(col, pal) -> None:
    # 1. Mesa grande rústica no centro
    build_rustic_table(col, pal, prefix="Table_")

    # 2. 6 Cadeiras rústicas: 2 na frente (-Y olhando +Y), 2 atrás (+Y olhando -Y), 2 cabeceiras (±X)
    chairs = [
        ("C1_", (-0.48, -0.74, 0.0), 180.0),
        ("C2_", (0.48, -0.74, 0.0), 180.0),
        ("C3_", (-0.48, 0.74, 0.0), 0.0),
        ("C4_", (0.48, 0.74, 0.0), 0.0),
        ("C5_", (-1.42, 0.0, 0.0), 90.0),
        ("C6_", (1.42, 0.0, 0.0), -90.0),
    ]
    for pref, pos, yaw in chairs:
        build_rustic_chair(col, pal, prefix=pref, offset=pos, yaw_deg=yaw)


def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("Conjunto_Mesa_Rustica_6_Cadeiras")
    pal = hc.build_house_palette()
    build(col, pal)
    hc.render_asset(col, SCRIPT_DIR, "conjunto_mesa_rustica_6_cadeiras", elevation_deg=22.0)


if __name__ == "__main__":
    main()
