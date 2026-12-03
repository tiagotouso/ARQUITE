#!/usr/bin/env python3
"""
asset_library.py — Ponte oficial entre a biblioteca `arquite-biblioteca-objetos` e os
demais agentes/scripts do Agente Arquiteto.

Funcionalidades:
1. Consulta de inventário em todos os ambientes (sem duplicar objetos).
2. Resolução automática de `asset_id` / `library_slug` ou `type` do `project_spec.json`.
3. Importação limpa de objetos `.blend` da biblioteca (filtrando coleção `Studio`,
   câmeras e luzes) com posicionamento exato no piso (`z_floor`), rotação (`facing`)
   e ajuste anti-colisão dentro do retângulo `(x1, y1, x2, y2)`.
4. Recolorização PBR inteligente (`color` e `color_overrides`) com isolamento de
   materiais por instância, preservando texturas procedurais (veios de madeira,
   tramas de tecido, bump, metais, vidros e telas).
"""

from __future__ import annotations

import math
import re
import unicodedata
from pathlib import Path
from typing import Any

SKILL_DIR = Path(__file__).resolve().parent.parent
OBJECTS_DIR = SKILL_DIR / "blender_objects"

# Mapeamento padrão de tipos genéricos do project_spec.json para slugs da biblioteca
DEFAULT_TYPE_TO_SLUG: dict[str, str] = {
    # Sala
    "sofa": "sofa_3_lugares",
    "sofa_3": "sofa_3_lugares",
    "sofa_2": "sofa_2_lugares",
    "armchair": "poltrona_decorativa",
    "poltrona": "poltrona_decorativa",
    "puff": "puff_redondo",
    "coffee_table": "mesa_centro",
    "side_table": "mesa_lateral",
    "tv_stand": "rack_tv",
    "tv_rack": "rack_tv",
    "tv_panel": "painel_ripado_tv",
    "bookshelf": "estante_livreiro",
    "sideboard": "aparador_buffet",
    "buffet": "aparador_buffet",
    "floor_lamp": "luminaria_piso",
    "table_lamp": "abajur_mesa",
    "plant_pot": "vaso_planta_chao",
    "wall_art": "quadro_decorativo",
    # Cozinha e Jantar
    "dining_table": "mesa_jantar",
    "dining_table_round": "mesa_jantar_redonda",
    "dining_chair": "cadeira_jantar",
    "bar_stool": "banqueta_alta",
    "fridge": "geladeira_duplex",
    "refrigerator": "geladeira_duplex",
    "freezer": "freezer_vertical",
    "stove": "fogao_4_bocas",
    "stove_5": "fogao_5_bocas",
    "microwave": "microondas",
    "range_hood": "coifa_parede",
    "dishwasher": "lava_loucas",
    "upper_cabinet": "armario_aereo",
    "pantry_tower": "paneleiro_torre_quente",
    # Quartos
    "double_bed": "cama_casal_queen",
    "bed_double": "cama_casal_queen",
    "queen_bed": "cama_casal_queen",
    "single_bed": "cama_solteiro",
    "bed_single": "cama_solteiro",
    "nightstand": "mesa_cabeceira_casal",
    "dresser": "comoda_4_gavetas",
    "vanity_table": "penteadeira_espelho",
    "bench_bed": "recamier_bau",
    "full_mirror": "espelho_corpo_inteiro",
    # Escritório
    "desk": "escrivaninha_estudos",
    "desk_l": "mesa_escritorio_l",
    "office_chair": "cadeira_executiva_ergonomica",
    "file_cabinet": "gaveteiro_volante",
    # Banheiro e Lavanderia
    "toilet": "vaso_sanitario",
    "bathtub": "banheira_imersao",
    "washer": "maquina_lavar",
    "washing_machine": "maquina_lavar",
    "laundry_hamper": "cesto_roupa_suja",
    "drying_rack": "varal_chao",
    "ironing_board": "tabua_passar",
    # Área Externa / Gourmet / Garagem
    "lounger": "espreguicadeira_piscina",
    "sun_lounger": "espreguicadeira_piscina",
    "umbrella": "guarda_sol_ombrelone",
    "bbq": "churrasqueira_alvenaria",
    "churrasqueira": "churrasqueira_alvenaria",
    "pizza_oven": "forno_pizza_lenha",
    "wine_cooler": "adega_climatizada",
    "beer_fridge": "cervejeira_vidro",
    "outdoor_bench": "banco_jardim",
    "outdoor_chair": "cadeira_varanda_bistro",
    "outdoor_table": "mesa_jardim_externa",
    "car": "suv",
    "suv": "suv",
    "bmw": "bmw",
    "camaro": "camaro",
    "jeep": "jeep",
    "motorcycle": "moto_grande",
    "bike": "bicicleta",
    "bicycle": "bicicleta",
    "scooter": "patinete",
}

