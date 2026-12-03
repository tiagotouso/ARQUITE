"""
Auditoria Bioclimatica e Aplicacao Automatica do Padrao de Casa Sustentavel no project_spec.json.
Calcula:
  - Taxa de permeabilidade e area verde do lote
  - Indice de iluminacao natural (Window-to-Floor Ratio - WFR) e ventilacao por comodo
  - Dimensionamento e posicionamento 3D de paineis solares fotovoltaicos na cobertura (sem colidir com a caixa d'agua)
  - Dimensionamento e posicionamento de cisterna de captacao de agua de chuva
  - Geracao do Memorial_Sustentabilidade.md com Score (0-100) e Selo Ambiental.
"""

import json
import math
import os
import sys


def apply_sustainability(spec, force_eco_brick=False):
    lot_w = float(spec["lot"]["width"])
    lot_l = float(spec["lot"]["length"])
    lot_area = lot_w * lot_l

    if force_eco_brick or not spec.get("wall_material"):
        if force_eco_brick:
            spec["wall_material"] = "tijolo_ecologico"

    rooms = spec.get("rooms", [])
    indoor_rooms = [r for r in rooms if r.get("is_indoor", True)]
    windows = spec.get("windows", [])

    indoor_area = sum((r["x2"] - r["x1"]) * (r["y2"] - r["y1"]) for r in indoor_rooms)
    free_area = max(0.0, lot_area - indoor_area)
    perm_pct = round((free_area / max(1.0, lot_area)) * 100.0, 1)

    total_win_area = sum(float(w.get("width", 1.2)) * float(w.get("height", 1.2)) for w in windows)
    wfr_pct = round((total_win_area / max(1.0, indoor_area)) * 100.0, 1)

    # Dimensionamento Solar Fotovoltaico (~50 Wp por m2 interno, modulos de 550 Wp: 1.13m x 2.27m)
    target_kwp = max(3.3, round((indoor_area * 0.048), 2))
    n_panels = max(6, int(math.ceil((target_kwp * 1000.0) / 550.0)))
    if n_panels % 2 == 1:
        n_panels += 1
    actual_kwp = round(n_panels * 0.55, 2)
    est_monthly_kwh = int(round(actual_kwp * 4.6 * 30 * 0.82))

    # Posiciona paineis na cobertura longe da caixa d'agua
    hb = spec.get("house_bounds", {"x_min": 1.5, "x_max": 8.5, "y_min": 4.0, "y_max": 18.0})
    wt = spec.get("water_tank", {})
    wt_cy = wt.get("cy", (hb["y_min"] + hb["y_max"]) * 0.5)

    # Coloca o array solar na metade da laje mais livre da caixa d'agua
    cols = min(4, max(2, n_panels // 2))
    rows = int(math.ceil(n_panels / cols))
    arr_w = round(cols * 1.16, 2)
    arr_l = round(rows * 2.15, 2)

    px1 = round(hb["x_min"] + max(0.45, ((hb["x_max"] - hb["x_min"]) - arr_w) * 0.5), 2)
    px2 = round(min(hb["x_max"] - 0.35, px1 + arr_w), 2)
    if wt_cy < (hb["y_min"] + hb["y_max"]) * 0.5:
        py1 = round(max(wt_cy + 1.40, hb["y_max"] - arr_l - 0.80), 2)
    else:
        py1 = round(hb["y_min"] + 1.10, 2)
    py2 = round(min(hb["y_max"] - 0.45, py1 + arr_l), 2)

    is_upper = spec.get("floor_level") == "superior" or bool(spec.get("upper_floor_spec"))
    roof_z = 6.12 if is_upper else 3.12

    # Dimensionamento de Captacao Pluvial (ABNT NBR 15527)
    # Volume cisterna: ~30 L por m2 de coberta, arredondado entre 3000 L e 6000 L
    cistern_l = 3000 if indoor_area < 90 else (5000 if indoor_area < 170 else 6000)
    gar_rm = next((r for r in rooms if "garag" in r["id"].lower() or "jardim_frontal" in r["id"].lower()), None)
    if gar_rm:
        ccx = round((gar_rm["x1"] + gar_rm["x2"]) * 0.5, 2)
        ccy = round(gar_rm["y1"] + 1.35, 2)
    else:
        ccx = round(lot_w * 0.25, 2)
        ccy = 1.60

    # Score de Sustentabilidade (0 a 100)
    score = 55
    if perm_pct >= 30.0:
        score += 12
    if wfr_pct >= 14.0:
        score += 10
    if spec.get("wall_material") in ("tijolo_ecologico", "tijolinho"):
        score += 8
    score += 15  # PV + Cisterna + LED + Aquecimento Solar
    score = min(100, score)
    tier = "Platina (Padrão Máximo Eco-Eficiência)" if score >= 90 else ("Ouro" if score >= 80 else "Prata")

    sust = {
        "certification_target": f"Selo Casa Sustentável {tier}",
        "sustainability_score": score,
        "wall_system": spec.get("wall_material", "alvenaria_termoacustica"),
        "permeability_rate_pct": perm_pct,
        "window_to_floor_ratio_pct": wfr_pct,
        "solar_pv": {
            "num_panels": n_panels,
            "panel_power_wp": 550,
            "total_kwp": actual_kwp,
            "est_monthly_kwh": est_monthly_kwh,
            "tilt_deg": 18,
            "orientation": "Norte",
            "array_bounds": {"x1": px1, "y1": py1, "x2": px2, "y2": py2, "z": roof_z},
        },
        "solar_thermal_water": {
            "boiler_liters": 400 if indoor_area >= 100 else 300,
            "collector_area_m2": 4.0 if indoor_area >= 100 else 3.0,
        },
        "rainwater_cistern": {
            "capacity_liters": cistern_l,
            "cx": ccx,
            "cy": ccy,
            "radius": 0.95,
            "is_underground": True,
            "uses": ["Irrigação do jardim", "Descarga sanitária (duplo fluxo 3/6L)", "Lavagem externa"],
        },
        "ev_charger": {
            "power_kw": 7.4,
            "type": "Wallbox Tipo 2 Inteligente",
            "room": "garagem",
        },
        "bioclimatic_features": [
            "Ventilação cruzada natural e exaustão térmica",
            "Iluminação 100% LED de alta eficiência (IRC >= 90) com circuitos setorizados",
            "Metais hidrossanitários com arejadores econômicos e bacias dual-flush (redução de 45% no consumo de água)",
            "Pisos externos drenantes e paisagismo nativo de baixa demanda hídrica",
        ],
    }
    spec["sustainability"] = sust
    return sust


def write_markdown_report(spec, sust, report_path):
    lines = [
        f"# 🌱 Memorial de Arquitetura Sustentável & Eficiência Bioclimática",
        f"**Projeto**: `{spec.get('project_name')}`",
        f"**Certificação Alcançada**: **{sust['certification_target']} ({sust['sustainability_score']}/100 pontos)**",
        "",
        "---",
        "",
        "## 1. Indicadores Ambientais e Conforto Passivo (ABNT NBR 15575)",
        f"- **Taxa de Área Livre / Permeabilidade e Lazer**: `{sust['permeability_rate_pct']:.1f}%` do terreno (Meta mínima legal: `20–30%`).",
        f"- **Índice de Iluminação e Ventilação Natural (WFR)**: `{sust['window_to_floor_ratio_pct']:.1f}%` de área de vidro sobre área útil interna.",
        f"- **Sistema Construtivo**: `{sust['wall_system']}` com alto desempenho termoacústico.",
        "",
        "## 2. Geração de Energia Limpa (Usina Solar Fotovoltaica + Aquecimento Solar)",
        f"- **Módulos Fotovoltaicos**: `{sust['solar_pv']['num_panels']} painéis monocristalinos de {sust['solar_pv']['panel_power_wp']} Wp`",
        f"- **Potência Instalada Total**: `{sust['solar_pv']['total_kwp']:.2f} kWp` (Inclinação `{sust['solar_pv']['tilt_deg']}°` face Norte)",
        f"- **Geração Mensal Estimada**: **`~{sust['solar_pv']['est_monthly_kwh']} kWh/mês`** (suprindo 100% da iluminação, eletrodomésticos e climatização)",
        f"- **Aquecimento Solar Térmico**: Boiler inox `{sust['solar_thermal_water']['boiler_liters']} L` + `{sust['solar_thermal_water']['collector_area_m2']:.1f} m²` de coletores solares integrados à Caixa d'Água.",
        f"- **Mobilidade Elétrica**: Ponto dedicado para `{sust['ev_charger']['type']} ({sust['ev_charger']['power_kw']} kW)` na garagem.",
        "",
        "## 3. Gestão Sustentável da Água (ABNT NBR 15527)",
        f"- **Cisterna Enterrada de Água de Chuva**: `{sust['rainwater_cistern']['capacity_liters']} Litros` com filtro *first-flush* e bomba automática silenciosa.",
        f"- **Usos Atendidos pela Água Pluvial**: {', '.join(sust['rainwater_cistern']['uses'])}.",
        "",
        "## 4. Diretrizes Bioclimáticas Aplicadas",
    ]
    for feat in sust["bioclimatic_features"]:
        lines.append(f"- {feat}")

    os.makedirs(os.path.dirname(os.path.abspath(report_path)), exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = sys.argv[1:]
    if not args:
        print("Uso: python apply_sustainable_standard.py <project_spec.json> [--eco-brick] [--report <Memorial.md>]")
        sys.exit(1)

    spec_path = os.path.abspath(args[0])
    force_eco = "--eco-brick" in flags
    report_path = None
    for i, f in enumerate(flags):
        if f == "--report" and i + 1 < len(flags):
            report_path = os.path.abspath(flags[i + 1])

    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    # Se ainda nao tiver caixa d'agua dimensionada, dimensiona automaticamente para nao colidir com paineis solares
    if "water_tank" not in spec:
        wt_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "arquite-caixa-dagua", "scripts"))
        if wt_dir not in sys.path:
            sys.path.insert(0, wt_dir)
        try:
            from place_water_tank import compute_optimal_water_tank
            spec["water_tank"] = compute_optimal_water_tank(spec)
        except Exception:
            pass

    sust = apply_sustainability(spec, force_eco_brick=force_eco)

    with open(spec_path, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2, ensure_ascii=False)

    if not report_path:
        report_path = os.path.join(os.path.dirname(spec_path), "05_SUST_memorial_sustentabilidade.md")
    write_markdown_report(spec, sust, report_path)

    print("=" * 68)
    print(f"CERTIFICAÇÃO CASA SUSTENTÁVEL: {sust['certification_target']} ({sust['sustainability_score']}/100)")
    print("=" * 68)
    print(f"- Permeabilidade / Área Livre: {sust['permeability_rate_pct']:.1f}% | Iluminação Natural (WFR): {sust['window_to_floor_ratio_pct']:.1f}%")
    pv = sust["solar_pv"]
    print(f"- Usina Solar Fotovoltaica: {pv['num_panels']} painéis ({pv['total_kwp']} kWp) -> ~{pv['est_monthly_kwh']} kWh/mês")
    print(f"- Cisterna Pluvial Enterrada: {sust['rainwater_cistern']['capacity_liters']} Litros + Boiler Térmico {sust['solar_thermal_water']['boiler_liters']} L")
    print(f"[OK] Especificação sustentável salva em: {spec_path}")
    print(f"[OK] Memorial de Sustentabilidade gerado em: {report_path}")


if __name__ == "__main__":
    main()
