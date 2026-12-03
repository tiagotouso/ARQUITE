"""
Primavera-trepadeira (primavera_trepadeira) — Gerado via botanical_lib.py
"""
from __future__ import annotations
import os, sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PLANTS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
OBJS_DIR = os.path.abspath(os.path.join(PLANTS_DIR, ".."))
for p in (PLANTS_DIR, OBJS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import botanical_lib as bl
import house_common as hc
from house_common import sr
from plant_catalog import PLANTS

SPEC = next(p for p in PLANTS if p["slug"] == "primavera_trepadeira")

def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("PrimaveraTrepadeira")
    pal = hc.build_house_palette()
    bl.build_plant_from_spec(col, pal, SPEC)
    sr.finalize_and_render(
        collection=col,
        output_dir=SCRIPT_DIR,
        asset_name="primavera_trepadeira",
        resolution=(800, 800),
        engine="CYCLES",
        samples=24,
        elevation_deg=20.0,
        angles=(0, 90, 180, 270),
        margin_factor=0.95,
    )

if __name__ == "__main__":
    main()