# Tipos sob medida/arquitetônicos que permanecem procedurais a menos que `asset_id` seja explicitado
PROCEDURAL_ONLY_WITHOUT_EXPLICIT_ASSET = {
    "rug",
    "closet",
    "closet_open",
    "closet_module",
    "wardrobe",
    "shower",
    "vanity",
    "kitchen_sink",
    "kitchen_counter",
    "counter",
    "laundry_sink",
    "deck",
    "pergola",
    "ofuro",
    "pool",
    "pond",
}

# Palavras-chave de materiais que NÃO devem ser alterados pela cor principal genérica
_PROTECTED_MAT_KEYWORDS = (
    "glass", "vidro", "mirror", "espelho", "chrome", "cromado", "inox", "steel", "aco",
    "rubber", "borracha", "tire", "pneu", "screen", "tela", "display", "led", "emiss",
    "ember", "brasa", "flame", "fogo", "water", "agua", "soil", "terra", "dirt",
    "bark", "tronco", "pebble", "pedra_seixo", "black_metal", "iron", "ferro",
)

# Palavras-chave de materiais que costumam ser o acabamento principal recolorível
_PRIMARY_MAT_KEYWORDS = (
    "fabric", "tecido", "sofa", "velvet", "linho", "linen", "bed", "duvet", "cush",
    "pillow", "paint", "car", "body", "lataria", "shell", "coat", "ceramic", "porcelain",
    "terracotta", "wood", "madeira", "mdf", "laca", "lacquer", "plastic", "accent",
    "leather", "couro", "cloth", "upholster", "estof", "seat", "assento", "canopy",
    "umbrella", "toldo", "shade", "cupula", "pot", "vaso",
)

NAMED_COLORS_HEX: dict[str, str] = {
    "branco": "#F2F0EC",
    "off_white": "#F4F0E8",
    "offwhite": "#F4F0E8",
    "areia": "#D6CCC0",
    "bege": "#C8B8A6",
    "fendi": "#A89F91",
    "greige": "#B8B0A4",
    "cinza_claro": "#B8BCC0",
    "cinza": "#7A7E84",
    "cinza_escuro": "#3E4248",
    "grafite": "#2F3236",
    "chumbo": "#363A40",
    "preto": "#1C1D20",
    "azul": "#2E5A88",
    "azul_marinho": "#1E324A",
    "azul_petroleo": "#2F5160",
    "azul_claro": "#7DA3BD",
    "verde": "#3E6B48",
    "verde_salvia": "#7D9280",
    "verde_oliva": "#556B3E",
    "verde_musgo": "#3D5236",
    "terracota": "#B5684A",
    "caramelo": "#A66538",
    "marrom": "#5A3D2B",
    "madeira_clara": "#C49E72",
    "freijo": "#B8926A",
    "carvalho": "#AD8860",
    "nogueira": "#6E503B",
    "vermelho": "#9E2A2B",
    "vinho": "#6B2430",
    "rosa": "#C98996",
    "amarelo": "#D9A83B",
    "mostarda": "#C6922B",
    "dourado": "#C5A059",
    "prata": "#C0C5CA",
}


