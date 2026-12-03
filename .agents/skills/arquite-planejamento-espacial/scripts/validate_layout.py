import json
import sys
import math


def boxes_overlap(a, b, tol=1e-4):
    """Return True if 2D bounding boxes a and b overlap by more than tol."""
    return (
        a["x1"] + tol < b["x2"]
        and a["x2"] - tol > b["x1"]
        and a["y1"] + tol < b["y2"]
        and a["y2"] - tol > b["y1"]
    )


def box_inside(inner, outer, tol=1e-4):
    """Return True if inner box is completely inside outer box (within tol)."""
    return (
        inner["x1"] >= outer["x1"] - tol
        and inner["x2"] <= outer["x2"] + tol
        and inner["y1"] >= outer["y1"] - tol
        and inner["y2"] <= outer["y2"] + tol
    )


def get_door_clearance_box(door, walls_h, walls_v):
    """Compute the 2D bounding box of the door swing quadrant plus entry clearance."""
    w = door["width"]
    pos = door["pos"]
    if door["wall_type"] == "h":
        wall = next(wh for wh in walls_h if wh["id"] == door["wall_id"])
        y_wall_lo = wall["y"]
        y_wall_hi = wall["y"] + wall["t"]
        x1 = pos
        x2 = pos + w
        if door["swing"] == "+y":
            return {"x1": x1, "y1": y_wall_hi, "x2": x2, "y2": y_wall_hi + w, "label": f"Porta {door['id']}"}
        else:
            return {"x1": x1, "y1": y_wall_lo - w, "x2": x2, "y2": y_wall_lo, "label": f"Porta {door['id']}"}
    else:
        wall = next(wv for wv in walls_v if wv["id"] == door["wall_id"])
        x_wall_lo = wall["x"]
        x_wall_hi = wall["x"] + wall["t"]
        y1 = pos
        y2 = pos + w
        if door["swing"] == "+x":
            return {"x1": x_wall_hi, "y1": y1, "x2": x_wall_hi + w, "y2": y2, "label": f"Porta {door['id']}"}
        else:
            return {"x1": x_wall_lo - w, "y1": y1, "x2": x_wall_lo, "y2": y2, "label": f"Porta {door['id']}"}


def get_opening_clearance_box(op, walls_h, walls_v, depth=0.45):
    """Compute clearance box on both sides of an open passage."""
    w = op["width"]
    pos = op["pos"]
    if op["wall_type"] == "h":
        wall = next(wh for wh in walls_h if wh["id"] == op["wall_id"])
        return {
            "x1": pos,
            "y1": wall["y"] - depth,
            "x2": pos + w,
            "y2": wall["y"] + wall["t"] + depth,
            "label": f"Passagem {op['id']}",
        }
    else:
        wall = next(wv for wv in walls_v if wv["id"] == op["wall_id"])
        return {
            "x1": wall["x"] - depth,
            "y1": pos,
            "x2": wall["x"] + wall["t"] + depth,
            "y2": pos + w,
            "label": f"Passagem {op['id']}",
        }


