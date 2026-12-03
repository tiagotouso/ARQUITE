"""
generate_all_plants.py — Gera os scripts individuais build_<slug>.py e renderiza
em lote todas as plantas de plant_catalog.py dentro de uma única sessão do Blender
(suporta --start e --end para paralelizar em lotes).
"""

from __future__ import annotations

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OBJS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
for p in (SCRIPT_DIR, OBJS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import botanical_lib as bl  # noqa: E402
import house_common as hc  # noqa: E402
from house_common import sr  # noqa: E402
from plant_catalog import PLANTS  # noqa: E402


WRAPPER_TEMPLATE = '''"""
{name} ({slug}) — Gerado via botanical_lib.py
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

SPEC = next(p for p in PLANTS if p["slug"] == "{slug}")

def main() -> None:
    sr.reset_scene()
    col = sr.create_collection("{col_name}")
    pal = hc.build_house_palette()
    bl.build_plant_from_spec(col, pal, SPEC)
    sr.finalize_and_render(
        collection=col,
        output_dir=SCRIPT_DIR,
        asset_name="{slug}",
        resolution=(800, 800),
        engine="CYCLES",
        samples=24,
        elevation_deg=20.0,
        angles=(0, 90, 180, 270),
        margin_factor=0.95,
    )

if __name__ == "__main__":
    main()
'''


def parse_args() -> tuple[int, int]:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    start = 0
    end = len(PLANTS)
    if "--start" in argv:
        start = int(argv[argv.index("--start") + 1])
    if "--end" in argv:
        end = int(argv[argv.index("--end") + 1])
    return max(0, start), min(len(PLANTS), end)


def main() -> None:
    start, end = parse_args()
    subset = PLANTS[start:end]
    print(f"[plants_batch] Processando {len(subset)} plantas (índices {start}..{end - 1})...")

    for idx, spec in enumerate(subset, start=start):
        slug = spec["slug"]
        out_dir = os.path.join(SCRIPT_DIR, slug)
        os.makedirs(out_dir, exist_ok=True)

        # Cria script individual build_<slug>.py para rastreabilidade no revisor
        script_path = os.path.join(out_dir, f"build_{slug}.py")
        col_name = "".join(w.capitalize() for w in slug.split("_"))
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(WRAPPER_TEMPLATE.format(name=spec["name"], slug=slug, col_name=col_name))

        # Pula se já estiver renderizado com as 4 fotos
        if all(os.path.exists(os.path.join(out_dir, f"{a:03d}.png")) for a in (0, 90, 180, 270)):
            print(f"[plants_batch] ({idx + 1}/{len(PLANTS)}) {slug} já existe, pulando.")
            continue

        sr.reset_scene()
        col = sr.create_collection(col_name)
        pal = hc.build_house_palette()
        bl.build_plant_from_spec(col, pal, spec)

        elev = 24.0 if spec["kind"] in ("grass", "succulent", "flower") else 18.0
        sr.finalize_and_render(
            collection=col,
            output_dir=out_dir,
            asset_name=slug,
            resolution=(800, 800),
            engine="CYCLES",
            samples=24,
            elevation_deg=elev,
            angles=(0, 90, 180, 270),
            margin_factor=0.95,
        )
        print(f"[plants_batch] ({idx + 1}/{len(PLANTS)}) Concluído: {slug}")


if __name__ == "__main__":
    main()
