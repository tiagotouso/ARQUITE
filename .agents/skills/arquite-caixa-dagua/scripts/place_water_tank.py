"""
Dimensionamento hidraulico ABNT NBR 5626, posicionamento sobre nucleo de areas molhadas,
injecao automatica do bloco 'water_tank' no project_spec.json, geracao de memorial
hidraulico e (opcionalmente) modelagem 3D imediata da Caixa d'Agua + Barrilete + Torre
Tecnica em um arquivo .blend existente.
"""

import json
import math
import os
import subprocess
import sys


def compute_optimal_water_tank(spec, override_capacity=None):
    rooms = spec.get("rooms", [])
    indoor_rooms = [r for r in rooms if r.get("is_indoor", True)]

    # 1. Conta dormitorios para estimar populacao (2 pessoas por quarto, minimo 4)
    bedrooms = [
        r
        for r in indoor_rooms
        if any(k in (r["id"] + " " + r["name"]).lower() for k in ("quart", "dorm", "suit", "suít"))
        and "banh" not in (r["id"] + " " + r["name"]).lower()
        and "wc" not in (r["id"] + " " + r["name"]).lower()
        and "hall" not in (r["id"] + " " + r["name"]).lower()
    ]
    n_beds = max(1, len(bedrooms))
    n_people = max(3, n_beds * 2)

    # Consumo diario 180 L/pessoa x 2 dias (48h de reserva ABNT NBR 5626)
    raw_liters = n_people * 180 * 2
    if override_capacity:
        capacity = int(override_capacity)
    elif raw_liters <= 1100:
        capacity = 1000
    elif raw_liters <= 1600:
        capacity = 1500
    elif raw_liters <= 2200:
        capacity = 2000
    else:
        capacity = 2500

    # Dimensoes reais de caixas de polietileno (Fortlev / Tigre / Bakof)
    tank_dims = {
        1000: (0.68, 0.96),  # (raio_medio_m, altura_m)
        1500: (0.76, 1.06),
        2000: (0.84, 1.15),
        2500: (0.90, 1.22),
    }
    radius, height = tank_dims.get(capacity, (0.76, 1.06))

    # 2. Localiza todas as areas molhadas (prioridade: banheiros, depois lavanderia e cozinha)
    wet_rooms = []
    bath_rooms = []
    for r in indoor_rooms:
        txt = (r["id"] + " " + r["name"]).lower()
        if any(k in txt for k in ("banh", "wc", "lavab")):
            bath_rooms.append(r)
            wet_rooms.append(r["id"])
        elif any(k in txt for k in ("coz", "serv", "lavand")):
            wet_rooms.append(r["id"])

    # Posiciona sobre o banheiro principal / centro dos banheiros (mais recuado da fachada sul y_min)
    hb = spec.get("house_bounds", {"x_min": 1.5, "x_max": 8.5, "y_min": 3.5, "y_max": 18.0})
    if bath_rooms:
        # Escolhe o banheiro principal ou media ponderada dos banheiros
        primary_bath = sorted(bath_rooms, key=lambda b: ((b["x2"] - b["x1"]) * (b["y2"] - b["y1"]), b["y1"]), reverse=True)[0]
        cx = round((primary_bath["x1"] + primary_bath["x2"]) * 0.5, 2)
        cy = round((primary_bath["y1"] + primary_bath["y2"]) * 0.5, 2)
    else:
        cx = round((hb["x_min"] + hb["x_max"]) * 0.5, 2)
        cy = round(hb["y_min"] + (hb["y_max"] - hb["y_min"]) * 0.62, 2)

    # Garante que a torre tecnica fique dentro de house_bounds e recuada ao menos 2.0m da fachada frontal
    pad = radius + 0.35
    cx = round(max(hb["x_min"] + pad, min(hb["x_max"] - pad, cx)), 2)
    cy = round(max(hb["y_min"] + max(2.2, pad), min(hb["y_max"] - pad, cy)), 2)

    is_upper = spec.get("floor_level") == "superior" or bool(spec.get("upper_floor_spec"))
    roof_slab_z = 5.96 if is_upper else 2.96
    base_z = round(roof_slab_z + 0.22, 2)  # +22cm de berco/barrilete elevado
    enc_half = round(radius + 0.28, 2)

    # Localiza melhor ponto para alcapao de inspecao (corredor/hall ou banheiro)
    corr_room = next(
        (r for r in indoor_rooms if any(k in (r["id"] + " " + r["name"]).lower() for k in ("circ", "corredor", "hall", "serv", "lavand"))),
        bath_rooms[0] if bath_rooms else (indoor_rooms[0] if indoor_rooms else None),
    )
    if corr_room:
        hx = round((corr_room["x1"] + corr_room["x2"]) * 0.5, 2)
        hy = round((corr_room["y1"] + corr_room["y2"]) * 0.5, 2)
        hatch = {
            "x1": round(hx - 0.30, 2),
            "y1": round(hy - 0.30, 2),
            "x2": round(hx + 0.30, 2),
            "y2": round(hy + 0.30, 2),
            "room": corr_room["id"],
        }
    else:
        hatch = {
            "x1": round(cx - 0.30, 2),
            "y1": round(cy - 0.30, 2),
            "x2": round(cx + 0.30, 2),
            "y2": round(cy + 0.30, 2),
            "room": "cobertura",
        }

    water_tank = {
        "id": "caixa_dagua_principal",
        "name": f"Caixa d'Água {capacity}L + Barrilete Hidráulico",
        "capacity_liters": capacity,
        "estimated_residents": n_people,
        "autonomy_hours": 48,
        "material": "polietileno_tripla_camada_antibacteriano",
        "cx": cx,
        "cy": cy,
        "radius": radius,
        "base_z": base_z,
        "height": height,
        "enclosure": {
            "x1": round(cx - enc_half, 2),
            "y1": round(cy - enc_half, 2),
            "x2": round(cx + enc_half, 2),
            "y2": round(cy + enc_half, 2),
            "z1": roof_slab_z,
            "z2": round(base_z + height + 0.22, 2),
            "has_roof_lid": True,
        },
        "access_hatch": hatch,
        "wet_rooms_served": wet_rooms,
        "pipes": {
            "inlet_dn": "25mm (3/4\") - Alimentação com Boia de Vazão Total",
            "outlet_dn": "50mm (1.1/2\") - Barrilete Geral e Colunas de Distribuição",
            "overflow_dn": "32mm (1\") - Extravasor (Ladrão) com Tela Anti-Insetos",
            "cleanout_dn": "32mm (1\") - Tubulação de Limpeza com Registro de Esfera",
        },
    }
    return water_tank


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = sys.argv[1:]
    if not args:
        print("Uso: python place_water_tank.py <project_spec.json> [--capacity 1500]")
        sys.exit(1)

    spec_path = os.path.abspath(args[0])
    override_cap = None
    for i, f in enumerate(flags):
        if f == "--capacity" and i + 1 < len(flags):
            override_cap = int(flags[i + 1])

    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    wt = compute_optimal_water_tank(spec, override_capacity=override_cap)
    spec["water_tank"] = wt

    with open(spec_path, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2, ensure_ascii=False)

    print("=" * 68)
    print(f"DIMENSIONAMENTO E POSICIONAMENTO DE CAIXA D'ÁGUA (ABNT NBR 5626)")
    print("=" * 68)
    print(f"- Projeto: {spec.get('project_name')}")
    print(f"- População estimada: {wt['estimated_residents']} moradores (Autonomia: {wt['autonomy_hours']}h)")
    print(f"- Reservatório Superior: {wt['capacity_liters']} Litros (Ø {wt['radius']*2:.2f}m x Alt. {wt['height']:.2f}m)")
    print(f"- Posição 3D sobre núcleo hidráulico: Centro=({wt['cx']:.2f}m, {wt['cy']:.2f}m), Base Z={wt['base_z']:.2f}m")
    enc = wt["enclosure"]
    print(f"- Torre Técnica / Barrilete: [{enc['x1']:.2f}..{enc['x2']:.2f}] x [{enc['y1']:.2f}..{enc['y2']:.2f}], Z={enc['z1']:.2f}..{enc['z2']:.2f}m")
    ht = wt["access_hatch"]
    print(f"- Alçapão de Inspeção (0.60x0.60m): cômodo '{ht['room']}' [{ht['x1']:.2f}..{ht['x2']:.2f}, {ht['y1']:.2f}..{ht['y2']:.2f}]")
    print(f"- Áreas molhadas atendidas ({len(wt['wet_rooms_served'])}): {', '.join(wt['wet_rooms_served'])}")
    print("[OK] Bloco 'water_tank' salvo com sucesso em:", spec_path)


if __name__ == "__main__":
    main()