def validate_walls_and_openings(spec, errors, warnings):
    """
    Valida matematicamente que nenhuma parede saia do meio ou da borda de uma porta,
    janela ou passagem (T-junction sobre vao), que haja boneca minima nas extremidades,
    e que duas aberturas na mesma parede nao se sobreponham.
    """
    walls_h = {w["id"]: w for w in spec.get("walls_h", [])}
    walls_v = {w["id"]: w for w in spec.get("walls_v", [])}

    all_ops = []
    for kind, label in [("doors", "Porta"), ("windows", "Janela"), ("openings", "Vão/Passagem")]:
        for o in spec.get(kind, []):
            all_ops.append((kind, label, o))

    # 1. Verifica limites da parede, boneca e colisao T-junction com paredes perpendiculares
    by_wall = {}
    for kind, label, o in all_ops:
        wid = o["wall_id"]
        wtype = o["wall_type"]
        p1 = float(o["pos"])
        p2 = round(p1 + float(o["width"]), 4)
        by_wall.setdefault(wid, []).append((p1, p2, label, o["id"]))

        if wtype == "h":
            if wid not in walls_h:
                errors.append(f"{label} '{o['id']}' referencia parede horizontal inexistente '{wid}'.")
                continue
            wh = walls_h[wid]
            wx1, wx2 = float(wh["x1"]), float(wh["x2"])
            wy1, wy2 = float(wh["y"]), float(wh["y"] + wh["t"])

            if p1 < wx1 - 1e-4 or p2 > wx2 + 1e-4:
                errors.append(
                    f"{label} '{o['id']}' [{p1:.2f}..{p2:.2f}] extrapolou os limites da parede '{wid}' [{wx1:.2f}..{wx2:.2f}]."
                )
            elif kind in ("doors", "windows") and (p1 < wx1 + 0.04 or p2 > wx2 - 0.04):
                warnings.append(
                    f"{label} '{o['id']}' [{p1:.2f}..{p2:.2f}] está sem boneca mínima (>=0.05m) na extremidade da parede '{wid}' [{wx1:.2f}..{wx2:.2f}]."
                )

            # T-junction check: qualquer parede vertical que toque ou cruze o intervalo [p1, p2]
            for wv in walls_v.values():
                vx1, vx2 = float(wv["x"]), float(wv["x"] + wv["t"])
                vy1, vy2 = float(wv["y1"]), float(wv["y2"])
                # Se a parede vertical encosta ou cruza a faixa Y da parede horizontal
                if vy2 > wy1 - 0.01 and vy1 < wy2 + 0.01:
                    # E a faixa X da parede vertical invade o vao [p1, p2]
                    if vx2 > p1 + 0.005 and vx1 < p2 - 0.005:
                        errors.append(
                            f"PAREDE SAINDO DE {label.upper()}: A parede vertical '{wv['id']}' (x={vx1:.2f}..{vx2:.2f}, y={vy1:.2f}..{vy2:.2f}) "
                            f"brota/colide diretamente com {label} '{o['id']}' (x={p1:.2f}..{p2:.2f}) na parede '{wid}'!"
                        )
        else:
            if wid not in walls_v:
                errors.append(f"{label} '{o['id']}' referencia parede vertical inexistente '{wid}'.")
                continue
            wv = walls_v[wid]
            vy1, vy2 = float(wv["y1"]), float(wv["y2"])
            vx1, vx2 = float(wv["x"]), float(wv["x"] + wv["t"])

            if p1 < vy1 - 1e-4 or p2 > vy2 + 1e-4:
                errors.append(
                    f"{label} '{o['id']}' [{p1:.2f}..{p2:.2f}] extrapolou os limites da parede '{wid}' [{vy1:.2f}..{vy2:.2f}]."
                )
            elif kind in ("doors", "windows") and (p1 < vy1 + 0.04 or p2 > vy2 - 0.04):
                warnings.append(
                    f"{label} '{o['id']}' [{p1:.2f}..{p2:.2f}] está sem boneca mínima (>=0.05m) na extremidade da parede '{wid}' [{vy1:.2f}..{vy2:.2f}]."
                )

            # T-junction check: qualquer parede horizontal que toque ou cruze o intervalo [p1, p2]
            for wh in walls_h.values():
                hx1, hx2 = float(wh["x1"]), float(wh["x2"])
                hy1, hy2 = float(wh["y"]), float(wh["y"] + wh["t"])
                if hx2 > vx1 - 0.01 and hx1 < vx2 + 0.01:
                    if hy2 > p1 + 0.005 and hy1 < p2 - 0.005:
                        errors.append(
                            f"PAREDE SAINDO DE {label.upper()}: A parede horizontal '{wh['id']}' (y={hy1:.2f}..{hy2:.2f}, x={hx1:.2f}..{hx2:.2f}) "
                            f"brota/colide diretamente com {label} '{o['id']}' (y={p1:.2f}..{p2:.2f}) na parede '{wid}'!"
                        )

    # 2. Verifica sobreposicao entre duas aberturas na mesma parede
    for wid, ops in by_wall.items():
        ops_sorted = sorted(ops, key=lambda item: item[0])
        for i in range(len(ops_sorted) - 1):
            a_p1, a_p2, a_lbl, a_id = ops_sorted[i]
            b_p1, b_p2, b_lbl, b_id = ops_sorted[i + 1]
            if a_p2 > b_p1 + 1e-3:
                errors.append(
                    f"Sobreposição de vãos na parede '{wid}': {a_lbl} '{a_id}' [{a_p1:.2f}..{a_p2:.2f}] "
                    f"invade {b_lbl} '{b_id}' [{b_p1:.2f}..{b_p2:.2f}]."
                )