def _normalize(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", str(text))
    clean = "".join(c for c in nfkd if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "_", clean.lower()).strip("_")


def _srgb_channel_to_linear(c: float) -> float:
    c = max(0.0, min(1.0, float(c)))
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def parse_color_linear(color_spec: Any) -> tuple[float, float, float, float] | None:
    """Converte `#HEX`, nome de cor ou tupla RGB(A) em RGBA linear para o Blender."""
    if color_spec is None:
        return None
    if isinstance(color_spec, (list, tuple)) and len(color_spec) in (3, 4):
        vals = [float(v) for v in color_spec]
        if any(v > 1.0 for v in vals[:3]):
            vals = [v / 255.0 for v in vals[:3]] + ([vals[3]] if len(vals) == 4 else [1.0])
        elif len(vals) == 3:
            vals.append(1.0)
        return (
            _srgb_channel_to_linear(vals[0]),
            _srgb_channel_to_linear(vals[1]),
            _srgb_channel_to_linear(vals[2]),
            max(0.0, min(1.0, vals[3])),
        )
    if isinstance(color_spec, str):
        s = color_spec.strip()
        if not s:
            return None
        key = _normalize(s)
        if key in NAMED_COLORS_HEX:
            s = NAMED_COLORS_HEX[key]
        if s.startswith("#"):
            hx = s[1:]
            if len(hx) == 3:
                hx = "".join(ch * 2 for ch in hx)
            if len(hx) == 6:
                try:
                    r = int(hx[0:2], 16) / 255.0
                    g = int(hx[2:4], 16) / 255.0
                    b = int(hx[4:6], 16) / 255.0
                    return (
                        _srgb_channel_to_linear(r),
                        _srgb_channel_to_linear(g),
                        _srgb_channel_to_linear(b),
                        1.0,
                    )
                except ValueError:
                    return None
    return None


def scan_library() -> dict[str, dict[str, Any]]:
    """Indexa todos os `.blend` disponíveis em `blender_objects/` por slug e `env/slug`."""
    index: dict[str, dict[str, Any]] = {}
    if not OBJECTS_DIR.exists():
        return index
    for blend_file in sorted(OBJECTS_DIR.rglob("*.blend")):
        if "__pycache__" in blend_file.parts:
            continue
        rel = blend_file.parent.relative_to(OBJECTS_DIR)
        parts = rel.parts
        if len(parts) < 2:
            env = "geral"
            slug = parts[0]
        else:
            env = parts[0]
            slug = parts[-1]
        entry = {
            "id": f"{env}/{slug}",
            "env": env,
            "slug": slug,
            "blend_path": str(blend_file),
        }
        index[f"{env}/{slug}"] = entry
        index.setdefault(slug, entry)
    return index


_LIBRARY_CACHE: dict[str, dict[str, Any]] | None = None


def get_library_index(force_reload: bool = False) -> dict[str, dict[str, Any]]:
    global _LIBRARY_CACHE
    if _LIBRARY_CACHE is None or force_reload:
        _LIBRARY_CACHE = scan_library()
    return _LIBRARY_CACHE


def find_asset(query: str) -> dict[str, Any] | None:
    """Procura um asset pelo `env/slug`, `slug` exato ou correspondência normalizada."""
    if not query:
        return None
    idx = get_library_index()
    q_raw = query.strip().replace("\\", "/")
    if q_raw in idx:
        return idx[q_raw]
    q_norm = _normalize(q_raw)
    if q_norm in idx:
        return idx[q_norm]
    if "/" in q_raw:
        slug_part = _normalize(q_raw.split("/")[-1])
        if slug_part in idx:
            return idx[slug_part]
    # Busca por tokens em todos os slugs
    tokens = [t for t in q_norm.split("_") if len(t) >= 2]
    if not tokens:
        return None
    best_entry = None
    best_score = 0
    seen: set[str] = set()
    for entry in idx.values():
        eid = entry["id"]
        if eid in seen:
            continue
        seen.add(eid)
        slug_norm = _normalize(entry["slug"])
        score = sum(1 for t in tokens if t in slug_norm)
        if score == len(tokens) and score > best_score:
            best_score = score
            best_entry = entry
    return best_entry


def resolve_spec_item(item: dict[str, Any]) -> dict[str, Any] | None:
    """Resolve um item de `furniture` ou `garden` do `project_spec.json` para um asset da biblioteca."""
    if item.get("use_procedural") is True:
        return None

    explicit = item.get("asset_id") or item.get("library_slug") or item.get("asset")
    if explicit:
        found = find_asset(str(explicit))
        if found:
            return found

    ftype = _normalize(item.get("type", ""))
    if ftype in PROCEDURAL_ONLY_WITHOUT_EXPLICIT_ASSET:
        return None

    # Árvores / plantas: tentar casar pelo nome da espécie em plantas_jardim
    if ftype in ("tree", "plant", "shrub", "bush"):
        name_q = item.get("species") or item.get("name") or ""
        if name_q:
            found = find_asset(str(name_q))
            if found and found["env"] == "plantas_jardim":
                return found
        if ftype == "tree":
            return find_asset("arvore_ipe_ornamental")
        if ftype in ("shrub", "bush"):
            return find_asset("arbusto_buxinho")
        return find_asset("vaso_planta_chao")

    # Tentar slug direto igual ao type
    found = find_asset(ftype)
    if found:
        return found

    # Tentar tabela de mapeamento padrão
    mapped = DEFAULT_TYPE_TO_SLUG.get(ftype)
    if mapped:
        found = find_asset(mapped)
        if found:
            return found

    return None


# ---------------------------------------------------------------------------
# Funções Blender (bpy) — Importação, Posicionamento e Recolorização PBR
# ---------------------------------------------------------------------------

def _is_protected_material(mat_name: str) -> bool:
    low = _normalize(mat_name)
    return any(k in low for k in _PROTECTED_MAT_KEYWORDS)


def _is_primary_material(mat_name: str) -> bool:
    low = _normalize(mat_name)
    return any(k in low for k in _PRIMARY_MAT_KEYWORDS)


def _tint_material(mat: Any, rgba_linear: tuple[float, float, float, float]) -> bool:
    """Aplica uma cor linear PBR ao material preservando nós de textura/bump."""
    if mat is None:
        return False
    r, g, b, a = rgba_linear
    mat.diffuse_color = (r, g, b, a)
    if not getattr(mat, "use_nodes", False) or mat.node_tree is None:
        return True

    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return False

    # Evita destruir vidros ou emissores fortes
    if "Transmission Weight" in bsdf.inputs and bsdf.inputs["Transmission Weight"].default_value > 0.5:
        return False

    base_inp = bsdf.inputs.get("Base Color")
    if base_inp is None:
        return False

    if not base_inp.is_linked:
        base_inp.default_value = (r, g, b, a)
        return True

    # Percorre nós conectados ao Base Color (ColorRamp, Mix, etc.) para preservar veios/trama
    src_node = base_inp.links[0].from_node
    if src_node.type == "VALTORGB":
        elems = src_node.color_ramp.elements
        n_el = len(elems)
        for i, el in enumerate(elems):
            # Mantém contraste claro/escuro natural da textura procedural
            factor = 0.52 + 0.58 * (i / max(1, n_el - 1))
            el.color = (
                min(1.0, r * factor),
                min(1.0, g * factor),
                min(1.0, b * factor),
                a,
            )
        return True
    if src_node.type in ("MIX", "MIX_RGB"):
        # Atualiza entradas de cor do Mix mantendo o fator de ruído/textura
        for inp in src_node.inputs:
            if inp.type == "RGBA" and not inp.is_linked:
                if inp.name in ("A", "Color1"):
                    inp.default_value = (r * 0.72, g * 0.72, b * 0.72, a)
                else:
                    inp.default_value = (min(1.0, r * 1.08), min(1.0, g * 1.08), min(1.0, b * 1.08), a)
        return True

    # Fallback seguro: insere um Multiply/Mix ou substitui Base Color se não for textura reconhecida
    base_inp.default_value = (r, g, b, a)
    return True


def recolor_objects(
    objects: list[Any],
    color: Any = None,
    color_overrides: dict[str, Any] | None = None,
    instance_tag: str = "",
) -> int:
    """
    Isola materiais dos objetos importados e aplica `color` (cor principal)
    e/ou `color_overrides` (`{filtro_material_ou_objeto: cor}`).
    Retorna a quantidade de materiais recoloridos.
    """
    if color is None and not color_overrides:
        return 0

    # 1. Duplica materiais para que esta instância não altere outras instâncias da cena
    cloned_map: dict[str, Any] = {}
    mat_to_obj_names: dict[Any, list[str]] = {}
    for obj in objects:
        if obj.type != "MESH" or obj.data is None:
            continue
        for slot_idx, mat in enumerate(obj.data.materials):
            if mat is None:
                continue
            if mat.name not in cloned_map:
                new_mat = mat.copy()
                if instance_tag:
                    new_mat.name = f"{mat.name}_{instance_tag}"
                cloned_map[mat.name] = new_mat
            inst_mat = cloned_map[mat.name]
            obj.data.materials[slot_idx] = inst_mat
            mat_to_obj_names.setdefault(inst_mat, []).append(obj.name)

    recolored: set[str] = set()

    # 2. Aplica overrides específicos primeiro (`{"tecido": "#2F5160", "madeira": "#6E503B"}`)
    if isinstance(color_overrides, dict):
        for filter_key, col_val in color_overrides.items():
            rgba = parse_color_linear(col_val)
            if rgba is None:
                continue
            fk = _normalize(filter_key)
            for mat, obj_names in mat_to_obj_names.items():
                hay = _normalize(mat.name) + "_" + "_".join(_normalize(n) for n in obj_names)
                if fk in hay:
                    if _tint_material(mat, rgba):
                        recolored.add(mat.name)

    # 3. Aplica cor principal aos materiais primários não protegidos
    main_rgba = parse_color_linear(color)
    if main_rgba is not None:
        all_mats = list(mat_to_obj_names.keys())
        primary_candidates = [
            m for m in all_mats
            if m.name not in recolored and not _is_protected_material(m.name) and _is_primary_material(m.name)
        ]
        if not primary_candidates:
            primary_candidates = [
                m for m in all_mats
                if m.name not in recolored and not _is_protected_material(m.name)
            ]
        # Se houver vários materiais (ex.: madeira + tecido), prioriza o acabamento de destaque (tecido/estofado/pintura)
        highlight_first = [
            m for m in primary_candidates
            if any(k in _normalize(m.name) for k in ("fabric", "tecido", "sofa", "velvet", "linho", "bed", "duvet", "paint", "car", "body", "lataria", "upholster", "estof", "canopy", "shade"))
        ]
        targets = highlight_first if highlight_first else primary_candidates[:2]
        for mat in targets:
            if _tint_material(mat, main_rgba):
                recolored.add(mat.name)

    return len(recolored)


def _facing_to_z_angle(facing: str | None, rotation_deg: float | None = None) -> float:
    """Converte `facing` (`-y`, `+y`, `+x`, `-x`) ou `rotation_deg` em radianos (frente padrão = `-Y`)."""
    if rotation_deg is not None:
        return math.radians(float(rotation_deg))
    f = str(facing or "-y").strip().lower()
    if f == "+x":
        return math.pi * 0.5
    if f == "+y":
        return math.pi
    if f == "-x":
        return -math.pi * 0.5
    return 0.0


def _compute_world_bounds(objects: list[Any]):
    import bpy
    from mathutils import Vector

    bpy.context.view_layer.update()
    xs, ys, zs = [], [], []
    for obj in objects:
        if obj.type != "MESH" or obj.data is None or len(obj.data.vertices) == 0:
            continue
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            xs.append(wc.x)
            ys.append(wc.y)
            zs.append(wc.z)
    if not xs:
        return None
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))


