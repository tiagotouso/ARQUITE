"""
Motor Astronomico Solar e Lunar das 4 Estacoes a partir das Coordenadas dos 4 Pontos do Terreno.
100% compatível com Python padrao + Pillow (PIL), sem depender de matplotlib!
Gera:
  1. Estudo_Solar_Lunar_4_Estacoes.png (Prancha 4K 2400x1600 com Carta Solar Estereografica + Trajetoria Lunar + 4 Mapas de Sombras na Planta: Verao, Outono, Inverno, Primavera)
  2. Simulador_Solar_Lunar_4_Estacoes.html (Simulador 3D WebGL / Three.js interativo com animacao 24h do Sol e da Lua nas 4 estacoes)
  3. Relatorio_Insolacao_4_Estacoes.md (Analise bioclimatica detalhada por comodo e estacao)
"""

import json
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont


SEASONS = [
    {"key": "verao", "name": "Verão (Solstício 21/Dez)", "decl_sun": -23.44, "decl_moon": +18.5, "color": "#F97316", "rgb": (249, 115, 22)},
    {"key": "outono", "name": "Outono (Equinócio 20/Mar)", "decl_sun": 0.0, "decl_moon": -4.0, "color": "#EAB308", "rgb": (234, 179, 8)},
    {"key": "inverno", "name": "Inverno (Solstício 21/Jun)", "decl_sun": +23.44, "decl_moon": -23.0, "color": "#38BDF8", "rgb": (56, 189, 248)},
    {"key": "primavera", "name": "Primavera (Equinócio 22/Set)", "decl_sun": 0.0, "decl_moon": +6.0, "color": "#10B981", "rgb": (16, 185, 129)},
]


def parse_four_points(coords_str, spec):
    """
    Interpreta os 4 pontos do terreno informados pelo usuario:
      - Se forem coordenadas GPS (lat, lon em graus decimais, ex: -23.55,-46.63), converte para metros
        locais e extrai latitude media e azimute do Norte Verdadeiro (north_angle_deg).
      - Se forem coordenadas metricas (x, y), usa latitude default (-23.55 SP/Brasil) ou informada.
    """
    lot_w = float(spec["lot"]["width"])
    lot_l = float(spec["lot"]["length"])
    default_pts = [(0.0, 0.0), (lot_w, 0.0), (lot_w, lot_l), (0.0, lot_l)]

    if not coords_str:
        sc = spec.get("site_coordinates", {})
        if sc.get("points"):
            pts = [tuple(p) for p in sc["points"]]
            return pts, float(sc.get("latitude", -23.55)), float(sc.get("longitude", -46.63)), float(sc.get("north_angle_deg", 0.0))
        return default_pts, -23.55, -46.63, 0.0

    raw_pairs = [p.strip() for p in coords_str.replace("|", ";").split(";") if p.strip()]
    parsed = []
    for rp in raw_pairs[:4]:
        parts = [float(x.strip()) for x in rp.split(",") if x.strip()]
        if len(parts) >= 2:
            parsed.append((parts[0], parts[1]))

    if len(parsed) < 4:
        return default_pts, -23.55, -46.63, 0.0

    is_gps = all(-90.0 <= p[0] <= 90.0 and -180.0 <= p[1] <= 180.0 for p in parsed) and (
        max(abs(p[0] - parsed[0][0]) for p in parsed) < 0.05
    )
    if is_gps:
        lat_avg = sum(p[0] for p in parsed) / 4.0
        lon_avg = sum(p[1] for p in parsed) / 4.0
        m_per_deg_lat = 111132.0
        m_per_deg_lon = 111320.0 * math.cos(math.radians(lat_avg))
        local_en = [
            (
                round((p[1] - parsed[0][1]) * m_per_deg_lon, 2),
                round((p[0] - parsed[0][0]) * m_per_deg_lat, 2),
            )
            for p in parsed
        ]
        dx = local_en[1][0] - local_en[0][0]
        dy = local_en[1][1] - local_en[0][1]
        front_angle_deg = math.degrees(math.atan2(dy, dx))
        north_angle_deg = round(-front_angle_deg, 1)
        return parsed, round(lat_avg, 6), round(lon_avg, 6), north_angle_deg
    else:
        dx = parsed[1][0] - parsed[0][0]
        dy = parsed[1][1] - parsed[0][1]
        north_angle_deg = round(-math.degrees(math.atan2(dy, dx)), 1)
        return parsed, -23.55, -46.63, north_angle_deg


def solar_position(lat_deg, decl_deg, hour_solar, north_angle_deg=0.0):
    lat = math.radians(lat_deg)
    decl = math.radians(decl_deg)
    h_angle = math.radians((hour_solar - 12.0) * 15.0)

    sin_alt = math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(h_angle)
    sin_alt = max(-1.0, min(1.0, sin_alt))
    alt = math.asin(sin_alt)
    alt_deg = math.degrees(alt)

    cos_decl = math.cos(decl)
    sin_decl = math.sin(decl)
    v_east = -cos_decl * math.sin(h_angle)
    v_north = sin_decl * math.cos(lat) - cos_decl * math.sin(lat) * math.cos(h_angle)

    az_rad = math.atan2(v_east, v_north)
    az_true_deg = (math.degrees(az_rad) + 360.0) % 360.0
    az_plan_deg = (az_true_deg - north_angle_deg + 360.0) % 360.0
    az_plan_rad = math.radians(az_plan_deg)

    sun_dir_x = math.sin(az_plan_rad) * math.cos(alt)
    sun_dir_y = math.cos(az_plan_rad) * math.cos(alt)
    sun_dir_z = math.sin(alt)

    if alt_deg > 3.0:
        cot_alt = min(2.8, 1.0 / max(0.25, math.tan(alt)))
        sh_dx = -math.sin(az_plan_rad) * cot_alt
        sh_dy = -math.cos(az_plan_rad) * cot_alt
    else:
        sh_dx, sh_dy = 0.0, 0.0

    return {
        "alt_deg": round(alt_deg, 2),
        "az_true_deg": round(az_true_deg, 2),
        "az_plan_deg": round(az_plan_deg, 2),
        "sun_vec": (round(sun_dir_x, 4), round(sun_dir_y, 4), round(sun_dir_z, 4)),
        "shadow_per_m": (round(sh_dx, 4), round(sh_dy, 4)),
    }


def load_upper_floors(spec_path, spec):
    """
    Carrega automaticamente todos os pavimentos superiores (2o, 3o, N-esimo piso)
    quando o projeto e um sobrado ou edificio multi-pavimento.
    Suporta:
      - spec['upper_floors']: lista de caminhos relativos/absolutos ou dicts de spec
      - spec['upper_floor_spec']: caminho relativo/absoluto (ex: 'project_spec_superior.json')
      - Deteccao automatica de 'project_spec_superior.json' na mesma pasta de spec_path.
    Retorna lista de dicts: [{'floor_index': 2, 'z_floor': 3.16, 'z_top': 6.06, 'spec': {...}}, ...]
    """
    base_dir = os.path.dirname(os.path.abspath(spec_path))
    raw_entries = []
    if isinstance(spec.get("upper_floors"), list) and spec["upper_floors"]:
        raw_entries = spec["upper_floors"]
    elif spec.get("upper_floor_spec"):
        raw_entries = [spec["upper_floor_spec"]]
    else:
        auto_sup = os.path.join(base_dir, "project_spec_superior.json")
        if os.path.exists(auto_sup) and os.path.abspath(auto_sup) != os.path.abspath(spec_path):
            raw_entries = [auto_sup]

    floors = []
    for idx, entry in enumerate(raw_entries, start=2):
        f_spec = None
        if isinstance(entry, dict):
            f_spec = entry
        elif isinstance(entry, str):
            cand = entry if os.path.isabs(entry) else os.path.join(base_dir, entry)
            if os.path.exists(cand):
                with open(cand, "r", encoding="utf-8") as fh:
                    f_spec = json.load(fh)
        if f_spec:
            z_floor = round(0.06 + (idx - 1) * 3.10, 3)  # 2o piso = 3.16m, 3o piso = 6.26m
            z_top = round(z_floor + 2.90, 3)             # 2o piso = 6.06m, 3o piso = 9.16m
            floors.append({
                "floor_index": idx,
                "z_floor": z_floor,
                "z_top": z_top,
                "spec": f_spec,
            })
    return floors