def validate_project(spec_path):
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    errors = []
    warnings = []

    lot_w = spec["lot"]["width"]
    lot_l = spec["lot"]["length"]
    lot_box = {"x1": 0.0, "y1": 0.0, "x2": lot_w, "y2": lot_l}

    rooms = {r["id"]: r for r in spec.get("rooms", [])}
    walls_h = spec.get("walls_h", [])
    walls_v = spec.get("walls_v", [])

    # 0. Validate walls vs doors/windows/openings (Anti T-Junction on openings!)
    validate_walls_and_openings(spec, errors, warnings)

    # 1. Validate rooms within lot and no indoor room overlap
    indoor_rooms = [r for r in spec.get("rooms", []) if r.get("is_indoor", True)]
    for i, r1 in enumerate(indoor_rooms):
        if not box_inside(r1, lot_box):
            errors.append(f"Cômodo '{r1['name']}' ({r1['id']}) excede os limites do lote 0..{lot_w} x 0..{lot_l}.")
        for r2 in indoor_rooms[i + 1 :]:
            if boxes_overlap(r1, r2):
                errors.append(f"Sobreposição entre cômodos internos: '{r1['name']}' e '{r2['name']}'.")

    # 2. Compute all wall boxes
    wall_boxes = []
    for wh in walls_h:
        wall_boxes.append({"id": wh["id"], "x1": wh["x1"], "y1": wh["y"], "x2": wh["x2"], "y2": wh["y"] + wh["t"]})
    for wv in walls_v:
        wall_boxes.append({"id": wv["id"], "x1": wv["x"], "y1": wv["y1"], "x2": wv["x"] + wv["t"], "y2": wv["y2"]})

    # 3. Compute door and opening clearance zones
    clearances = []
    for d in spec.get("doors", []):
        clearances.append(get_door_clearance_box(d, walls_h, walls_v))
    for op in spec.get("openings", []):
        clearances.append(get_opening_clearance_box(op, walls_h, walls_v))

    # 4. Validate indoor furniture
    furniture = spec.get("furniture", [])
    solid_furn = [f for f in furniture if not f.get("is_flat", False)]

    for item in furniture:
        rm_id = item.get("room")
        if rm_id and rm_id in rooms:
            rm = rooms[rm_id]
            if not box_inside(item, rm):
                errors.append(
                    f"Móvel '{item['name']}' ({item['id']}) [{item['x1']},{item['y1']}..{item['x2']},{item['y2']}] "
                    f"está fora dos limites internos do cômodo '{rm['name']}' [{rm['x1']},{rm['y1']}..{rm['x2']},{rm['y2']}]."
                )
        for wb in wall_boxes:
            if boxes_overlap(item, wb):
                errors.append(f"Móvel '{item['name']}' ({item['id']}) colide com a parede '{wb['id']}'.")

    for i, f1 in enumerate(solid_furn):
        z1_a = float(f1.get("z_base", 0.06))
        z2_a = z1_a + float(f1.get("height", 0.75))
        for f2 in solid_furn[i + 1 :]:
            z1_b = float(f2.get("z_base", 0.06))
            z2_b = z1_b + float(f2.get("height", 0.75))
            # Permite objetos apoiados sobre bancadas/mesas (z_base >= topo do movel abaixo) sem falso erro de colisao
            z_overlap = (z2_a > z1_b + 0.01) and (z2_b > z1_a + 0.01)
            if z_overlap and boxes_overlap(f1, f2):
                errors.append(f"Sobreposição entre móveis sólidos: '{f1['name']}' ({f1['id']}) e '{f2['name']}' ({f2['id']}).")
        if not f1.get("is_tabletop", False) and not f1.get("is_wall_mounted", False):
            for clr in clearances:
                if boxes_overlap(f1, clr):
                    errors.append(
                        f"Móvel '{f1['name']}' ({f1['id']}) invade a área de giro/passagem de '{clr['label']}' "
                        f"[{clr['x1']:.2f},{clr['y1']:.2f}..{clr['x2']:.2f},{clr['y2']:.2f}]."
                    )

    # 5. Validate garden & outdoor objects
    garden_items = spec.get("garden", [])
    solid_garden = []
    for g in garden_items:
        if "cx" in g and "cy" in g and "r" in g:
            g_box = {
                "id": g["id"],
                "name": g["name"],
                "x1": g["cx"] - g["r"],
                "y1": g["cy"] - g["r"],
                "x2": g["cx"] + g["r"],
                "y2": g["cy"] + g["r"],
                "is_walkable_surface": g.get("is_walkable_surface", False),
                "is_overhead": g.get("is_overhead", False),
            }
        else:
            g_box = g

        if not box_inside(g_box, lot_box):
            errors.append(f"Item externo '{g['name']}' ({g['id']}) excede os limites do lote.")

        if not g_box.get("is_walkable_surface", False) and not g_box.get("is_overhead", False):
            for wb in wall_boxes:
                if boxes_overlap(g_box, wb):
                    errors.append(f"Item externo '{g['name']}' ({g['id']}) colide com a parede '{wb['id']}'.")
            solid_garden.append(g_box)

    for i, g1 in enumerate(solid_garden):
        for g2 in solid_garden[i + 1 :]:
            if boxes_overlap(g1, g2):
                errors.append(f"Sobreposição no jardim/exterior entre '{g1['name']}' e '{g2['name']}'.")

    # Summary print
    print("=" * 65)
    print(f"RELATÓRIO DE VALIDAÇÃO ESPACIAL E ANTI-COLISÃO: {spec.get('project_name')}")
    print("=" * 65)
    print(f"- Terreno: {lot_w:.2f} m x {lot_l:.2f} m ({lot_w * lot_l:.2f} m²)")
    hb = spec.get("house_bounds", {})
    if hb:
        hw = hb["x_max"] - hb["x_min"]
        hl = hb["y_max"] - hb["y_min"]
        print(f"- Projeção da Casa Compacta: {hw:.2f} m x {hl:.2f} m ({hw * hl:.2f} m²)")
        print(f"- Área Livre (Jardim, Lazer, Garagem e Recuos): {lot_w * lot_l - hw * hl:.2f} m² ({(1 - (hw*hl)/(lot_w*lot_l))*100:.1f}% do lote)")
    print(f"- Cômodos internos verificados: {len(indoor_rooms)}")
    print(f"- Móveis internos verificados: {len(furniture)}")
    print(f"- Elementos de jardim/lazer/garagem verificados: {len(garden_items)}")
    print(f"- Portas, janelas e passagens verificadas contra paredes (T-junction): {len(spec.get('doors', [])) + len(spec.get('windows', [])) + len(spec.get('openings', []))}")
    print("-" * 65)

    if errors:
        print(f"STATUS: FALHOU COM {len(errors)} ERRO(S):")
        for err in errors:
            print(f"  [ERRO] {err}")
        sys.exit(1)
    else:
        print("STATUS: VALIDADO COM SUCESSO (0 erros de colisão, sobreposição ou paredes saindo de portas/janelas!)")
        if warnings:
            for w in warnings:
                print(f"  [AVISO] {w}")
        sys.exit(0)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python validate_layout.py <project_spec.json>")
        sys.exit(1)
    validate_project(sys.argv[1])