def import_and_place_asset(
    blend_path: str,
    target_collection: Any,
    instance_name: str,
    bounds_xy: tuple[float, float, float, float],
    z_floor: float = 0.06,
    facing: str | None = "-y",
    target_height: float | None = None,
    color: Any = None,
    color_overrides: dict[str, Any] | None = None,
    fit_mode: str = "fit_bounds",
    rotation_deg: float | None = None,
) -> list[Any]:
    """
    Importa um objeto `.blend` da biblioteca `arquite-biblioteca-objetos`, posiciona
    exatamente em `bounds_xy` com base em `z_floor`, rotaciona conforme `facing`
    e aplica a cor desejada (`color` / `color_overrides`).
    """
    import bpy

    if not Path(blend_path).exists():
        return []

    # 1. Carrega coleções não-Studio do arquivo .blend
    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        valid_cols = [c for c in data_from.collections if c.lower() != "studio"]
        if valid_cols:
            data_to.collections = valid_cols
        else:
            data_to.objects = [
                o for o in data_from.objects if not o.lower().startswith("studio")
            ]

    imported_objs: list[Any] = []
    if data_to.collections:
        for col in data_to.collections:
            if col is None:
                continue
            for obj in list(col.all_objects):
                if obj.type in ("CAMERA", "LIGHT") or obj.name.lower().startswith("studio"):
                    continue
                if obj not in imported_objs:
                    imported_objs.append(obj)
            # Remove coleção temporária vazia da memória após extrair os objetos
            try:
                bpy.data.collections.remove(col)
            except Exception:
                pass
    else:
        for obj in data_to.objects:
            if obj is None:
                continue
            if obj.type in ("CAMERA", "LIGHT") or obj.name.lower().startswith("studio"):
                continue
            imported_objs.append(obj)

    if not imported_objs:
        return []

    # 2. Cria Empty Root para transformar o conjunto inteiro com precisão
    root = bpy.data.objects.new(f"{instance_name}_Root", None)
    target_collection.objects.link(root)

    imported_set = set(imported_objs)
    for obj in imported_objs:
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        target_collection.objects.link(obj)
        if obj.parent is None or obj.parent not in imported_set:
            obj.parent = root

    # 3. Rotaciona conforme `facing` (frente padrão da biblioteca = -Y)
    root.rotation_euler = (0.0, 0.0, _facing_to_z_angle(facing, rotation_deg))
    bounds = _compute_world_bounds(imported_objs)
    if bounds is None:
        return [root] + imported_objs

    bmin, bmax = bounds
    cur_w = max(bmax.x - bmin.x, 1e-4)
    cur_d = max(bmax.y - bmin.y, 1e-4)
    cur_h = max(bmax.z - bmin.z, 1e-4)

    x1, y1, x2, y2 = bounds_xy
    tgt_w = max(abs(x2 - x1), 0.05)
    tgt_d = max(abs(y2 - y1), 0.05)

    # 4. Escala mantendo proporção realista sem ultrapassar o retângulo anti-colisão
    if fit_mode == "uniform":
        s = min(tgt_w / cur_w, tgt_d / cur_d)
        if target_height and target_height > 0.05:
            sz = target_height / cur_h
            s = min(s, sz) if fit_mode == "uniform" else s
        root.scale = (s, s, s)
    else:
        sx = tgt_w / cur_w
        sy = tgt_d / cur_d
        # Evita distorção extrema: se a diferença entre sx e sy for grande, ajusta de forma suave
        s_avg = (sx + sy) * 0.5
        sz = (target_height / cur_h) if (target_height and target_height > 0.05) else s_avg
        # Limita razão de aspecto para manter estética fiel ao modelo 3D original
        if max(sx, sy) / max(min(sx, sy), 1e-4) > 1.45:
            s_fit = min(sx, sy)
            root.scale = (s_fit, s_fit, (target_height / cur_h) if (target_height and target_height > 0.05) else s_fit)
        else:
            root.scale = (sx, sy, sz)

    # 5. Translada para centralizar em XY e apoiar exatamente em `z_floor`
    bounds2 = _compute_world_bounds(imported_objs)
    if bounds2 is not None:
        bmin2, bmax2 = bounds2
        cx = (bmin2.x + bmax2.x) * 0.5
        cy = (bmin2.y + bmax2.y) * 0.5
        tgt_cx = (x1 + x2) * 0.5
        tgt_cy = (y1 + y2) * 0.5
        root.location.x += tgt_cx - cx
        root.location.y += tgt_cy - cy
        root.location.z += z_floor - bmin2.z

    # 6. Recolorização PBR conforme paleta desejada pela skill solicitante
    recolor_objects(
        imported_objs,
        color=color,
        color_overrides=color_overrides,
        instance_tag=instance_name,
    )

    bpy.context.view_layer.update()
    return [root] + imported_objs
