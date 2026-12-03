#!/usr/bin/env python3
"""
update_inventory.py — Mantém atualizado o documento INVENTARIO_OBJETOS.md
da skill arquite-biblioteca-objetos e permite verificar se um objeto já existe
em QUALQUER ambiente antes de criar um novo.

Uso:
  python update_inventory.py                  # Atualiza INVENTARIO_OBJETOS.md
  python update_inventory.py --check "mesa"   # Busca objetos existentes em todos os ambientes
"""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import defaultdict
from datetime import datetime
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
OBJECTS_DIR = SKILL_DIR / "blender_objects"
INVENTORY_MD = SKILL_DIR / "INVENTARIO_OBJETOS.md"

ENV_LABELS = {
    "area_externa": "Área Externa",
    "area_gourmet": "Área Gourmet",
    "banheiro": "Banheiro",
    "cozinha": "Cozinha",
    "escritorio": "Escritório",
    "garagem": "Garagem",
    "lavanderia": "Lavanderia",
    "plantas_jardim": "Plantas e Jardim",
    "quarto_casal": "Quarto Casal",
    "quarto_solteiro": "Quarto Solteiro",
    "sala": "Sala",
}


def normalize(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    clean = "".join(c for c in nfkd if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", clean.lower()).strip()


def format_name(slug: str) -> str:
    return slug.replace("_", " ").strip().title()


def scan_inventory() -> list[dict]:
    items: list[dict] = []
    if not OBJECTS_DIR.exists():
        return items

    folders: set[Path] = set()
    for pattern in ("*.blend", "*.png"):
        for f in OBJECTS_DIR.rglob(pattern):
            if "__pycache__" in f.parts:
                continue
            folders.add(f.parent)

    for folder in sorted(folders, key=lambda p: p.relative_to(OBJECTS_DIR).as_posix().lower()):
        rel = folder.relative_to(OBJECTS_DIR)
        parts = rel.parts
        if len(parts) < 2:
            env = "geral"
            slug = parts[0]
        else:
            env = parts[0]
            slug = parts[-1]

        blends = sorted(folder.glob("*.blend"))
        scripts = sorted(folder.glob("*.py"))
        pngs = sorted(folder.glob("*.png"))

        items.append(
            {
                "id": rel.as_posix(),
                "env": env,
                "env_label": ENV_LABELS.get(env, format_name(env)),
                "slug": slug,
                "name": format_name(slug),
                "rel_folder": f"blender_objects/{rel.as_posix()}",
                "blend": f"blender_objects/{blends[0].relative_to(OBJECTS_DIR).as_posix()}" if blends else "-",
                "script": f"blender_objects/{scripts[0].relative_to(OBJECTS_DIR).as_posix()}" if scripts else "-",
                "png_count": len(pngs),
            }
        )

    return items


def write_inventory_markdown(items: list[dict]) -> None:
    by_env: dict[str, list[dict]] = defaultdict(list)
    for it in items:
        by_env[it["env"]].append(it)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# Inventário Oficial de Objetos 3D (Blender)",
        "",
        f"> **Atualizado em:** {now}  ",
        f"> **Diretório da biblioteca:** `blender_objects/` (dentro da skill `arquite-biblioteca-objetos`)  ",
        f"> **Total de objetos:** **{len(items)}**",
        "",
        "## Regra Anti-Duplicidade (Obrigatória)",
        "",
        "Antes de criar qualquer objeto novo, **sempre verifique este inventário em TODOS os ambientes** "
        "(ou rode `python scripts/update_inventory.py --check \"<termo>\"`).",
        "- Se o objeto (ou equivalente direto) **já existir em qualquer ambiente**, **NÃO crie outro** — reutilize o `.blend` existente.",
        "- Cuidado especial com objetos compartilháveis entre ambientes (ex.: `banqueta_alta`, `geladeira_duplex`, "
        "`mesa_jantar`, `churrasqueira_alvenaria`, `cadeira_escritorio`, `vaso_planta_chao`, `armario_aereo`, etc.).",
        "- Após criar, mover ou remover qualquer objeto, execute `python scripts/update_inventory.py`.",
        "",
        "## Resumo por Ambiente",
        "",
        "| Ambiente | Pasta | Quantidade |",
        "|---|---|---:|",
    ]

    for env in sorted(by_env.keys()):
        label = ENV_LABELS.get(env, format_name(env))
        lines.append(f"| {label} | `blender_objects/{env}/` | {len(by_env[env])} |")

    lines.extend(["", "## Catálogo Completo por Ambiente", ""])

    for env in sorted(by_env.keys()):
        label = ENV_LABELS.get(env, format_name(env))
        env_items = sorted(by_env[env], key=lambda x: x["slug"])
        lines.extend(
            [
                f"### {label} (`{env}`) — {len(env_items)} itens",
                "",
                "| Objeto | Slug | Arquivo `.blend` | Script `.py` | Vistas |",
                "|---|---|---|---|---:|",
            ]
        )
        for it in env_items:
            lines.append(
                f"| {it['name']} | `{it['slug']}` | `{it['blend']}` | `{it['script']}` | {it['png_count']} |"
            )
        lines.append("")

    INVENTORY_MD.write_text("\n".join(lines), encoding="utf-8")


def check_term(items: list[dict], term: str) -> int:
    tokens = [t for t in normalize(term).split() if len(t) >= 2]
    if not tokens:
        print("Informe um termo válido para busca.")
        return 1

    matches = []
    for it in items:
        hay = normalize(f"{it['slug']} {it['name']} {it['env']} {it['env_label']}")
        score = sum(1 for tok in tokens if tok in hay)
        if score > 0:
            matches.append((score, it))

    matches.sort(key=lambda x: (-x[0], x[1]["id"]))
    if not matches:
        print(f"Nenhum objeto encontrado para '{term}'. Pode criar novo em blender_objects/<ambiente>/<slug>/.")
        return 0

    print(f"Encontrados {len(matches)} objeto(s) relacionados a '{term}' (verifique antes de criar!):")
    for score, it in matches[:20]:
        print(f"  - [{it['env_label']}] {it['name']} (`{it['id']}`) -> {it['blend']}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Atualiza e consulta o inventário oficial de objetos Blender.")
    parser.add_argument("--check", type=str, help="Verifica se já existe objeto similar em qualquer ambiente.")
    parser.add_argument("--list", action="store_true", help="Lista o inventário resumido por ambiente no terminal.")
    parser.add_argument("--json", action="store_true", help="Imprime o inventário completo em JSON para consumo por agentes/scripts.")
    args = parser.parse_args()

    items = scan_inventory()
    if args.check:
        raise SystemExit(check_term(items, args.check))
    if args.json:
        print(json.dumps({"total": len(items), "items": items}, ensure_ascii=False, indent=2))
        return
    if args.list:
        by_env: dict[str, list[dict]] = defaultdict(list)
        for it in items:
            by_env[it["env"]].append(it)
        print(f"Inventário oficial arquite-biblioteca-objetos — {len(items)} objetos:")
        for env in sorted(by_env.keys()):
            slugs = ", ".join(it["slug"] for it in sorted(by_env[env], key=lambda x: x["slug"]))
            print(f"  [{ENV_LABELS.get(env, format_name(env))}] ({len(by_env[env])}): {slugs}")
        return

    write_inventory_markdown(items)
    print(f"[inventory] Atualizado {INVENTORY_MD} com {len(items)} objetos.")


if __name__ == "__main__":
    main()