def compute_building_height(spec, upper_floors):
    """Retorna altura total arquitetonica (incluindo platibanda) conforme o numero de pavimentos."""
    if not upper_floors:
        return 3.20
    top_wall = upper_floors[-1]["z_top"]
    return round(top_wall + 0.89, 2)  # laje de cobertura + platibanda (~6.95m para 2 pisos)


def generate_four_seasons_chart(spec, out_png, lat_deg, lon_deg, north_angle_deg, four_pts, upper_floors=None):
    """Renderiza prancha 4K (2400x1550) usando Pillow (PIL) com Carta Solar/Lunar e 4 Mapas Sazonais."""
    upper_floors = upper_floors or []
    num_floors = 1 + len(upper_floors)
    total_h = compute_building_height(spec, upper_floors)
    W, H = 2400, 1550
    img = Image.new("RGBA", (W, H), (17, 23, 21, 255))
    draw = ImageDraw.Draw(img, "RGBA")

    try:
        f_h1 = ImageFont.truetype("arialbd.ttf", 32)
        f_h2 = ImageFont.truetype("arialbd.ttf", 22)
        f_sub = ImageFont.truetype("arial.ttf", 19)
        f_sm = ImageFont.truetype("arialbd.ttf", 15)
        f_xs = ImageFont.truetype("arial.ttf", 13)
    except Exception:
        f_h1 = f_h2 = f_sub = f_sm = f_xs = ImageFont.load_default()

    # Header
    draw.rectangle([0, 0, W, 118], fill=(24, 33, 29, 255))
    title = f"ESTUDO SOLAR E LUNAR DAS 4 ESTAÇÕES — {spec.get('project_name', '').upper()}"
    draw.text((42, 22), title[:82], fill=(245, 240, 230, 255), font=f_h1)
    pts_str = "  |  ".join(f"P{i+1}: ({p[0]}, {p[1]})" for i, p in enumerate(four_pts))
    pav_lbl = f"{num_floors} Pavimentos (H={total_h:.2f}m)" if num_floors > 1 else f"1 Pavimento (H={total_h:.2f}m)"
    sub = f"{pav_lbl}   •   Lat: {lat_deg:.4f}°   •   Norte: {north_angle_deg:+.1f}°   •   {pts_str}"
    draw.text((42, 70), sub[:145], fill=(214, 177, 112, 255), font=f_sub)

    # Painel Esquerdo: Carta Solar & Lunar Estereográfica (x=36..820, y=145..1510)
    draw.rounded_rectangle([36, 145, 820, 1510], radius=16, fill=(25, 34, 31, 255), outline=(60, 76, 68, 255), width=2)
    draw.text((428, 175), "CARTA SOLAR & LUNAR ESTEREOGRÁFICA", fill=(245, 240, 230, 255), font=f_h2, anchor="mm")
    draw.text((428, 206), "Trajetória aparente do Sol (05h–19h) e Lua Cheia nas 4 Estações", fill=(165, 178, 171, 255), font=f_xs, anchor="mm")

    cx_p, cy_p, R_p = 428, 610, 310
    # Circulos de altitude (15, 30, 45, 60, 75, 90)
    for alt_ring in (0, 15, 30, 45, 60, 75):
        rr = int(R_p * (90 - alt_ring) / 90.0)
        draw.ellipse([cx_p - rr, cy_p - rr, cx_p + rr, cy_p + rr], outline=(52, 68, 61, 255), width=2 if alt_ring == 0 else 1)
        if alt_ring > 0:
            draw.text((cx_p + 6, cy_p - rr + 4), f"{alt_ring}°", fill=(140, 155, 148, 255), font=f_xs)

    # Eixos Cardeais N, L, S, O
    for ang_deg, lbl in [(0, "NORTE (0°)"), (90, "LESTE (90°)"), (180, "SUL (180°)"), (270, "OESTE (270°)")]:
        ar = math.radians(ang_deg)
        x_end = cx_p + int(math.sin(ar) * (R_p + 28))
        y_end = cy_p - int(math.cos(ar) * (R_p + 28))
        draw.line([cx_p, cy_p, cx_p + int(math.sin(ar) * R_p), cy_p - int(math.cos(ar) * R_p)], fill=(55, 72, 65, 255), width=1)
        draw.text((x_end, y_end), lbl, fill=(214, 177, 112, 255), font=f_sm, anchor="mm")

    # Desenha arcos solares das 4 estacoes
    for s in SEASONS:
        pts_arc = []
        for step in range(141):
            h = 5.0 + step * 0.1
            pos = solar_position(lat_deg, s["decl_sun"], h, north_angle_deg)
            if pos["alt_deg"] > 0:
                ar = math.radians(pos["az_plan_deg"])
                rr = R_p * (90.0 - pos["alt_deg"]) / 90.0
                px = cx_p + int(math.sin(ar) * rr)
                py = cy_p - int(math.cos(ar) * rr)
                pts_arc.append((px, py))
        if len(pts_arc) >= 2:
            draw.line(pts_arc, fill=(*s["rgb"], 255), width=4)
        for hm in range(7, 18, 2):
            pm = solar_position(lat_deg, s["decl_sun"], hm, north_angle_deg)
            if pm["alt_deg"] > 0:
                ar = math.radians(pm["az_plan_deg"])
                rr = R_p * (90.0 - pm["alt_deg"]) / 90.0
                px = cx_p + int(math.sin(ar) * rr)
                py = cy_p - int(math.cos(ar) * rr)
                draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(*s["rgb"], 255), outline=(255, 255, 255, 220))
                if s["key"] in ("verao", "inverno"):
                    draw.text((px, py - 14), f"{hm}h", fill=(245, 240, 230, 255), font=f_xs, anchor="mm")

    # Arcos da Lua Cheia (Verao e Inverno)
    for m_decl, m_rgb in [(+18.5, (147, 197, 253)), (-23.0, (196, 181, 253))]:
        m_pts = []
        for step in range(141):
            h = 5.0 + step * 0.1
            pos = solar_position(lat_deg, m_decl, h, north_angle_deg)
            if pos["alt_deg"] > 0:
                ar = math.radians(pos["az_plan_deg"])
                rr = R_p * (90.0 - pos["alt_deg"]) / 90.0
                m_pts.append((cx_p + int(math.sin(ar) * rr), cy_p - int(math.cos(ar) * rr)))
        for k in range(0, len(m_pts) - 1, 2):
            draw.line([m_pts[k], m_pts[k + 1]], fill=(*m_rgb, 230), width=2)

    # Legenda e Tabela de Efemerides no painel esquerdo
    ly = 985
    draw.text((64, ly), "LEGENDA & CULMINAÇÃO SOLAR/LUNAR (12h / 24h):", fill=(214, 177, 112, 255), font=f_sm)
    ly += 34
    for s in SEASONS:
        p12 = solar_position(lat_deg, s["decl_sun"], 12.0, north_angle_deg)
        pm12 = solar_position(lat_deg, s["decl_moon"], 12.0, north_angle_deg)
        draw.rectangle([64, ly + 3, 92, ly + 21], fill=(*s["rgb"], 255))
        draw.text(
            (106, ly),
            f"{s['name']}: Sol máx {p12['alt_deg']:.1f}°  |  Lua máx {pm12['alt_deg']:.1f}°",
            fill=(235, 240, 236, 255),
            font=f_sub,
        )
        ly += 36

    ly += 14
    draw.rounded_rectangle([60, ly, 796, 1480], radius=12, fill=(18, 25, 22, 255), outline=(52, 68, 61, 255))
    draw.text((80, ly + 16), "DIRETRIZES BIOCLIMÁTICAS EXTRAÍDAS DO ESTUDO:", fill=(214, 177, 112, 255), font=f_sm)
    tips = [
        "• Verão (21/Dez): Sol alto ao meio-dia -> sombras curtas; piscina e placas",
        "  solares recebem insolação máxima.",
        "• Outono/Primavera: Sol nasce a Leste (quartos) e põe-se a Oeste.",
        "• Inverno (21/Jun): Sol inclinado ao Norte aquece salas e quartos no inverno.",
        "• Lua Cheia: Maior altitude nas noites de inverno, iluminando jardim e deck.",
    ]
    ty = ly + 48
    for t in tips:
        draw.text((80, ty), t, fill=(205, 215, 210, 255), font=f_xs)
        ty += 24

    # 4 Mapas Sazonais de Sombras sobre a Planta (Grid 2x2 a direita: x=850..2364, y=145..1510)
    lot_w = float(spec["lot"]["width"])
    lot_l = float(spec["lot"]["length"])
    hb = spec.get("house_bounds", {"x_min": 1.5, "x_max": 8.5, "y_min": 3.5, "y_max": 18.0})
    # Volumes projetores de sombra: 1o piso (altura 3.16m) + cada pavimento superior com seu proprio bounds e altura real!
    shadow_volumes = [{"hb": hb, "h": 3.20 if not upper_floors else 3.16}]
    for uf in upper_floors:
        uhb = uf["spec"].get("house_bounds", hb)
        uh = total_h if uf is upper_floors[-1] else uf["z_top"]
        shadow_volumes.append({"hb": uhb, "h": uh})

    grid_W = (2364 - 850 - 28) // 2
    grid_H = (1510 - 145 - 28) // 2

    for idx, s in enumerate(SEASONS):
        gc = idx % 2
        gr = idx // 2
        bx0 = 850 + gc * (grid_W + 28)
        by0 = 145 + gr * (grid_H + 28)
        bx1 = bx0 + grid_W
        by1 = by0 + grid_H

        draw.rounded_rectangle([bx0, by0, bx1, by1], radius=16, fill=(25, 34, 31, 255), outline=(*s["rgb"], 200), width=2)
        draw.ellipse([bx0 + 22, by0 + 18, bx0 + 40, by0 + 36], fill=(*s["rgb"], 255))
        draw.text((bx0 + 50, by0 + 16), f"{s['name'].upper()}", fill=(*s["rgb"], 255), font=f_h2)

        # Escala para desenhar o lote centralizado no card
        scale = min((grid_W - 220) / max(1.0, lot_w), (grid_H - 140) / max(1.0, lot_l))
        ox = bx0 + int((grid_W - lot_w * scale) * 0.5)
        oy = by0 + 70 + int((grid_H - 95 - lot_l * scale) * 0.5)

        def to_px(x_m, y_m):
            return (ox + int(x_m * scale), oy + int((lot_l - y_m) * scale))

        # Gramado do lote
        p_sw = to_px(0, 0)
        p_ne = to_px(lot_w, lot_l)
        draw.rectangle([p_sw[0], p_ne[1], p_ne[0], p_sw[1]], fill=(74, 118, 62, 255), outline=(214, 177, 112, 255), width=2)

        # Sombras projetadas de TODOS os pavimentos (09h Manha, 12h Meio-Dia, 16h Tarde), com clip dentro do card
        def clip_card(pt):
            return (max(bx0 + 8, min(bx1 - 8, pt[0])), max(by0 + 54, min(by1 - 8, pt[1])))

        for h_t, sh_rgba in [(9.0, (10, 22, 18, 72)), (12.0, (8, 16, 14, 92)), (16.0, (25, 16, 10, 78))]:
            sp = solar_position(lat_deg, s["decl_sun"], h_t, north_angle_deg)
            sdx, sdy = sp["shadow_per_m"]
            for vol in shadow_volumes:
                vhb = vol["hb"]
                vh = vol["h"]
                dx_m = sdx * vh
                dy_m = sdy * vh
                b_pts = [
                    clip_card(to_px(vhb["x_min"], vhb["y_min"])),
                    clip_card(to_px(vhb["x_max"], vhb["y_min"])),
                    clip_card(to_px(vhb["x_max"], vhb["y_max"])),
                    clip_card(to_px(vhb["x_min"], vhb["y_max"])),
                ]
                s_pts = [
                    clip_card(to_px(vhb["x_min"] + dx_m, vhb["y_min"] + dy_m)),
                    clip_card(to_px(vhb["x_max"] + dx_m, vhb["y_min"] + dy_m)),
                    clip_card(to_px(vhb["x_max"] + dx_m, vhb["y_max"] + dy_m)),
                    clip_card(to_px(vhb["x_min"] + dx_m, vhb["y_max"] + dy_m)),
                ]
                for i in range(4):
                    j = (i + 1) % 4
                    draw.polygon([b_pts[i], b_pts[j], s_pts[j], s_pts[i]], fill=sh_rgba)
                draw.polygon(s_pts, fill=sh_rgba)

        # Comodos da casa
        for rm in spec.get("rooms", []):
            is_ind = rm.get("is_indoor", True)
            if not is_ind and rm.get("floor_type") == "grama":
                continue
            p1 = to_px(rm["x1"], rm["y2"])
            p2 = to_px(rm["x2"], rm["y1"])
            fc = (238, 232, 220, 255) if is_ind else (198, 194, 185, 255)
            draw.rectangle([p1[0], p1[1], p2[0], p2[1]], fill=fc, outline=(55, 62, 58, 255), width=1)
            if (rm["x2"] - rm["x1"]) >= 1.6 and (rm["y2"] - rm["y1"]) >= 1.5:
                pc = to_px((rm["x1"] + rm["x2"]) * 0.5, (rm["y1"] + rm["y2"]) * 0.5)
                draw.text(pc, rm["name"][:12], fill=(28, 35, 32, 255), font=f_xs, anchor="mm")

        # Piscina / Ofuro / Deck / Arvores / Caixa d'Agua
        for g in spec.get("garden", []):
            gt = g.get("type")
            if gt in ("pool", "ofuro"):
                p1 = to_px(g["x1"], g["y2"])
                p2 = to_px(g["x2"], g["y1"])
                draw.rectangle([p1[0], p1[1], p2[0], p2[1]], fill=(41, 182, 246, 255), outline=(2, 119, 189, 255), width=2)
            elif gt == "deck":
                p1 = to_px(g["x1"], g["y2"])
                p2 = to_px(g["x2"], g["y1"])
                draw.rectangle([p1[0], p1[1], p2[0], p2[1]], fill=(178, 118, 68, 255), outline=(109, 65, 29, 255), width=1)
            elif gt == "tree":
                pc = to_px(g["cx"], g["cy"])
                rr = max(4, int(g.get("r", 0.5) * scale))
                draw.ellipse([pc[0] - rr, pc[1] - rr, pc[0] + rr, pc[1] + rr], fill=(46, 115, 40, 255), outline=(25, 66, 20, 255))

        wt = spec.get("water_tank")
        if wt:
            pc = to_px(wt["cx"], wt["cy"])
            rr = max(5, int(wt["radius"] * scale))
            draw.ellipse([pc[0] - rr, pc[1] - rr, pc[0] + rr, pc[1] + rr], fill=(2, 136, 209, 220), outline=(255, 255, 255, 255))

        # Indicadores de direcao do Sol (09h, 12h, 16h) e Lua (22h)
        cx_l, cy_l = to_px(lot_w * 0.5, lot_l * 0.5)
        rad_ind = int(max(lot_w, lot_l) * scale * 0.48)
        for h_t, lbl_h, rgb_h in [(9.0, "Sol 09h", (253, 224, 71)), (12.0, "Sol 12h", (251, 146, 60)), (16.0, "Sol 16h", (248, 113, 113))]:
            sp = solar_position(lat_deg, s["decl_sun"], h_t, north_angle_deg)
            az_r = math.radians(sp["az_plan_deg"])
            sx = cx_l + int(math.sin(az_r) * rad_ind)
            sy = cy_l - int(math.cos(az_r) * rad_ind)
            tx = cx_l + int(math.sin(az_r) * (rad_ind * 0.65))
            ty = cy_l - int(math.cos(az_r) * (rad_ind * 0.65))
            draw.line([sx, sy, tx, ty], fill=(*rgb_h, 255), width=3)
            draw.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=(*rgb_h, 255))
            draw.text((sx, sy - 14), f"{lbl_h} ({sp['alt_deg']:.0f}°)", fill=(*rgb_h, 255), font=f_xs, anchor="mm")

        mp = solar_position(lat_deg, s["decl_moon"], 14.5, north_angle_deg)
        maz_r = math.radians(mp["az_plan_deg"])
        mx = cx_l + int(math.sin(maz_r) * (rad_ind * 0.85))
        my = cy_l - int(math.cos(maz_r) * (rad_ind * 0.85))
        draw.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(147, 197, 253, 255))
        draw.text((mx, my + 16), f"Lua ({mp['alt_deg']:.0f}°)", fill=(147, 197, 253, 255), font=f_xs, anchor="mm")

    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    img.convert("RGB").save(out_png, "PNG", optimize=True)


def generate_interactive_3d_html(spec, out_html, lat_deg, lon_deg, north_angle_deg, four_pts, upper_floors=None):
    """
    Gera um Simulador 3D Interativo em HTML5 + Three.js (WebGL) com sombras reais em tempo real
    para 1 ou multiplos pavimentos (terreo + 2o/3o+ pisos + varandas + platibanda/cobertura),
    controles das 4 estacoes, slider de 24h (Sol + Lua Cheia + estrelas e luzes noturnas da casa)
    e marcacao dos 4 pontos do terreno.
    """
    upper_floors = upper_floors or []
    num_floors = 1 + len(upper_floors)
    total_h = compute_building_height(spec, upper_floors)
    spec_json_str = json.dumps(spec, ensure_ascii=False)
    upper_json_str = json.dumps(upper_floors, ensure_ascii=False)
    pts_json_str = json.dumps(four_pts, ensure_ascii=False)
    seasons_json_str = json.dumps(SEASONS, ensure_ascii=False)
    pav_badge = f"{num_floors} Pavimentos (Altura Total: {total_h:.2f} m)" if num_floors > 1 else f"1 Pavimento Térreo (Altura: {total_h:.2f} m)"
    upper_toggle_html = (
        '<label style="display:inline-flex;align-items:center;gap:6px;margin-top:6px;margin-left:12px;font-size:0.78rem;cursor:pointer;">'
        '<input type="checkbox" id="toggle-upper" checked onchange="toggleUpperFloors(this.checked)" /> Mostrar Pavimentos Superiores</label>'
        if upper_floors else ""
    )

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Simulador Solar e Lunar 3D (4 Estações) — {spec.get('project_name', '')}</title>
<style>
  :root {{ --bg: #0d1311; --panel: rgba(20, 28, 25, 0.92); --gold: #d4ad68; --text: #f3efe6; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', system-ui, sans-serif; background: var(--bg); color: var(--text); overflow: hidden; height: 100vh; width: 100vw; }}
  #canvas-container {{ position: absolute; inset: 0; }}
  .hud-top {{ position: absolute; top: 16px; left: 16px; right: 16px; display: flex; justify-content: space-between; align-items: flex-start; pointer-events: none; z-index: 10; }}
  .card {{ background: var(--panel); backdrop-filter: blur(10px); border: 1px solid rgba(212,173,104,0.35); border-radius: 14px; padding: 14px 18px; pointer-events: auto; box-shadow: 0 12px 32px rgba(0,0,0,0.45); }}
  .card h1 {{ font-size: 1.08rem; color: var(--gold); margin-bottom: 4px; }}
  .card p {{ font-size: 0.80rem; color: #b9c2bd; }}
  .coords-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 6px 14px; margin-top: 8px; font-size: 0.76rem; color: #e2ece6; }}
  .hud-bottom {{ position: absolute; bottom: 18px; left: 50%; transform: translateX(-50%); width: min(920px, 94vw); z-index: 10; }}
  .seasons-bar {{ display: flex; gap: 8px; margin-bottom: 12px; flex-wrap: wrap; }}
  .season-btn {{ flex: 1; padding: 9px 12px; border-radius: 9px; border: 1px solid rgba(255,255,255,0.14); background: rgba(255,255,255,0.06); color: #fff; font-weight: 600; cursor: pointer; transition: 0.2s; font-size: 0.84rem; }}
  .season-btn.active {{ background: var(--gold); color: #111614; border-color: var(--gold); }}
  .timeline-row {{ display: flex; align-items: center; gap: 14px; }}
  .play-btn {{ background: var(--gold); color: #111614; border: none; border-radius: 9px; padding: 9px 18px; font-weight: 700; cursor: pointer; font-size: 0.88rem; min-width: 115px; }}
  input[type=range] {{ flex: 1; accent-color: var(--gold); cursor: pointer; }}
  .time-badge {{ font-size: 1.15rem; font-weight: 700; color: var(--gold); min-width: 170px; text-align: right; }}
  .astro-info {{ display: flex; justify-content: space-between; margin-top: 8px; font-size: 0.78rem; color: #b9c2bd; }}
</style>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
</head>
<body>
<div id="canvas-container"></div>

<div class="hud-top">
  <div class="card">
    <h1>☀️🌙 Estudo Solar & Lunar 3D — 4 Estações</h1>
    <p>{spec.get('project_name', '')} • <b style="color:#d4ad68">{pav_badge}</b></p>
    <div class="coords-grid" id="coords-box"></div>
  </div>
  <div class="card" style="text-align:right">
    <h1 id="body-active">☀️ Sol Diurno</h1>
    <p id="alt-az-txt">Altitude: --° | Azimute: --°</p>
    <p style="margin-top:4px;color:#86efac" id="facade-insolation">Analisando incidência nas fachadas...</p>
    <div>
      <label style="display:inline-flex;align-items:center;gap:6px;margin-top:8px;font-size:0.78rem;cursor:pointer;">
        <input type="checkbox" id="toggle-roof" checked onchange="toggleRoof(this.checked)" /> Mostrar Cobertura / Caixa d'Água
      </label>
      {upper_toggle_html}
    </div>
  </div>
</div>

<div class="hud-bottom card">
  <div class="seasons-bar">
    <button class="season-btn active" onclick="setSeason(0, this)">☀️ Verão (21/Dez)</button>
    <button class="season-btn" onclick="setSeason(1, this)">🍂 Outono (20/Mar)</button>
    <button class="season-btn" onclick="setSeason(2, this)">❄️ Inverno (21/Jun)</button>
    <button class="season-btn" onclick="setSeason(3, this)">🌸 Primavera (22/Set)</button>
    <button class="season-btn" onclick="toggleCycle4Seasons(this)" id="cycle-btn">🔄 Animação 4 Estações</button>
  </div>
  <div class="timeline-row">
    <button class="play-btn" id="play-btn" onclick="togglePlay()">⏸ Pausar</button>
    <input type="range" id="hour-slider" min="0" max="24" step="0.05" value="10.0" oninput="onSlider(this.value)" />
    <div class="time-badge" id="clock-txt">10:00h (Manhã)</div>
  </div>
  <div class="astro-info">
    <span>Arraste com o botão esquerdo para girar 360° • Scroll para zoom • Botão direito para mover</span>
    <span>Latitude: {lat_deg:.4f}° | Norte: {north_angle_deg:+.1f}°</span>
  </div>
</div>

<script>
const SPEC = {spec_json_str};
const UPPER_FLOORS = {upper_json_str};
const TOTAL_HEIGHT_M = {total_h};
const FOUR_PTS = {pts_json_str};
const SEASONS = {seasons_json_str};
const LAT_DEG = {lat_deg};
const NORTH_ANGLE_DEG = {north_angle_deg};

const cbox = document.getElementById('coords-box');
FOUR_PTS.forEach((pt, idx) => {{
  const d = document.createElement('div');
  d.innerHTML = `<b>Ponto ${{idx+1}}:</b> (${{pt[0]}}, ${{pt[1]}})`;
  cbox.appendChild(d);
}});

const container = document.getElementById('canvas-container');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87CEEB);

const lotW = SPEC.lot.width;
const lotL = SPEC.lot.length;

const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.2, 500);
camera.position.set(lotW * 0.5 - 16, 17, lotL * 0.5 + 19);

const renderer = new THREE.WebGLRenderer({{ antialias: true }});
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
container.appendChild(renderer.domElement);

const controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.target.set(lotW * 0.5, 1.2, lotL * 0.5);
controls.enableDamping = true;

function to3D(x, y, z) {{
  return new THREE.Vector3(x, z, lotL - y);
}}

function addBox3D(x1, y1, z1, x2, y2, z2, colorHex, parentGroup, castShadow=true, opacity=1.0) {{
  const w = Math.abs(x2 - x1);
  const d = Math.abs(y2 - y1);
  const h = Math.abs(z2 - z1);
  if (w < 0.005 || d < 0.005 || h < 0.005) return null;
  const geom = new THREE.BoxGeometry(w, h, d);
  const mat = new THREE.MeshStandardMaterial({{
    color: colorHex,
    roughness: 0.65,
    transparent: opacity < 1.0,
    opacity: opacity
  }});
  const mesh = new THREE.Mesh(geom, mat);
  const cx = (x1 + x2) * 0.5;
  const cy = (y1 + y2) * 0.5;
  const cz = (z1 + z2) * 0.5;
  mesh.position.copy(to3D(cx, cy, cz));
  mesh.castShadow = castShadow;
  mesh.receiveShadow = true;
  (parentGroup || scene).add(mesh);
  return mesh;
}}

addBox3D(-40, -40, -0.15, lotW + 40, lotL + 40, -0.02, 0x3b692f, scene, false);
addBox3D(0, 0, -0.02, lotW, lotL, 0.02, 0x5c9448, scene, false);

const cornerLocal = [[0,0], [lotW,0], [lotW,lotL], [0,lotL]];
cornerLocal.forEach((c, i) => {{
  const postG = new THREE.CylinderGeometry(0.14, 0.14, 1.2, 16);
  const postM = new THREE.MeshStandardMaterial({{ color: 0xd4ad68 }});
  const post = new THREE.Mesh(postG, postM);
  post.position.copy(to3D(c[0], c[1], 0.6));
  scene.add(post);
}});

const floorColors = {{
  porcelanato_bege: 0xefe9de,
  porcelanato_claro: 0xf5f3ee,
  ceramica_clara: 0xe3ecef,
  madeira_clara: 0xc89664,
  piso_garagem: 0xc8c4bc
}};
const wallColor = (SPEC.wall_material === 'tijolo_ecologico' || SPEC.wall_material === 'tijolinho') ? 0xb35d3b : 0xf2eee7;
const perimColor = SPEC.perimeter_material === 'bloco_cimento' ? 0x878b8c : (SPEC.wall_material === 'tijolo_ecologico' ? 0x8c472b : 0xd6d0c4);

function buildFloorWallsAndRooms(floorSpec, zFloor, zWallTop, parentGroup, isUpper=false) {{
  // 1. Laje intermediaria e pisos de acabamento
  if (isUpper) {{
    const fhb = floorSpec.house_bounds;
    if (fhb) {{
      addBox3D(fhb.x_min, fhb.y_min, zFloor - 0.20, fhb.x_max, fhb.y_max, zFloor - 0.01, 0xd8d5ce, parentGroup, true);
    }}
  }}
  (floorSpec.rooms || []).forEach(rm => {{
    if (rm.floor_type === 'grama') return;
    const col = floorColors[rm.floor_type] || 0xefe9de;
    addBox3D(rm.x1, rm.y1, isUpper ? zFloor - 0.015 : 0.02, rm.x2, rm.y2, zFloor, col, parentGroup, isUpper);
    // Guarda-corpo de vidro para varandas em pavimentos superiores
    if (isUpper && rm.is_indoor === false) {{
      addBox3D(rm.x1, rm.y1, zFloor, rm.x2, rm.y1 + 0.05, zFloor + 1.05, 0x88d4f2, parentGroup, false, 0.35);
      addBox3D(rm.x1, rm.y1, zFloor, rm.x1 + 0.05, rm.y2, zFloor + 1.05, 0x88d4f2, parentGroup, false, 0.35);
      addBox3D(rm.x2 - 0.05, rm.y1, zFloor, rm.x2, rm.y2, zFloor + 1.05, 0x88d4f2, parentGroup, false, 0.35);
    }}
  }});

  // 2. Paredes com recortes reais de portas, janelas e vaos
  const wallsH = {{}};
  const wallsV = {{}};
  (floorSpec.walls_h || []).forEach(w => wallsH[w.id] = w);
  (floorSpec.walls_v || []).forEach(w => wallsV[w.id] = w);

  const opsByWall = {{}};
  Object.keys(wallsH).concat(Object.keys(wallsV)).forEach(k => opsByWall[k] = []);
  (floorSpec.doors || []).forEach(d => opsByWall[d.wall_id]?.push({{ p1: d.pos, p2: d.pos + d.width, z1: zFloor, z2: zFloor + (d.height || 2.10), isWin: !!d.sliding }}));
  (floorSpec.windows || []).forEach(w => opsByWall[w.wall_id]?.push({{ p1: w.pos, p2: w.pos + w.width, z1: zFloor + (w.sill || 0.9), z2: zFloor + (w.sill || 0.9) + (w.height || 1.2), isWin: true }}));
  (floorSpec.openings || []).forEach(o => opsByWall[o.wall_id]?.push({{ p1: o.pos, p2: o.pos + o.width, z1: zFloor, z2: zFloor + (o.height || 2.20) }}));

  Object.values(wallsH).forEach(wh => {{
    const isP = !!wh.is_perimeter;
    const zTop = isP ? 2.20 : zWallTop;
    const col = isP ? perimColor : wallColor;
    const ops = (opsByWall[wh.id] || []).sort((a,b) => a.p1 - b.p1);
    let curr = wh.x1;
    ops.forEach(op => {{
      if (op.p1 > curr + 0.01) addBox3D(curr, wh.y, zFloor, op.p1, wh.y + wh.t, zTop, col, parentGroup, true);
      if (op.z1 > zFloor + 0.01) addBox3D(op.p1, wh.y, zFloor, op.p2, wh.y + wh.t, op.z1, col, parentGroup, true);
      if (op.z2 < zTop - 0.01) addBox3D(op.p1, wh.y, op.z2, op.p2, wh.y + wh.t, zTop, col, parentGroup, true);
      if (op.isWin) addBox3D(op.p1, wh.y + 0.04, op.z1, op.p2, wh.y + wh.t - 0.04, op.z2, 0x88d4f2, parentGroup, false, 0.35);
      curr = op.p2;
    }});
    if (curr < wh.x2 - 0.01) addBox3D(curr, wh.y, zFloor, wh.x2, wh.y + wh.t, zTop, col, parentGroup, true);
  }});

  Object.values(wallsV).forEach(wv => {{
    const isP = !!wv.is_perimeter;
    const zTop = isP ? 2.20 : zWallTop;
    const col = isP ? perimColor : wallColor;
    const ops = (opsByWall[wv.id] || []).sort((a,b) => a.p1 - b.p1);
    let curr = wv.y1;
    ops.forEach(op => {{
      if (op.p1 > curr + 0.01) addBox3D(wv.x, curr, zFloor, wv.x + wv.t, op.p1, zTop, col, parentGroup, true);
      if (op.z1 > zFloor + 0.01) addBox3D(wv.x, op.p1, zFloor, wv.x + wv.t, op.p2, op.z1, col, parentGroup, true);
      if (op.z2 < zTop - 0.01) addBox3D(wv.x, op.p1, op.z2, wv.x + wv.t, op.p2, zTop, col, parentGroup, true);
      if (op.isWin) addBox3D(wv.x + 0.04, op.p1, op.z1, wv.x + wv.t - 0.04, op.p2, op.z2, 0x88d4f2, parentGroup, false, 0.35);
      curr = op.p2;
    }});
    if (curr < wv.y2 - 0.01) addBox3D(wv.x, curr, zFloor, wv.x + wv.t, wv.y2, zTop, col, parentGroup, true);
  }});

  // 3. Mobilia do pavimento
  (floorSpec.furniture || []).forEach(f => {{
    if (f.is_flat) return;
    addBox3D(f.x1, f.y1, zFloor, f.x2, f.y2, zFloor + (f.height || 0.75), 0x8c6239, parentGroup, true);
  }});
}}

// Constroi 1o Piso (Terreo)
buildFloorWallsAndRooms(SPEC, 0.06, 2.96, scene, false);

// Constroi Pavimentos Superiores (2o, 3o+ pisos) — essenciais para sombras reais de sobrados!
const upperFloorsGroup = new THREE.Group();
scene.add(upperFloorsGroup);
UPPER_FLOORS.forEach(uf => {{
  buildFloorWallsAndRooms(uf.spec, uf.z_floor, uf.z_top, upperFloorsGroup, true);
}});
function toggleUpperFloors(visible) {{
  upperFloorsGroup.visible = visible;
}}

(SPEC.garden || []).forEach(g => {{
  if (g.type === 'pool' || g.type === 'ofuro') {{
    addBox3D(g.x1, g.y1, 0.02, g.x2, g.y2, 0.12, 0x26c6da, scene, false);
  }} else if (g.type === 'deck') {{
    addBox3D(g.x1, g.y1, 0.02, g.x2, g.y2, 0.08, 0x9c6434, scene, false);
  }} else if (g.type === 'pergola') {{
    addBox3D(g.x1, g.y1, 2.65, g.x2, g.y2, 2.80, 0x6b4222, scene, true);
  }} else if (g.type === 'tree') {{
    const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.15, 2.0, 12), new THREE.MeshStandardMaterial({{color: 0x5c3a1e}}));
    trunk.position.copy(to3D(g.cx, g.cy, 1.0));
    trunk.castShadow = true;
    scene.add(trunk);
    const canopy = new THREE.Mesh(new THREE.SphereGeometry(g.r || 0.6, 16, 14), new THREE.MeshStandardMaterial({{color: 0x2e6f28}}));
    canopy.position.copy(to3D(g.cx, g.cy, 2.4));
    canopy.castShadow = true;
    scene.add(canopy);
  }}
}});

const roofGroup = new THREE.Group();
scene.add(roofGroup);
const topFloorObj = UPPER_FLOORS.length > 0 ? UPPER_FLOORS[UPPER_FLOORS.length - 1] : null;
const roofSpec = topFloorObj ? topFloorObj.spec : SPEC;
const roofZ = topFloorObj ? topFloorObj.z_top : 2.96;
if (topFloorObj && roofSpec.house_bounds) {{
  const rhb = roofSpec.house_bounds;
  // Laje de cobertura + platibanda perimetral no topo do ultimo pavimento
  addBox3D(rhb.x_min - 0.05, rhb.y_min - 0.05, roofZ, rhb.x_max + 0.05, rhb.y_max + 0.05, roofZ + 0.16, 0xe2ded6, roofGroup, true);
  const platTop = roofZ + 0.89;
  addBox3D(rhb.x_min - 0.05, rhb.y_min - 0.05, roofZ, rhb.x_max + 0.05, rhb.y_min + 0.15, platTop, wallColor, roofGroup, true);
  addBox3D(rhb.x_min - 0.05, rhb.y_max - 0.15, roofZ, rhb.x_max + 0.05, rhb.y_max + 0.05, platTop - 0.12, wallColor, roofGroup, true);
  addBox3D(rhb.x_min - 0.05, rhb.y_min + 0.15, roofZ, rhb.x_min + 0.15, rhb.y_max - 0.15, platTop - 0.08, wallColor, roofGroup, true);
  addBox3D(rhb.x_max - 0.15, rhb.y_min + 0.15, roofZ, rhb.x_max + 0.05, rhb.y_max - 0.15, platTop - 0.08, wallColor, roofGroup, true);
  // Laje da garagem do terreo (se houver garagem a frente do 2o piso)
  const garRm = (SPEC.rooms || []).find(r => r.id === 'garagem');
  if (garRm) {{
    addBox3D(garRm.x1, garRm.y1, 2.96, 8.50, Math.max(garRm.y2, rhb.y_min), 3.14, 0xd8d5ce, upperFloorsGroup, true);
  }}
}} else {{
  (SPEC.rooms || []).forEach(rm => {{
    if (rm.is_indoor !== false) {{
      addBox3D(rm.x1 - 0.15, rm.y1 - 0.15, roofZ, rm.x2 + 0.15, rm.y2 + 0.15, roofZ + 0.14, 0xe8e3d9, roofGroup, true);
    }}
  }});
}}
if (SPEC.water_tank) {{
  const wt = SPEC.water_tank;
  const enc = wt.enclosure;
  if (enc) addBox3D(enc.x1, enc.y1, enc.z1, enc.x2, enc.y2, enc.z2, wallColor, roofGroup, true);
  const cyl = new THREE.Mesh(
    new THREE.CylinderGeometry(wt.radius * 0.92, wt.radius * 0.82, wt.height, 24),
    new THREE.MeshStandardMaterial({{ color: 0x0284c7, roughness: 0.3 }})
  );
  cyl.position.copy(to3D(wt.cx, wt.cy, wt.base_z + wt.height * 0.5));
  cyl.castShadow = true;
  roofGroup.add(cyl);
}}
if (SPEC.sustainability && SPEC.sustainability.solar_pv) {{
  const ab = SPEC.sustainability.solar_pv.array_bounds;
  addBox3D(ab.x1, ab.y1, ab.z, ab.x2, ab.y2, ab.z + 0.08, 0x1e3a8a, roofGroup, true);
}}

function toggleRoof(visible) {{
  roofGroup.visible = visible;
}}

const sunOrb = new THREE.Mesh(new THREE.SphereGeometry(0.95, 24, 24), new THREE.MeshBasicMaterial({{ color: 0xffdd55 }}));
const moonOrb = new THREE.Mesh(new THREE.SphereGeometry(0.70, 24, 24), new THREE.MeshBasicMaterial({{ color: 0xcbd5e1 }}));
scene.add(sunOrb);
scene.add(moonOrb);

const dirLight = new THREE.DirectionalLight(0xfff6e5, 1.35);
dirLight.castShadow = true;
dirLight.shadow.mapSize.width = 2048;
dirLight.shadow.mapSize.height = 2048;
dirLight.shadow.camera.near = 1;
dirLight.shadow.camera.far = 90;
const dCam = Math.max(lotW, lotL) * 0.95;
dirLight.shadow.camera.left = -dCam;
dirLight.shadow.camera.right = dCam;
dirLight.shadow.camera.top = dCam;
dirLight.shadow.camera.bottom = -dCam;
dirLight.target.position.set(lotW * 0.5, 0, lotL * 0.5);
scene.add(dirLight);
scene.add(dirLight.target);

const hemiLight = new THREE.HemisphereLight(0xdbeafe, 0x3b692f, 0.55);
scene.add(hemiLight);

const nightLights = [];
(SPEC.rooms || []).forEach(rm => {{
  if (rm.is_indoor !== false) {{
    const pl = new THREE.PointLight(0xffb76b, 0.0, 6.5);
    pl.position.copy(to3D((rm.x1+rm.x2)*0.5, (rm.y1+rm.y2)*0.5, 2.5));
    scene.add(pl);
    nightLights.push(pl);
  }}
}});
UPPER_FLOORS.forEach(uf => {{
  (uf.spec.rooms || []).forEach(rm => {{
    if (rm.is_indoor !== false) {{
      const pl = new THREE.PointLight(0xffb76b, 0.0, 6.5);
      pl.position.copy(to3D((rm.x1+rm.x2)*0.5, (rm.y1+rm.y2)*0.5, uf.z_floor + 2.4));
      upperFloorsGroup.add(pl);
      nightLights.push(pl);
    }}
  }});
}});

let currentSeasonIdx = 0;
let currentHour = 10.0;
let isPlaying = true;
let cycleAllSeasons = false;

function computeAstroPos(declDeg, hourSolar) {{
  const lat = LAT_DEG * Math.PI / 180.0;
  const decl = declDeg * Math.PI / 180.0;
  const H = ((hourSolar - 12.0) * 15.0) * Math.PI / 180.0;
  const sinAlt = Math.max(-1, Math.min(1, Math.sin(lat)*Math.sin(decl) + Math.cos(lat)*Math.cos(decl)*Math.cos(H)));
  const alt = Math.asin(sinAlt);
  const vEast = -Math.cos(decl) * Math.sin(H);
  const vNorth = Math.sin(decl)*Math.cos(lat) - Math.cos(decl)*Math.sin(lat)*Math.cos(H);
  const azTrue = (Math.atan2(vEast, vNorth) * 180.0 / Math.PI + 360.0) % 360.0;
  const azPlan = (azTrue - NORTH_ANGLE_DEG + 360.0) % 360.0;
  const azRad = azPlan * Math.PI / 180.0;
  return {{
    altDeg: alt * 180.0 / Math.PI,
    azPlanDeg: azPlan,
    dx: Math.sin(azRad) * Math.cos(alt),
    dy: Math.cos(azRad) * Math.cos(alt),
    dz: Math.sin(alt)
  }};
}}

function updateAstronomy() {{
  const s = SEASONS[currentSeasonIdx];
  const sunP = computeAstroPos(s.decl_sun, currentHour);
  const moonHour = (currentHour + 12.0) % 24.0;
  const moonP = computeAstroPos(s.decl_moon, moonHour);

  const orbitR = Math.max(lotW, lotL) * 1.15;
  const cx = lotW * 0.5;
  const cy = lotL * 0.5;

  sunOrb.position.copy(to3D(cx + sunP.dx * orbitR, cy + sunP.dy * orbitR, sunP.dz * orbitR));
  moonOrb.position.copy(to3D(cx + moonP.dx * orbitR, cy + moonP.dy * orbitR, moonP.dz * orbitR));
  sunOrb.visible = sunP.altDeg > -2;
  moonOrb.visible = moonP.altDeg > -2;

  const hInt = Math.floor(currentHour);
  const mInt = Math.floor((currentHour - hInt) * 60);
  const hStr = String(hInt).padStart(2, '0') + ':' + String(mInt).padStart(2, '0') + 'h';

  if (sunP.altDeg > 2.0) {{
    dirLight.position.copy(sunOrb.position);
    const isGolden = sunP.altDeg < 22.0;
    dirLight.color.setHex(isGolden ? 0xffaa55 : 0xfff7e8);
    dirLight.intensity = isGolden ? 1.05 : 1.40;
    hemiLight.intensity = 0.58;
    scene.background.setHex(isGolden ? 0xd99b66 : 0x7ec0ee);
    nightLights.forEach(l => l.intensity = 0.0);

    document.getElementById('body-active').innerHTML = `☀️ Sol (${{s.name.split(' ')[0]}})`;
    document.getElementById('alt-az-txt').textContent = `Altitude Solar: ${{sunP.altDeg.toFixed(1)}}° | Azimute: ${{sunP.azPlanDeg.toFixed(1)}}°`;
    const face = sunP.azPlanDeg < 45 || sunP.azPlanDeg > 315 ? 'Fachada Norte (Fundos/Lazer)' :
                 (sunP.azPlanDeg < 135 ? 'Fachada Leste (Sol da Manhã)' :
                 (sunP.azPlanDeg < 225 ? 'Fachada Sul (Frontal)' : 'Fachada Oeste (Sol da Tarde)'));
    document.getElementById('facade-insolation').textContent = `Incidência direta principal: ${{face}}`;
    document.getElementById('clock-txt').textContent = `${{hStr}} (Dia)`;
  }} else {{
    const activeMoonPos = moonP.altDeg > 2 ? moonOrb.position : to3D(cx - 8, cy - 8, 14);
    dirLight.position.copy(activeMoonPos);
    dirLight.color.setHex(0x7aa2f7);
    dirLight.intensity = 0.42;
    hemiLight.intensity = 0.16;
    scene.background.setHex(0x0b1220);
    nightLights.forEach(l => l.intensity = 0.85);

    document.getElementById('body-active').innerHTML = `🌙 Lua Cheia (${{s.name.split(' ')[0]}})`;
    document.getElementById('alt-az-txt').textContent = `Altitude Lunar: ${{Math.max(5, moonP.altDeg).toFixed(1)}}° | Azimute Lunar: ${{moonP.azPlanDeg.toFixed(1)}}°`;
    document.getElementById('facade-insolation').textContent = `Iluminação noturna ativa + Luar projetando sombras suaves`;
    document.getElementById('clock-txt').textContent = `${{hStr}} (Noite)`;
  }}
}}

function setSeason(idx, btn) {{
  currentSeasonIdx = idx;
  document.querySelectorAll('.season-btn').forEach((b, i) => {{
    if (i < 4) b.classList.toggle('active', i === idx);
  }});
  updateAstronomy();
}}

function toggleCycle4Seasons(btn) {{
  cycleAllSeasons = !cycleAllSeasons;
  btn.classList.toggle('active', cycleAllSeasons);
  if (cycleAllSeasons && !isPlaying) togglePlay();
}}

function togglePlay() {{
  isPlaying = !isPlaying;
  document.getElementById('play-btn').textContent = isPlaying ? '⏸ Pausar' : '▶ Animar Sol/Lua';
}}

function onSlider(val) {{
  currentHour = parseFloat(val);
  updateAstronomy();
}}

function animate() {{
  requestAnimationFrame(animate);
  if (isPlaying) {{
    currentHour += 0.035;
    if (currentHour >= 24.0) {{
      currentHour = 0.0;
      if (cycleAllSeasons) {{
        const nextIdx = (currentSeasonIdx + 1) % 4;
        setSeason(nextIdx, document.querySelectorAll('.season-btn')[nextIdx]);
      }}
    }}
    document.getElementById('hour-slider').value = currentHour;
    updateAstronomy();
  }}
  controls.update();
  renderer.render(scene, camera);
}}

window.addEventListener('resize', () => {{
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}});

updateAstronomy();
animate();
</script>
</body>
</html>"""
    os.makedirs(os.path.dirname(os.path.abspath(out_html)), exist_ok=True)
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html)


def generate_markdown_report(spec, out_md, lat_deg, lon_deg, north_angle_deg, four_pts, upper_floors=None):
    upper_floors = upper_floors or []
    num_floors = 1 + len(upper_floors)
    total_h = compute_building_height(spec, upper_floors)
    pav_desc = f"{num_floors} pavimentos (altura total simulada: `{total_h:.2f} m`)" if num_floors > 1 else f"1 pavimento térreo (altura simulada: `{total_h:.2f} m`)"
    lines = [
        f"# ☀️🌙 Relatório de Posição do Sol, da Lua e Sombreamento nas 4 Estações",
        f"**Projeto**: `{spec.get('project_name')}`",
        f"**Volumetria Simulada**: {pav_desc}",
        f"**Coordenadas dos 4 Vértices do Terreno**: `{four_pts}`",
        f"**Latitude / Longitude de Referência**: `{lat_deg:.5f}°, {lon_deg:.5f}°`  |  **Desvio do Norte na Planta**: `{north_angle_deg:+.1f}°`",
        "",
        "---",
        "",
        "## 1. Efemérides Solares e Lunares por Estação do Ano",
        "",
        f"| Estação | Altitude Solar 09h | Altitude Solar 12h (Culminação) | Altitude Solar 16h | Sombra por 1m (12h) | Sombra Real da Casa (`H={total_h:.2f}m`, 12h) | Altitude Lunar Máx. |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for s in SEASONS:
        p9 = solar_position(lat_deg, s["decl_sun"], 9.0, north_angle_deg)
        p12 = solar_position(lat_deg, s["decl_sun"], 12.0, north_angle_deg)
        p16 = solar_position(lat_deg, s["decl_sun"], 16.0, north_angle_deg)
        pm = solar_position(lat_deg, s["decl_moon"], 12.0, north_angle_deg)
        sh_len = math.hypot(*p12["shadow_per_m"])
        sh_real = sh_len * total_h
        lines.append(
            f"| **{s['name']}** | `{p9['alt_deg']:.1f}°` (Az `{p9['az_plan_deg']:.0f}°`) | **`{p12['alt_deg']:.1f}°`** (Az `{p12['az_plan_deg']:.0f}°`) | `{p16['alt_deg']:.1f}°` (Az `{p16['az_plan_deg']:.0f}°`) | `{sh_len:.2f} m` | **`{sh_real:.2f} m`** | `{pm['alt_deg']:.1f}°` |"
        )

    lines.extend([
        "",
        "## 2. Diagnóstico Bioclimático de Sol e Sombra na Casa",
        "- **Verão (21/Dez)**: O Sol passa próximo ao zênite ao meio-dia, gerando sombras curtas e máxima insolação na área de piscina/ofurô e nos painéis solares fotovoltaicos. Beirais e marquises de `0.45 m a 0.60 m` protegem as janelas altas do calor excessivo.",
        "- **Outono (20/Mar) e Primavera (22/Set)**: Nascer do sol exatamente a Leste e pôr do sol a Oeste, iluminando de forma equilibrada os dormitórios pela manhã e aquecendo a área externa à tarde.",
        "- **Inverno (21/Jun)**: O Sol percorre um arco mais inclinado ao Norte, projetando sombras mais longas para o Sul e permitindo que os raios solares entrem profundamente pelas aberturas Norte para aquecer passivamente a residência.",
        "- **Ciclo Lunar (Lua Cheia nas 4 Estações)**: No inverno a Lua Cheia atinge sua maior altitude no céu noturno do Hemisfério Sul, iluminando o jardim, deck e área relaxante com sombras suaves prateadas.",
    ])

    if num_floors > 1:
        lines.extend([
            "",
            f"## 3. Impacto Específico da Volumetria Multi-Pavimento ({num_floors} Pavimentos — H = {total_h:.2f} m)",
            f"- **Alcance de Sombra Ampliado**: Por possuir **{num_floors} pavimentos (`H = {total_h:.2f} m`)**, a projeção de sombra sobre os recuos laterais, garagem e jardim é aproximadamente **`{total_h/3.20:.1f}x` maior** do que em uma casa térrea equivalente — efeito especialmente crítico no **Inverno** e nos horários de sol baixo (09h e 16h).",
            "- **Auto-Sombreamento entre Pavimentos**: A laje do pavimento superior e eventual varanda em balanço atuam como marquise permanente sobre as esquadrias do térreo, reduzindo carga térmica no verão.",
            "- **Insolação dos Dormitórios Superiores**: Os ambientes do pavimento superior recebem insolação direta livre acima do nível dos muros de divisa (`2,20 m`), beneficiando-se de ventilação cruzada e iluminação natural plena.",
        ])

    os.makedirs(os.path.dirname(os.path.abspath(out_md)), exist_ok=True)
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = sys.argv[1:]
    if len(args) < 2:
        print("Uso: python generate_sun_moon_4seasons.py <project_spec.json> <out_dir> [--coords 'x1,y1;x2,y2;x3,y3;x4,y4']")
        sys.exit(1)

    spec_path = os.path.abspath(args[0])
    out_dir = os.path.abspath(args[1])
    os.makedirs(out_dir, exist_ok=True)

    coords_str = None
    override_lat = None
    override_north = None
    override_lon = None
    for i, f in enumerate(flags):
        if f == "--coords" and i + 1 < len(flags):
            coords_str = flags[i + 1]
        elif f == "--lat" and i + 1 < len(flags):
            override_lat = float(flags[i + 1])
        elif f == "--north-angle" and i + 1 < len(flags):
            override_north = float(flags[i + 1])
        elif f == "--lon" and i + 1 < len(flags):
            override_lon = float(flags[i + 1])

    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    four_pts, lat_deg, lon_deg, north_angle_deg = parse_four_points(coords_str, spec)
    if override_lat is not None:
        lat_deg = override_lat
    if override_north is not None:
        north_angle_deg = override_north
    if override_lon is not None:
        lon_deg = override_lon

    spec["site_coordinates"] = {
        "points": [list(p) for p in four_pts],
        "latitude": lat_deg,
        "longitude": lon_deg,
        "north_angle_deg": north_angle_deg,
    }
    with open(spec_path, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2, ensure_ascii=False)

    out_png = os.path.join(out_dir, "06_SOL_estudo_solar_lunar_4_estacoes.png")
    out_html = os.path.join(out_dir, "06_SOL_simulador_solar_lunar_3d.html")
    out_md = os.path.join(out_dir, "06_SOL_relatorio_insolacao_4_estacoes.md")

    upper_floors = load_upper_floors(spec_path, spec)
    num_floors = 1 + len(upper_floors)
    total_h = compute_building_height(spec, upper_floors)

    generate_four_seasons_chart(spec, out_png, lat_deg, lon_deg, north_angle_deg, four_pts, upper_floors=upper_floors)
    generate_interactive_3d_html(spec, out_html, lat_deg, lon_deg, north_angle_deg, four_pts, upper_floors=upper_floors)
    generate_markdown_report(spec, out_md, lat_deg, lon_deg, north_angle_deg, four_pts, upper_floors=upper_floors)

    print("=" * 72)
    print(f"ESTUDO SOLAR E LUNAR DAS 4 ESTAÇÕES CONCLUÍDO: {spec.get('project_name')}")
    print("=" * 72)
    print(f"- Volumetria: {num_floors} Pavimento(s) | Altura Total Simulada: {total_h:.2f} m")
    print(f"- 4 Vértices do Terreno: {four_pts}")
    print(f"- Latitude: {lat_deg:.4f}° | Longitude: {lon_deg:.4f}° | Norte na Planta: {north_angle_deg:+.1f}°")
    print(f"[OK] Carta Solar + Mapas de Sombra 4 Estações (PNG): {out_png}")
    print(f"[OK] Simulador 3D Interativo Sol & Lua 24h (HTML/Three.js): {out_html}")
    print(f"[OK] Relatório Técnico de Insolação (MD): {out_md}")


if __name__ == "__main__":
    main()
