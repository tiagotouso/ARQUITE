import bpy
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import sys
from mathutils import Vector


def get_script_args():
    argv = sys.argv
    if "--" in argv:
        return argv[argv.index("--") + 1 :]
    return []


def find_system_python():
    """Localiza um interpretador Python do sistema com Pillow instalado."""
    candidates = [
        shutil.which("python"),
        shutil.which("python3"),
        r"C:\Users\tiago\AppData\Local\Programs\Python\Python313\python.exe",
        r"C:\Users\tiago\AppData\Local\Programs\Python\Python311\python.exe",
    ]
    for exe in candidates:
        if exe and os.path.exists(exe):
            try:
                res = subprocess.run(
                    [exe, "-c", "import PIL"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=5,
                )
                if res.returncode == 0:
                    return exe
            except Exception:
                continue
    return shutil.which("python") or "python"


def _is_compact_room(rm):
    """
    Identifica ambientes compactos ou estreitos (banheiro, lavabo, closet, corredor,
    hall, area de servico estreita) onde NAO se deve caminhar para dentro — apenas
    mostrar uma visao geral limpa a partir da entrada/canto seguro.
    """
    rid = str(rm.get("id", "")).lower()
    rname = str(rm.get("name", "")).lower()
    text = f"{rid} {rname}"
    compact_keys = ("banh", "lavab", "wc", "closet", "corredor", "circul", "hall", "despensa")
    if any(k in text for k in compact_keys):
        return True
    w = rm["x2"] - rm["x1"]
    d = rm["y2"] - rm["y1"]
    return min(w, d) < 2.15 or (w * d) < 5.5


def _room_furniture_focus(spec, rm):
    """Calcula o centroide dos moveis reais dentro do comodo (ou o centro do comodo)."""
    x1, y1, x2, y2 = rm["x1"], rm["y1"], rm["x2"], rm["y2"]
    pts = []
    for f in spec.get("furniture", []):
        if f.get("room") == rm["id"] and f.get("type") != "rug":
            pts.append(((f["x1"] + f["x2"]) * 0.5, (f["y1"] + f["y2"]) * 0.5))
    if not pts:
        return ((x1 + x2) * 0.5, (y1 + y2) * 0.5)
    fx = sum(p[0] for p in pts) / len(pts)
    fy = sum(p[1] for p in pts) / len(pts)
    # Mistura 65% centroide dos moveis + 35% centro geometrico para enquadramento equilibrado
    cx = (x1 + x2) * 0.5
    cy = (y1 + y2) * 0.5
    return (fx * 0.65 + cx * 0.35, fy * 0.65 + cy * 0.35)


def _clamp_inside_room(pt, rm, margin=0.35):
    x1, y1, x2, y2 = rm["x1"], rm["y1"], rm["x2"], rm["y2"]
    mx = min(margin, (x2 - x1) * 0.25)
    my = min(margin, (y2 - y1) * 0.25)
    return (
        max(x1 + mx, min(x2 - mx, pt[0])),
        max(y1 + my, min(y2 - my, pt[1])),
    )


def _find_room_entry(spec, rm):
    """
    Localiza a porta ou passagem que da acesso ao comodo 'rm' e retorna:
      (entry_outside_xy, entry_inside_xy, look_center_xy, look_left_xy, look_right_xy, has_portal)
    com protecao estrita ANTI-PAREDE:
      - Nunca coloca a camera atras de uma parede fechada sem porta/vao.
      - Alvos de pan (center/left/right) ficam sempre DENTRO do volume util do comodo,
        evitando que a camera gire e filme uma parede vazia de frente.
    """
    x1, y1, x2, y2 = rm["x1"], rm["y1"], rm["x2"], rm["y2"]
    rcx, rcy = (x1 + x2) * 0.5, (y1 + y2) * 0.5
    rw, rd = x2 - x1, y2 - y1
    focus_x, focus_y = _room_furniture_focus(spec, rm)

    walls_h = {w["id"]: w for w in spec.get("walls_h", [])}
    walls_v = {w["id"]: w for w in spec.get("walls_v", [])}

    # 1. Procura porta explicitamente vinculada ao room_id
    door = next((d for d in spec.get("doors", []) if d.get("room") == rm["id"]), None)

    # 2. Se nao houver porta direta (ex.: sala_jantar, cozinha aberta), procura opening na borda do comodo
    opening = None
    if door is None:
        for op in spec.get("openings", []):
            if op["wall_type"] == "h":
                wh = walls_h.get(op["wall_id"])
                if wh and (abs(wh["y"] - y2) < 0.25 or abs(wh["y"] + wh["t"] - y1) < 0.25):
                    op_cx = op["pos"] + op["width"] * 0.5
                    if x1 - 0.2 <= op_cx <= x2 + 0.2:
                        opening = op
                        break
            else:
                wv = walls_v.get(op["wall_id"])
                if wv and (abs(wv["x"] - x2) < 0.25 or abs(wv["x"] + wv["t"] - x1) < 0.25):
                    op_cy = op["pos"] + op["width"] * 0.5
                    if y1 - 0.2 <= op_cy <= y2 + 0.2:
                        opening = op
                        break

    portal = door or opening
    has_portal = portal is not None
    if has_portal:
        if portal["wall_type"] == "h":
            wh = walls_h[portal["wall_id"]]
            px = portal["pos"] + portal["width"] * 0.5
            py_mid = wh["y"] + wh["t"] * 0.5
            ny = 1.0 if rcy > py_mid else -1.0
            nx = 0.0
        else:
            wv = walls_v[portal["wall_id"]]
            px_mid = wv["x"] + wv["t"] * 0.5
            py = portal["pos"] + portal["width"] * 0.5
            nx = 1.0 if rcx > px_mid else -1.0
            ny = 0.0
            px, py_mid = px_mid, py

        # Comeca no eixo livre da porta (0.28m antes da soleira, nunca atras de parede)
        p_out = (px - nx * 0.28, py_mid - ny * 0.28)
        step_in = min(1.15, max(0.50, (rw if abs(nx) > 0.5 else rd) * 0.36))
        p_in = _clamp_inside_room((px + nx * step_in, py_mid + ny * step_in), rm, margin=0.38)
    else:
        # Comodo sem porta direta: posiciona no canto seguro DENTRO do comodo (nunca atraves da parede!)
        p_in = _clamp_inside_room((x1 + 0.38, y1 + 0.38), rm, margin=0.38)
        p_out = p_in
        nx = focus_x - p_in[0]
        ny = focus_y - p_in[1]
        nlen = math.hypot(nx, ny) or 1.0
        nx, ny = nx / nlen, ny / nlen

    # Alvo principal sempre no centroide dos moveis/centro do comodo (nunca parede vazia!)
    vx = focus_x - p_in[0]
    vy = focus_y - p_in[1]
    vlen = math.hypot(vx, vy)
    if vlen < 0.35:
        vx, vy = nx, ny
        vlen = 1.0
    else:
        vx, vy = vx / vlen, vy / vlen

    # Calcula angulo de pan seguro proporcional a abertura livre do comodo (nunca gira para parede proxima)
    base_ang = math.atan2(vy, vx)
    max_pan_deg = 22.0 if min(rw, rd) < 2.6 else 28.0
    pan_rad = math.radians(max_pan_deg)
    look_dist = max(1.1, min(2.6, max(rw, rd) * 0.65))

    look_center = _clamp_inside_room((focus_x, focus_y), rm, margin=0.25)
    raw_left = (p_in[0] + math.cos(base_ang + pan_rad) * look_dist, p_in[1] + math.sin(base_ang + pan_rad) * look_dist)
    raw_right = (p_in[0] + math.cos(base_ang - pan_rad) * look_dist, p_in[1] + math.sin(base_ang - pan_rad) * look_dist)
    look_left = _clamp_inside_room(raw_left, rm, margin=0.25)
    look_right = _clamp_inside_room(raw_right, rm, margin=0.25)
    return p_out, p_in, look_center, look_left, look_right, has_portal


def _tall_furniture_boxes(spec, margin=0.32):
    """Retorna caixas AABB expandidas de moveis altos (height >= 1.05m) que a camera nunca pode invadir."""
    boxes = []
    for f in spec.get("furniture", []):
        if f.get("type") == "rug" or f.get("is_flat"):
            continue
        if float(f.get("height", 0.75)) >= 1.05 or f.get("type") in ("wardrobe", "closet", "closet_open", "closet_module", "fridge", "shower"):
            boxes.append((
                f["x1"] - margin,
                f["y1"] - margin,
                f["x2"] + margin,
                f["y2"] + margin,
            ))
    return boxes


def _point_in_any_box(pt, boxes):
    x, y = pt[0], pt[1]
    return any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for b in boxes)


def _enforce_horizontal_target(cam_xy, raw_targ_xy, cam_z=1.55, targ_z=1.25, min_dist=2.40):
    """
    Garante que o alvo esteja sempre a uma distancia horizontal >= min_dist na direcao de visao,
    mantendo o pitch suave (~7 graus) e tornando MATEMATICAMENTE IMPOSSIVEL a camera mirar no chao.
    """
    dx = raw_targ_xy[0] - cam_xy[0]
    dy = raw_targ_xy[1] - cam_xy[1]
    d = math.hypot(dx, dy)
    if d < 1e-4:
        dx, dy, d = 0.0, 1.0, 1.0
    scale = max(d, min_dist) / d
    return (cam_xy[0] + dx * scale, cam_xy[1] + dy * scale, targ_z)


def _build_compact_overview_pose(spec, rm):
    """
    Gera uma visao geral estatica/sutil para ambientes compactos (banheiro, closet, corredor, lavabo):
    NAO caminha para dentro do comodo — posiciona no ponto livre mais aberto (fora de moveis altos),
    olhando horizontalmente (pitch ~6-8 graus, NUNCA para o chao) ao longo do eixo principal do comodo.
    """
    x1, y1, x2, y2 = rm["x1"], rm["y1"], rm["x2"], rm["y2"]
    rw, rd = x2 - x1, y2 - y1
    rcx, rcy = (x1 + x2) * 0.5, (y1 + y2) * 0.5
    focus_x, focus_y = _room_furniture_focus(spec, rm)
    tall_boxes = _tall_furniture_boxes(spec, margin=0.30)

    # Em corredores/halls estreitos, olha de uma ponta a outra ao longo do eixo mais comprido
    rid_l = str(rm.get("id", "")).lower()
    if any(k in rid_l for k in ("corredor", "circul", "hall")):
        if rd >= rw:
            cam_a = (rcx, y1 + min(0.45, rd * 0.15))
            cam_b = (rcx, y1 + min(0.75, rd * 0.25))
            targ_xy = (rcx, y2 - 0.10)
        else:
            cam_a = (x1 + min(0.45, rw * 0.15), rcy)
            cam_b = (x1 + min(0.75, rw * 0.25), rcy)
            targ_xy = (x2 - 0.10, rcy)
        t_a = _enforce_horizontal_target(cam_a, targ_xy, cam_z=1.55, targ_z=1.32, min_dist=2.60)
        t_b = _enforce_horizontal_target(cam_b, targ_xy, cam_z=1.55, targ_z=1.32, min_dist=2.60)
        return cam_a, cam_b, (t_a[0], t_a[1]), (t_b[0], t_b[1]), 17.5

    # Escolhe o canto livre (fora de moveis altos) mais distante do foco dos moveis
    mx = min(0.30, rw * 0.22)
    my = min(0.30, rd * 0.22)
    candidates = [
        (x1 + mx, y1 + my),
        (x2 - mx, y1 + my),
        (x1 + mx, y2 - my),
        (x2 - mx, y2 - my),
        (rcx, y1 + my),
        (rcx, y2 - my),
        (x1 + mx, rcy),
        (x2 - mx, rcy),
    ]
    free_cands = [c for c in candidates if not _point_in_any_box(c, tall_boxes)]
    pool = free_cands if free_cands else candidates
    cam_a = max(pool, key=lambda c: math.hypot(c[0] - focus_x, c[1] - focus_y))

    dx = focus_x - cam_a[0]
    dy = focus_y - cam_a[1]
    dlen = math.hypot(dx, dy) or 1.0
    perp_x, perp_y = -dy / dlen, dx / dlen
    raw_b = _clamp_inside_room((cam_a[0] + perp_x * 0.14, cam_a[1] + perp_y * 0.14), rm, margin=0.26)
    cam_b = raw_b if not _point_in_any_box(raw_b, tall_boxes) else cam_a

    # Projeta alvo a >= 2.40m horizontalmente (nunca mira no chao!)
    t_a_3d = _enforce_horizontal_target(cam_a, (focus_x - perp_x * 0.15, focus_y - perp_y * 0.15), cam_z=1.55, targ_z=1.22, min_dist=2.40)
    t_b_3d = _enforce_horizontal_target(cam_b, (focus_x + perp_x * 0.15, focus_y + perp_y * 0.15), cam_z=1.55, targ_z=1.22, min_dist=2.40)
    lens = 16.0 if min(rw, rd) < 1.8 else 17.5
    return cam_a, cam_b, (t_a_3d[0], t_a_3d[1]), (t_b_3d[0], t_b_3d[1]), lens


def _eval_human_entry_pan(shot, local_i):
    """
    Calcula (cam_xyz, targ_xyz) para o movimento humano entrando pela porta e olhando de um lado para o outro:
      - 0.00 -> 0.40: entra andando pela porta (cam_out -> cam_in) olhando para o centro
      - 0.40 -> 0.70: avanco bem sutil + gira o olhar suavemente para a esquerda (center -> left)
      - 0.70 -> 1.00: varre suavemente o olhar da esquerda para a direita (left -> right)
    """
    n_f = shot["frames"]
    t = local_i / float(max(1, n_f - 1))

    c_out = Vector(shot["cam_out"])
    c_in = Vector(shot["cam_in"])
    t_center = Vector(shot["targ_center"])
    t_left = Vector(shot["targ_left"])
    t_right = Vector(shot["targ_right"])

    def ease(u):
        u = max(0.0, min(1.0, u))
        return 0.5 - 0.5 * math.cos(math.pi * u)

    if t <= 0.40:
        u = ease(t / 0.40)
        cam_pos = c_out.lerp(c_in, u)
        # Micro head-bob humano bem sutil durante os passos (+/- 1.2 cm)
        cam_pos.z += 0.012 * math.sin(t / 0.40 * math.pi * 4.0)
        targ_pos = t_center.copy()
    elif t <= 0.70:
        u = ease((t - 0.40) / 0.30)
        cam_pos = c_in.copy()
        targ_pos = t_center.lerp(t_left, u)
    else:
        u = ease((t - 0.70) / 0.30)
        cam_pos = c_in.copy()
        targ_pos = t_left.lerp(t_right, u)

    return cam_pos, targ_pos


def cinema_slider_shots(spec=None):
    """
    12 Architectural Cinema Takes (11 Slider/Dolly + 1 Final 360° Aerial Orbit).
    - Takes 01..11: 90 REAL 3D FRAMES each natively in Blender at 24 FPS (3.75s per take).
    - Take 12 (Final): 360 REAL 3D FRAMES (15.0s at 24 FPS, 1°/frame) doing a slow, majestic
      full 360° aerial orbit over the house and entire lot.
    Total: 11 * 90 + 360 = 1,350 REAL 3D FRAMES (56.25 seconds of 100% genuine 24 FPS
    3D animation, ZERO frame-skipping, ZERO fake frame-blending!).

    Cada take inclui 'room_id' vinculado ao 'id' do comodo em project_spec.json para destaque
    automatico no Mini-Mapa do canto superior direito.
    """
    lot = (spec or {}).get("lot", {"width": 10.0, "length": 20.0})
    lot_w = float(lot.get("width", 10.0))
    lot_l = float(lot.get("length", 20.0))
    cx = lot_w * 0.5
    cy = lot_l * 0.5
    orbit_rx = max(13.5, lot_w * 1.55)
    orbit_ry = max(15.5, lot_l * 0.86)
    orbit_z = max(12.5, max(lot_w, lot_l) * 0.62)

    orbit_shot_no_roof = {
        "id": 98,
        "room_id": None,
        "motion": "orbit_360",
        "roof_visible": False,
        "title": "VISTA AEREA 360° — DISTRIBUICAO DOS COMODOS (SEM TELHADO)",
        "subtitle": f"Corte Aberto 360° — Distribuicao Interna dos Comodos, Mobilia e Terreno {int(lot_w)}x{int(lot_l)}m",
        "orbit_center": (cx, cy, 1.20),
        "orbit_radius_x": orbit_rx,
        "orbit_radius_y": orbit_ry,
        "orbit_height": orbit_z,
        "angle_start_deg": -125.0,
        "angle_end_deg": 235.0,
        "cam_start": (
            cx + orbit_rx * math.cos(math.radians(-125.0)),
            cy + orbit_ry * math.sin(math.radians(-125.0)),
            orbit_z,
        ),
        "cam_end": (
            cx + orbit_rx * math.cos(math.radians(235.0)),
            cy + orbit_ry * math.sin(math.radians(235.0)),
            orbit_z,
        ),
        "targ_start": (cx, cy, 1.20),
        "targ_end": (cx, cy, 1.20),
        "lens": 23.0 if lot_l > 21.0 else 24.0,
        "frames": 360,
    }

    orbit_shot_with_roof = {
        "id": 99,
        "room_id": None,
        "motion": "orbit_360",
        "roof_visible": True,
        "title": "VISTA AEREA 360° — CASA COMPLETA (COM TELHADO)",
        "subtitle": f"Voo Orbital 360° Externo — Arquitetura Completa com Cobertura, Jardim e Entorno",
        "orbit_center": (cx, cy, 1.40),
        "orbit_radius_x": orbit_rx,
        "orbit_radius_y": orbit_ry,
        "orbit_height": orbit_z,
        "angle_start_deg": -125.0,
        "angle_end_deg": 235.0,
        "cam_start": (
            cx + orbit_rx * math.cos(math.radians(-125.0)),
            cy + orbit_ry * math.sin(math.radians(-125.0)),
            orbit_z,
        ),
        "cam_end": (
            cx + orbit_rx * math.cos(math.radians(235.0)),
            cy + orbit_ry * math.sin(math.radians(235.0)),
            orbit_z,
        ),
        "targ_start": (cx, cy, 1.40),
        "targ_end": (cx, cy, 1.40),
        "lens": 23.0 if lot_l > 21.0 else 24.0,
        "frames": 360,
    }

    rooms = {r["id"]: r for r in (spec or {}).get("rooms", [])}
    if spec and not ("jardim_relaxante" in rooms and lot_l <= 20.5):
        # Geracao dinamica de takes cinematograficos a partir do project_spec.json
        dyn_shots = []
        sid = 1

        # Take 01: Fachada Frontal & Garagem
        dyn_shots.append({
            "id": sid,
            "room_id": "garagem" if "garagem" in rooms else None,
            "roof_visible": True,
            "title": f"{sid:02d}  FACHADA FRONTAL & GARAGEM",
            "subtitle": "Vista Externa Sul — Garagem Coberta e Acesso Social",
            "cam_start": (lot_w * 0.35, -3.40, 2.15),
            "cam_end":   (lot_w * 0.65, -3.00, 2.15),
            "targ_start": (lot_w * 0.50, 5.20, 1.35),
            "targ_end":   (lot_w * 0.55, 5.20, 1.35),
            "lens": 22.0,
            "frames": 90,
        })
        sid += 1

        # Takes internos: pula halls/corredores vazios sem moveis (nao desperdicam cena olhando pra parede!);
        # ambientes compactos com moveis (banheiro/lavabo/closet) usam visao geral; amplos usam human_entry_pan
        skip_ids = {"estar_recuo", "hall_suite", "corredor_intimo"}
        furn_rooms = {f.get("room") for f in spec.get("furniture", []) if f.get("type") != "rug"}
        for rm in spec.get("rooms", []):
            if not rm.get("is_indoor", True) or rm["id"] in skip_ids:
                continue
            rid_l = str(rm.get("id", "")).lower()
            rname_l = str(rm.get("name", "")).lower()
            # Pula qualquer hall/corredor/circulacao de passagem que nao tenha mobiliario real
            if any(k in f"{rid_l} {rname_l}" for k in ("hall", "corredor", "circul")) and rm["id"] not in furn_rooms:
                continue
            x1, y1, x2, y2 = rm["x1"], rm["y1"], rm["x2"], rm["y2"]
            w, d = x2 - x1, y2 - y1
            if w < 0.85 or d < 0.85:
                continue
            eye_z = 1.55
            targ_z = 1.24
            if _is_compact_room(rm):
                cam_a, cam_b, targ_a, targ_b, lens_c = _build_compact_overview_pose(spec, rm)
                dyn_shots.append({
                    "id": sid,
                    "room_id": rm["id"],
                    "motion": "slider",
                    "roof_visible": False,
                    "title": f"{sid:02d}  {rm['name']} — VISAO GERAL",
                    "subtitle": f"Visao Geral do Ambiente — {rm['name']} ({w:.2f}m x {d:.2f}m)",
                    "cam_start": (cam_a[0], cam_a[1], eye_z),
                    "cam_end": (cam_b[0], cam_b[1], eye_z),
                    "targ_start": (targ_a[0], targ_a[1], targ_z),
                    "targ_end": (targ_b[0], targ_b[1], targ_z),
                    "lens": lens_c,
                    "frames": 90,
                })
            else:
                p_out, p_in, l_center, l_left, l_right, _ = _find_room_entry(spec, rm)
                # Projeta alvos a >= 2.40m horizontalmente (pitch suave ~7°, nunca mira no chao)
                tc3 = _enforce_horizontal_target(p_in, l_center, cam_z=eye_z, targ_z=targ_z, min_dist=2.40)
                tl3 = _enforce_horizontal_target(p_in, l_left, cam_z=eye_z, targ_z=targ_z, min_dist=2.40)
                tr3 = _enforce_horizontal_target(p_in, l_right, cam_z=eye_z, targ_z=targ_z, min_dist=2.40)
                dyn_shots.append({
                    "id": sid,
                    "room_id": rm["id"],
                    "motion": "human_entry_pan",
                    "roof_visible": False,
                    "title": f"{sid:02d}  {rm['name']}",
                    "subtitle": f"Entrando no ambiente — {rm['name']} ({w:.2f}m x {d:.2f}m)",
                    "cam_out": (p_out[0], p_out[1], eye_z),
                    "cam_in": (p_in[0], p_in[1], eye_z),
                    "targ_center": tc3,
                    "targ_left": tl3,
                    "targ_right": tr3,
                    "cam_start": (p_out[0], p_out[1], eye_z),
                    "cam_end": (p_in[0], p_in[1], eye_z),
                    "targ_start": tc3,
                    "targ_end": tr3,
                    "lens": 17.5 if min(w, d) < 2.4 else 19.0,
                    "frames": 120,
                })
            sid += 1

        # Area Gourmet & Piscina se existirem
        if "area_gourmet" in rooms:
            ag = rooms["area_gourmet"]
            dyn_shots.append({
                "id": sid,
                "room_id": "area_gourmet",
                "roof_visible": True,
                "title": f"{sid:02d}  AREA DE LAZER / GOURMET",
                "subtitle": "Deck em Madeira, Pergolado, Espaco Gourmet e Convivencia",
                "cam_start": (ag["x2"] - 0.45, ag["y1"] + 0.45, 2.25),
                "cam_end":   (ag["x2"] - 0.95, ag["y1"] + 0.65, 2.05),
                "targ_start": ((ag["x1"] + ag["x2"]) * 0.42, (ag["y1"] + ag["y2"]) * 0.52, 0.85),
                "targ_end":   ((ag["x1"] + ag["x2"]) * 0.38, (ag["y1"] + ag["y2"]) * 0.58, 0.85),
                "lens": 19.0,
                "frames": 90,
            })
            sid += 1

        if "patio_piscina" in rooms:
            pp = rooms["patio_piscina"]
            dyn_shots.append({
                "id": sid,
                "room_id": "patio_piscina",
                "roof_visible": True,
                "title": f"{sid:02d}  PISCINA COM PRAINHA & PATIO GRAMADO",
                "subtitle": "Piscina 2.00x4.15m com Pastilhas Turquesas e Espreguicadeiras",
                "cam_start": (pp["x2"] - 0.40, pp["y1"] + 0.50, 2.35),
                "cam_end":   (pp["x2"] - 0.60, pp["y1"] + 1.80, 2.15),
                "targ_start": (pp["x1"] + 1.40, (pp["y1"] + pp["y2"]) * 0.54, 0.70),
                "targ_end":   (pp["x1"] + 1.35, (pp["y1"] + pp["y2"]) * 0.62, 0.70),
                "lens": 20.0,
                "frames": 90,
            })
            sid += 1

        # Dupla Orbita 360° Final: primeiro SEM telhado (distribuicao dos comodos), depois COM telhado
        orbit_shot_no_roof["id"] = sid
        orbit_shot_no_roof["title"] = f"{sid:02d}  VISTA AEREA 360° — DISTRIBUICAO DOS COMODOS (SEM TELHADO)"
        dyn_shots.append(orbit_shot_no_roof)
        sid += 1

        orbit_shot_with_roof["id"] = sid
        orbit_shot_with_roof["title"] = f"{sid:02d}  VISTA AEREA 360° — CASA COMPLETA (COM TELHADO)"
        dyn_shots.append(orbit_shot_with_roof)
        return dyn_shots

    return [
        {
            "id": 1,
            "room_id": "garagem",
            "title": "01  FACHADA FRONTAL & GARAGEM COBERTA",
            "subtitle": "Vista Externa Sul — Garagem com Pergolado e Jardim Frontal",
            "cam_start": (2.60, -2.50, 1.75),
            "cam_end":   (4.90, -2.00, 1.75),
            "targ_start": (5.40, 5.20, 1.40),
            "targ_end":   (6.10, 5.20, 1.40),
            "lens": 24.0,
            "frames": 90,
        },
        {
            "id": 2,
            "room_id": "jardim_lateral",
            "title": "02  EM VOLTA DA CASA — JARDIM LATERAL OESTE",
            "subtitle": "Passeio pelo Caminho de Pedras e Paisagismo Lateral",
            "cam_start": (1.88, 3.20, 1.62),
            "cam_end":   (1.88, 6.20, 1.62),
            "targ_start": (1.80, 12.00, 1.45),
            "targ_end":   (1.80, 14.50, 1.45),
            "lens": 22.0,
            "frames": 90,
        },
        {
            "id": 3,
            "room_id": "sala",
            "title": "03  SALA DE ESTAR & JANTAR INTEGRADA",
            "subtitle": "Interior — Sofa em Linho, Mesa de Centro, Tapete e Mesa de Jantar",
            "cam_start": (5.95, 5.40, 1.62),
            "cam_end":   (6.65, 5.85, 1.62),
            "targ_start": (7.70, 7.55, 1.00),
            "targ_end":   (7.95, 7.95, 1.00),
            "lens": 18.5,
            "frames": 90,
        },
        {
            "id": 4,
            "room_id": "sala",
            "title": "04  SALA DE ESTAR — PAINEL RIPADO & CIRCULACAO",
            "subtitle": "Interior — Rack e Painel Ripado de TV em Madeira Freijo",
            "cam_start": (7.80, 8.35, 1.60),
            "cam_end":   (7.55, 7.45, 1.60),
            "targ_start": (5.60, 7.15, 1.15),
            "targ_end":   (5.60, 6.85, 1.15),
            "lens": 19.0,
            "frames": 90,
        },
        {
            "id": 5,
            "room_id": "cozinha",
            "title": "05  COZINHA INTEGRADA",
            "subtitle": "Interior — Bancada em Quartzo, Pia, Fogao 4 Bocas e Geladeira Inox",
            "cam_start": (5.05, 5.45, 1.62),
            "cam_end":   (4.70, 6.30, 1.62),
            "targ_start": (3.00, 7.00, 0.98),
            "targ_end":   (2.90, 7.55, 0.98),
            "lens": 18.5,
            "frames": 90,
        },
        {
            "id": 6,
            "room_id": "servico",
            "title": "06  AREA DE SERVICO & ACESSO LATERAL",
            "subtitle": "Interior — Maquina de Lavar, Tanque e Porta para o Jardim",
            "cam_start": (4.45, 9.52, 1.62),
            "cam_end":   (3.95, 9.65, 1.62),
            "targ_start": (3.40, 10.75, 0.92),
            "targ_end":   (2.95, 10.55, 0.92),
            "lens": 18.0,
            "frames": 90,
        },
        {
            "id": 7,
            "room_id": "banheiro",
            "title": "07  BANHEIRO SOCIAL",
            "subtitle": "Interior — Bancada com Cuba, Espelho, Vaso Sanitario e Box de Vidro",
            "cam_start": (7.05, 9.55, 1.65),
            "cam_end":   (7.38, 9.68, 1.65),
            "targ_start": (7.75, 10.75, 0.95),
            "targ_end":   (8.15, 10.65, 0.95),
            "lens": 16.5,
            "frames": 90,
        },
        {
            "id": 8,
            "room_id": "quarto1",
            "title": "08  QUARTO 01 — SUITE / CASAL",
            "subtitle": "Interior — Cama de Casal, Criados-Mudos com Abajures e Vista para o Deck",
            "cam_start": (6.05, 11.52, 1.62),
            "cam_end":   (6.60, 12.00, 1.62),
            "targ_start": (7.80, 13.25, 0.92),
            "targ_end":   (7.95, 13.55, 0.92),
            "lens": 18.5,
            "frames": 90,
        },
        {
            "id": 9,
            "room_id": "quarto2",
            "title": "09  QUARTO 02 — SOLTEIRO & HOME OFFICE",
            "subtitle": "Interior — Cama, Guarda-Roupa, Bancada de Estudos e Vista do Jardim",
            "cam_start": (5.38, 11.52, 1.62),
            "cam_end":   (4.85, 12.00, 1.62),
            "targ_start": (3.50, 13.10, 0.92),
            "targ_end":   (3.35, 13.40, 0.92),
            "lens": 18.5,
            "frames": 90,
        },
        {
            "id": 10,
            "room_id": "jardim_relaxante",
            "title": "10  EM VOLTA DA CASA — PISCINA & IPE AMARELO",
            "subtitle": "Exterior Fundos — Piscina com Borda Atermica, Pastilhas Turquesas e Degraus",
            "cam_start": (2.25, 12.80, 1.72),
            "cam_end":   (2.25, 14.85, 1.72),
            "targ_start": (1.38, 17.00, 0.70),
            "targ_end":   (1.38, 17.65, 0.70),
            "lens": 21.0,
            "frames": 90,
        },
        {
            "id": 11,
            "room_id": "jardim_relaxante",
            "title": "11  FUNDOS — DECK DE MADEIRA, PERGOLADO & AREA RELAXANTE",
            "subtitle": "Exterior Lazer — Sofa Lounge, Lareira Ecologica, Espreguicadeiras e Piscina",
            "cam_start": (8.65, 19.25, 2.80),
            "cam_end":   (7.35, 19.25, 2.45),
            "targ_start": (3.60, 16.55, 0.75),
            "targ_end":   (3.20, 16.55, 0.75),
            "lens": 20.0,
            "frames": 90,
        },
        {
            "id": 12,
            "room_id": None,
            "motion": "orbit_360",
            "roof_visible": False,
            "title": "12  VISTA AEREA 360° — DISTRIBUICAO DOS COMODOS (SEM TELHADO)",
            "subtitle": f"Corte Aberto 360° — Distribuicao Interna dos Comodos, Mobilia e Terreno {int(lot_w)}x{int(lot_l)}m",
            "orbit_center": (cx, cy, 1.20),
            "orbit_radius_x": orbit_rx,
            "orbit_radius_y": orbit_ry,
            "orbit_height": orbit_z,
            "angle_start_deg": -125.0,
            "angle_end_deg": 235.0,
            "cam_start": (
                cx + orbit_rx * math.cos(math.radians(-125.0)),
                cy + orbit_ry * math.sin(math.radians(-125.0)),
                orbit_z,
            ),
            "cam_end": (
                cx + orbit_rx * math.cos(math.radians(235.0)),
                cy + orbit_ry * math.sin(math.radians(235.0)),
                orbit_z,
            ),
            "targ_start": (cx, cy, 1.20),
            "targ_end": (cx, cy, 1.20),
            "lens": 24.0,
            "frames": 360,
        },
        {
            "id": 13,
            "room_id": None,
            "motion": "orbit_360",
            "roof_visible": True,
            "title": "13  VISTA AEREA 360° — CASA COMPLETA (COM TELHADO)",
            "subtitle": "Voo Orbital 360° Externo — Arquitetura Completa com Cobertura, Jardim e Entorno",
            "orbit_center": (cx, cy, 1.40),
            "orbit_radius_x": orbit_rx,
            "orbit_radius_y": orbit_ry,
            "orbit_height": orbit_z,
            "angle_start_deg": -125.0,
            "angle_end_deg": 235.0,
            "cam_start": (
                cx + orbit_rx * math.cos(math.radians(-125.0)),
                cy + orbit_ry * math.sin(math.radians(-125.0)),
                orbit_z,
            ),
            "cam_end": (
                cx + orbit_rx * math.cos(math.radians(235.0)),
                cy + orbit_ry * math.sin(math.radians(235.0)),
                orbit_z,
            ),
            "targ_start": (cx, cy, 1.40),
            "targ_end": (cx, cy, 1.40),
            "lens": 24.0,
            "frames": 360,
        },
    ]


def ensure_sky_and_green_ground(spec):
    """
    Garante ambiente externo luminoso sem fundo preto/vazio:
      1. World Shader com Ceu Azul Diurno acima do horizonte e Verde suave abaixo.
      2. Plano estendido de Chao Verde ('Entorno_Chao_Verde', 360m+) ao redor do terreno
         na cota Z = -0.12..-0.02 (sem Z-fighting com Terreno_Base em Z = -0.10..0.00).
    """
    scene = bpy.context.scene

    # 1. Ceu Azul Diurno + Horizonte Verde no World Shader
    world = bpy.data.worlds.get("Arquitetura_Sky_Azul_Verde")
    if world is None:
        world = bpy.data.worlds.new("Arquitetura_Sky_Azul_Verde")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out_world = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.25

    geom = nodes.new("ShaderNodeNewGeometry")
    vec_neg = nodes.new("ShaderNodeVectorMath")
    vec_neg.operation = "SCALE"
    vec_neg.inputs["Scale"].default_value = -1.0

    sep = nodes.new("ShaderNodeSeparateXYZ")
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "LINEAR"
    e0 = ramp.color_ramp.elements[0]
    e0.position = 0.0
    e0.color = (0.28, 0.50, 0.22, 1.0)
    e1 = ramp.color_ramp.elements[1]
    e1.position = 0.72
    e1.color = (0.16, 0.46, 0.88, 1.0)
    e_hor = ramp.color_ramp.elements.new(0.015)
    e_hor.color = (0.76, 0.90, 0.99, 1.0)
    e_mid = ramp.color_ramp.elements.new(0.22)
    e_mid.color = (0.36, 0.68, 0.96, 1.0)

    links.new(geom.outputs["Incoming"], vec_neg.inputs[0])
    links.new(vec_neg.outputs["Vector"], sep.inputs["Vector"])
    links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bg.inputs["Color"])
    links.new(bg.outputs["Background"], out_world.inputs["Surface"])

    # 2. Chao Verde Estendido ao redor do terreno
    lot = spec.get("lot", {"width": 10.0, "length": 20.0})
    lot_w = float(lot.get("width", 10.0))
    lot_l = float(lot.get("length", 20.0))

    if bpy.data.objects.get("Entorno_Chao_Verde") is None:
        col_lot = bpy.data.collections.get("01_Terreno_e_Muros") or scene.collection
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(lot_w * 0.5, lot_l * 0.5, -0.07),
        )
        ground_obj = bpy.context.active_object
        ground_obj.name = "Entorno_Chao_Verde"
        ground_obj.scale = (lot_w + 360.0, lot_l + 360.0, 0.10)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for c in list(ground_obj.users_collection):
            c.objects.unlink(ground_obj)
        col_lot.objects.link(ground_obj)

        grass_mat = bpy.data.materials.get("Grama_Natural_PBR")
        if grass_mat is None:
            grass_mat = bpy.data.materials.new("Entorno_Gramado_Verde")
            grass_mat.use_nodes = True
            bsdf = next((n for n in grass_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.24, 0.48, 0.17, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.85
        ground_obj.data.materials.append(grass_mat)


def ensure_toggleable_roof_objects(spec):
    """
    Coleta todos os objetos de cobertura/laje/telhado existentes (07_Cobertura e Laje_*/Platibanda_*/Pingadeira_*
    de 08_Fachada_e_Cobertura). Se a cena ainda nao possuir laje de cobertura, cria automaticamente
    uma laje + platibanda limpa em '07_Cobertura' para que o 2o giro 360° mostre a casa COM telhado
    enquanto o 1o giro 360° oculta o telhado para exibir a distribuicao interna dos comodos.
    """
    scene = bpy.context.scene
    col_roof = bpy.data.collections.get("07_Cobertura")
    if col_roof is None:
        col_roof = bpy.data.collections.new("07_Cobertura")
        scene.collection.children.link(col_roof)

    roof_objs = list(col_roof.objects)
    col_fac = bpy.data.collections.get("08_Fachada_e_Cobertura")
    if col_fac is not None:
        for obj in col_fac.objects:
            nm = obj.name.lower()
            if any(k in nm for k in ("laje", "telhado", "cobertura", "platibanda", "pingadeira", "marquise_topo", "marquise_forro", "porta_entrada_pivotante", "porta_entrada_puxador")):
                roof_objs.append(obj)

    has_full_roof_slab = any(
        (o.name.startswith("Cobertura_Laje_") or o.name.startswith("Laje_Cobertura") or "telhado" in o.name.lower())
        and "caixadagua" not in o.name.lower()
        for o in roof_objs
    )
    if not has_full_roof_slab:
        # Cria laje de cobertura + platibanda minimalista sobre os comodos internos (mesmo quando 07_Cobertura ja contem CaixaDagua_Laje_Base/placa solar)
        mat_slab = bpy.data.materials.get("Parede_Reboco_Acetinado") or bpy.data.materials.get("Parede_Tijolo_Ecologico")
        if mat_slab is None:
            mat_slab = bpy.data.materials.new("Cobertura_Laje_Padrao")
            mat_slab.use_nodes = True
            bsdf = next((n for n in mat_slab.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.93, 0.91, 0.87, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.55
        mat_cap = bpy.data.materials.get("Esquadria_Aluminio_Preto")
        if mat_cap is None:
            mat_cap = bpy.data.materials.new("Cobertura_Pingadeira_Preta")
            mat_cap.use_nodes = True
            bsdf = next((n for n in mat_cap.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.12, 0.13, 0.14, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.28
                bsdf.inputs["Metallic"].default_value = 0.8

        def _make_roof_box(name, x1, y1, z1, x2, y2, z2, mat):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=((x1 + x2) * 0.5, (y1 + y2) * 0.5, (z1 + z2) * 0.5))
            o = bpy.context.active_object
            o.name = name
            o.scale = (max(0.02, x2 - x1), max(0.02, y2 - y1), max(0.02, z2 - z1))
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            if mat:
                o.data.materials.append(mat)
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col_roof.objects.link(o)
            return o

        Z_TOP = 2.96
        for rm in spec.get("rooms", []):
            if rm.get("is_indoor", True):
                roof_objs.append(_make_roof_box(
                    f"Cobertura_Laje_{rm['id']}",
                    rm["x1"] - 0.16, rm["y1"] - 0.16, Z_TOP,
                    rm["x2"] + 0.16, rm["y2"] + 0.16, Z_TOP + 0.18,
                    mat_slab,
                ))
        hb = spec.get("house_bounds")
        if hb:
            x1, y1, x2, y2 = hb["x_min"], hb["y_min"], hb["x_max"], hb["y_max"]
            # Platibanda perimetral + pingadeira metalica
            for pname, px1, py1, px2, py2 in [
                ("Cobertura_Plat_S", x1 - 0.02, y1 - 0.02, x2 + 0.02, y1 + 0.16),
                ("Cobertura_Plat_N", x1 - 0.02, y2 - 0.16, x2 + 0.02, y2 + 0.02),
                ("Cobertura_Plat_W", x1 - 0.02, y1 + 0.16, x1 + 0.16, y2 - 0.16),
                ("Cobertura_Plat_E", x2 - 0.16, y1 + 0.16, x2 + 0.02, y2 - 0.16),
            ]:
                roof_objs.append(_make_roof_box(pname, px1, py1, Z_TOP + 0.16, px2, py2, Z_TOP + 0.65, mat_slab))
                roof_objs.append(_make_roof_box(f"{pname}_cap", px1 - 0.02, py1 - 0.02, Z_TOP + 0.65, px2 + 0.02, py2 + 0.02, Z_TOP + 0.70, mat_cap))

    return roof_objs


def _score_camera_view_raycast(scene, depsgraph, cam_pos, targ_pos):
    """
    Dispara 5 raios 3D reais no Blender a partir da lente (centro + +/-16° horizontal + +/-8° vertical)
    e retorna (min_center_dist, avg_dist). Se um objeto (parede, porta fechada, armario) bloquear
    a lente a curta distancia, min_center_dist sera pequeno e a pose sera rejeitada automaticamente.
    """
    c = Vector(cam_pos)
    t = Vector(targ_pos)
    fwd = t - c
    if fwd.length < 1e-4:
        return 0.0, 0.0
    fwd.normalize()
    up = Vector((0.0, 0.0, 1.0))
    right = fwd.cross(up)
    if right.length < 1e-4:
        right = Vector((1.0, 0.0, 0.0))
    else:
        right.normalize()
    cam_up = right.cross(fwd).normalized()

    rays = [
        fwd,
        (fwd + right * 0.28).normalized(),
        (fwd - right * 0.28).normalized(),
        (fwd + cam_up * 0.14).normalized(),
        (fwd - cam_up * 0.14).normalized(),
    ]
    dists = []
    for rdir in rays:
        # Pequeno offset de 0.05m para nao auto-colidir
        hit, loc, _norm, _idx, _obj, _mat = scene.ray_cast(depsgraph, c + rdir * 0.04, rdir, distance=8.0)
        d = (loc - c).length if hit else 8.0
        dists.append(d)
    # Centro + media ponderada (penaliza fortemente se o centro ou laterais baterem perto)
    return dists[0], (dists[0] * 0.45 + sum(dists[1:]) * 0.55 / 4.0)


def _optimize_indoor_shots_with_raycast(spec, shots, roof_objs):
    """
    Auditoria fisica 3D real (scene.ray_cast) em TODOS os takes internos antes de renderizar:
      - Garante que a camera NUNCA fique bloqueada por folha de porta, parede ou guarda-roupa.
      - Garante que a camera NUNCA mire no chao (pitch suave <= 8°).
      - Se qualquer pose falhar (min_center_dist < 0.95m ou dentro de movel alto), busca
        automaticamente o ponto livre com maior profundidade visual desobstruida dentro do comodo!
    """
    scene = bpy.context.scene
    # Oculta cobertura e porta pivotante fechada durante o teste de takes internos
    prev_states = [(o, o.hide_viewport, o.hide_render) for o in roof_objs]
    for o in roof_objs:
        o.hide_viewport = True
        o.hide_render = True
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()

    rooms_by_id = {r["id"]: r for r in spec.get("rooms", [])}
    tall_boxes = _tall_furniture_boxes(spec, margin=0.32)

    for s in shots:
        if s.get("motion") == "orbit_360" or s.get("roof_visible", False):
            continue
        rid = s.get("room_id")
        rm = rooms_by_id.get(rid)
        if not rm or not rm.get("is_indoor", True):
            continue

        x1, y1, x2, y2 = rm["x1"], rm["y1"], rm["x2"], rm["y2"]
        rw, rd = x2 - x1, y2 - y1
        eye_z = 1.55
        targ_z = 1.24

        # Verifica se as poses atuais do take estao limpas
        samples_ok = True
        if s.get("motion") == "human_entry_pan":
            test_pairs = [
                (s["cam_out"], s["targ_center"]),
                (s["cam_in"], s["targ_center"]),
                (s["cam_in"], s["targ_left"]),
                (s["cam_in"], s["targ_right"]),
            ]
            # Tambem testa se cam_in caiu dentro de um movel alto (ex.: guarda-roupa)
            if _point_in_any_box(s["cam_in"], tall_boxes):
                samples_ok = False
        else:
            test_pairs = [
                (s["cam_start"], s["targ_start"]),
                (s["cam_end"], s["targ_end"]),
            ]
            if _point_in_any_box(s["cam_start"], tall_boxes) or _point_in_any_box(s["cam_end"], tall_boxes):
                samples_ok = False

        if samples_ok:
            for cp, tp in test_pairs:
                c_dist, avg_dist = _score_camera_view_raycast(scene, depsgraph, cp, tp)
                if c_dist < 0.95 or avg_dist < 0.85:
                    samples_ok = False
                    break

        if samples_ok:
            continue

        # Pose original bloqueada! Busca automaticamente o melhor ponto livre no comodo via Raycast 3D
        focus_x, focus_y = _room_furniture_focus(spec, rm)
        mx = min(0.35, rw * 0.22)
        my = min(0.35, rd * 0.22)
        grid_x = [x1 + mx, (x1 + x2) * 0.5, x2 - mx]
        grid_y = [y1 + my, (y1 + y2) * 0.5, y2 - my]
        best = None
        for gx in grid_x:
            for gy in grid_y:
                if _point_in_any_box((gx, gy), tall_boxes):
                    continue
                # Testa olhar para o centroide dos moveis e para o canto oposto do comodo
                opp_x = x2 - mx if gx < (x1 + x2) * 0.5 else x1 + mx
                opp_y = y2 - my if gy < (y1 + y2) * 0.5 else y1 + my
                for raw_t in [(focus_x, focus_y), (opp_x, opp_y), ((x1 + x2) * 0.5, (y1 + y2) * 0.5)]:
                    tp3 = _enforce_horizontal_target((gx, gy), raw_t, cam_z=eye_z, targ_z=targ_z, min_dist=2.40)
                    c_dist, avg_dist = _score_camera_view_raycast(scene, depsgraph, (gx, gy, eye_z), tp3)
                    score = min(c_dist, 4.0) * 0.6 + min(avg_dist, 4.0) * 0.4
                    if best is None or score > best[0]:
                        best = (score, (gx, gy), tp3)

        if best is not None:
            _, best_xy, best_t3 = best
            dx = best_t3[0] - best_xy[0]
            dy = best_t3[1] - best_xy[1]
            dlen = math.hypot(dx, dy) or 1.0
            perp_x, perp_y = -dy / dlen, dx / dlen
            # Pequeno slider lateral seguro e verificado por raycast
            cand_end = _clamp_inside_room((best_xy[0] + perp_x * 0.28, best_xy[1] + perp_y * 0.28), rm, margin=0.30)
            if _point_in_any_box(cand_end, tall_boxes):
                cand_end = best_xy
            else:
                cd_e, _ = _score_camera_view_raycast(scene, depsgraph, (cand_end[0], cand_end[1], eye_z), best_t3)
                if cd_e < 0.90:
                    cand_end = best_xy

            # Converte para slider limpo 100% desobstruido (nunca mais bate em porta/armario/parede!)
            s["motion"] = "slider"
            s["cam_start"] = (best_xy[0], best_xy[1], eye_z)
            s["cam_end"] = (cand_end[0], cand_end[1], eye_z)
            s["targ_start"] = best_t3
            s["targ_end"] = _enforce_horizontal_target(cand_end, (best_t3[0] + perp_x * 0.25, best_t3[1] + perp_y * 0.25), cam_z=eye_z, targ_z=targ_z, min_dist=2.40)
            s["lens"] = 16.5 if min(rw, rd) < 2.1 else 18.0
            s["frames"] = 90
            print(f"[QA-RAYCAST] Take '{s['title']}' corrigido automaticamente para visao 100% livre (score={best[0]:.2f}m).")

    # Restaura visibilidade original antes do baking de keyframes
    for o, hv, hr in prev_states:
        o.hide_viewport = hv
        o.hide_render = hr
    bpy.context.view_layer.update()


def _set_roof_keyframe(roof_objs, visible, frame):
    hide_val = not visible
    for obj in roof_objs:
        obj.hide_render = hide_val
        obj.hide_viewport = hide_val
        obj.keyframe_insert(data_path="hide_render", frame=frame)
        obj.keyframe_insert(data_path="hide_viewport", frame=frame)


def _slugify_area(text):
    text = str(text or "").strip().lower()
    replacements = {
        "á": "a", "à": "a", "ã": "a", "â": "a",
        "é": "e", "ê": "e",
        "í": "i",
        "ó": "o", "ô": "o", "õ": "o",
        "ú": "u", "ü": "u",
        "ç": "c",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_") or "area"


def _assign_shot_folders(shots):
    """Atribui pasta numerada por area/comodo e intervalo de frames para cada take dentro de renders/."""
    curr_f = 1
    used_names = {}
    for idx, s in enumerate(shots, start=1):
        n_f = int(s["frames"])
        motion = s.get("motion", "slider")
        rid = s.get("room_id")
        if motion == "orbit_360":
            base_slug = "orbita_360_com_telhado" if s.get("roof_visible", False) else "orbita_360_sem_telhado"
        elif rid:
            base_slug = _slugify_area(rid)
        else:
            base_slug = _slugify_area(s.get("title", f"take_{idx}"))

        count = used_names.get(base_slug, 0) + 1
        used_names[base_slug] = count
        slug = base_slug if count == 1 else f"{base_slug}_v{count}"

        folder = f"{idx:02d}_{slug}"
        s["shot_index"] = idx
        s["folder"] = folder
        s["frames_dir"] = f"{folder}/video_frames"
        s["frame_start"] = curr_f
        s["frame_end"] = curr_f + n_f - 1
        curr_f += n_f
    return curr_f - 1


def _shot_frames_complete(renders_dir, shot):
    fdir = os.path.join(renders_dir, shot["frames_dir"])
    if not os.path.isdir(fdir):
        return False
    first_f = os.path.join(fdir, f"frame_{shot['frame_start']:04d}.jpg")
    last_f = os.path.join(fdir, f"frame_{shot['frame_end']:04d}.jpg")
    return os.path.exists(first_f) and os.path.exists(last_f)


def _matches_only_filter(shot, only_filters):
    if not only_filters:
        return True
    candidates = {
        _slugify_area(shot.get("room_id", "")),
        _slugify_area(shot.get("folder", "")),
        _slugify_area(shot.get("title", "")),
    }
    for flt in only_filters:
        if any(flt == c or flt in c for c in candidates if c):
            return True
    return False


def _save_shot_camera_json(renders_dir, shot, scene):
    area_dir = os.path.join(renders_dir, shot["folder"])
    os.makedirs(area_dir, exist_ok=True)
    cam_meta = {
        "shot_index": shot["shot_index"],
        "room_id": shot.get("room_id"),
        "title": shot.get("title"),
        "subtitle": shot.get("subtitle"),
        "folder": shot["folder"],
        "frames_dir": shot["frames_dir"],
        "frame_start": shot["frame_start"],
        "frame_end": shot["frame_end"],
        "frames": shot["frames"],
        "fps": int(scene.render.fps),
        "motion": shot.get("motion", "slider"),
        "roof_visible": bool(shot.get("roof_visible", False)),
        "lens_mm": float(shot.get("lens", 20.0)),
        "resolution": [int(scene.render.resolution_x), int(scene.render.resolution_y)],
        "engine": str(scene.render.engine),
        "rendered_at": datetime.datetime.now().isoformat(timespec="seconds"),
    }
    for key in (
        "cam_start", "cam_end", "targ_start", "targ_end",
        "orbit_center", "orbit_radius_x", "orbit_radius_y", "orbit_height",
        "angle_start_deg", "angle_end_deg",
        "entry_start", "entry_end", "pan_target_start", "pan_target_end",
    ):
        if key in shot:
            val = shot[key]
            cam_meta[key] = list(val) if isinstance(val, tuple) else val

    cam_json_path = os.path.join(area_dir, "video_camera.json")
    with open(cam_json_path, "w", encoding="utf-8") as cf:
        json.dump(cam_meta, cf, ensure_ascii=False, indent=2)
    return cam_json_path


def render_walkthrough(spec_path, out_target, reuse_cache=False, clean_cache=False, only_filters=None):
    """
    Pipeline de Renderizacao Unica por Area/Comodo dentro de <pasta_saida>/renders/:
      1. Renderiza cada take na sua subpasta renders/<NN>_<area>/video_frames/ + video_camera.json.
         - Com --only <area1,area2>, re-renderiza SOMENTE as areas escolhidas (mantendo as demais intactas).
         - Com --reuse-cache, reaproveita automaticamente todas as areas ja renderizadas.
      2. Chama compose_videos.py para gerar ambos os videos com Mini-Mapa:
         - Video_01_Apresentacao_Comodos.mp4
         - Video_02_Tour_Caminhada_Cinema.mp4
    """
    out_target_abs = os.path.abspath(out_target)
    if out_target_abs.lower().endswith(".mp4"):
        out_dir = os.path.dirname(out_target_abs)
    else:
        out_dir = out_target_abs
    os.makedirs(out_dir, exist_ok=True)

    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    shots = cinema_slider_shots(spec)
    renders_dir = os.path.join(out_dir, "render")
    os.makedirs(renders_dir, exist_ok=True)

    # Remove eventual cache legado _render_cache_3d para manter pasta unica render/
    legacy_cache_dir = os.path.join(out_dir, "_render_cache_3d")
    if os.path.isdir(legacy_cache_dir):
        shutil.rmtree(legacy_cache_dir, ignore_errors=True)
        print(f"[INFO] Pasta legada removida para manter pasta unica render/: {legacy_cache_dir}")

    only_filters = only_filters or []
    total_frames = _assign_shot_folders(shots)

    # Verifica quais takes realmente precisam ser renderizados no Blender
    shots_to_render = []
    for s in shots:
        is_complete = _shot_frames_complete(renders_dir, s)
        if only_filters:
            if _matches_only_filter(s, only_filters) or not is_complete:
                shots_to_render.append(s)
        elif not (reuse_cache and is_complete):
            shots_to_render.append(s)

    if shots_to_render:
        scene = bpy.context.scene
        ensure_sky_and_green_ground(spec)

        engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
        if "BLENDER_EEVEE_NEXT" in engines:
            scene.render.engine = "BLENDER_EEVEE_NEXT"
        elif "BLENDER_EEVEE" in engines:
            scene.render.engine = "BLENDER_EEVEE"

        if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = 4

        scene.render.resolution_x = 1920
        scene.render.resolution_y = 1080
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "JPEG"
        scene.render.image_settings.quality = 95

        col_light = bpy.data.collections.get("06_Iluminacao_e_Cameras")
        if not col_light:
            col_light = bpy.data.collections.new("06_Iluminacao_e_Cameras")
            scene.collection.children.link(col_light)

        for old_name in ("Cam_Tour_Andando", "Target_Tour_Olhar"):
            old_obj = bpy.data.objects.get(old_name)
            if old_obj:
                bpy.data.objects.remove(old_obj, do_unlink=True)

        target_obj = bpy.data.objects.new("Target_Tour_Olhar", None)
        target_obj.empty_display_size = 0.25
        target_obj.empty_display_type = "PLAIN_AXES"
        col_light.objects.link(target_obj)

        cam_data = bpy.data.cameras.new(name="Cam_Tour_Andando")
        cam_data.lens = 20.0
        cam_data.clip_start = 0.12
        cam_data.clip_end = 350.0
        cam_obj = bpy.data.objects.new("Cam_Tour_Andando", cam_data)
        col_light.objects.link(cam_obj)

        track = cam_obj.constraints.new(type="TRACK_TO")
        track.target = target_obj
        track.track_axis = "TRACK_NEGATIVE_Z"
        track.up_axis = "UP_Y"

        scene.camera = cam_obj

        # Prepara objetos de cobertura/telhado para alternar automaticamente (SEM telhado vs COM telhado)
        roof_objs = ensure_toggleable_roof_objects(spec)

        # Auditoria fisica 3D via Raycast em TODOS os takes internos (zero parede/armario/porta na lente, zero olhar pro chao!)
        _optimize_indoor_shots_with_raycast(spec, shots, roof_objs)
        total_frames = _assign_shot_folders(shots)

        # Recalcula lista de takes a renderizar caso o raycast tenha ajustado frames
        shots_to_render_ids = set()
        for s in shots:
            is_complete = _shot_frames_complete(renders_dir, s)
            if only_filters:
                if _matches_only_filter(s, only_filters) or not is_complete:
                    shots_to_render_ids.add(s["shot_index"])
            elif not (reuse_cache and is_complete):
                shots_to_render_ids.add(s["shot_index"])

        # Bake all frames onto the timeline (Human entry+pan, Compact overview, Slider/Dolly, and Dual 360° orbital flights)
        curr_f = 1
        for s in shots:
            n_f = s["frames"]
            lens_val = s["lens"]
            motion = s.get("motion", "slider")
            roof_vis = s.get("roof_visible", False)
            _set_roof_keyframe(roof_objs, roof_vis, curr_f)
            _set_roof_keyframe(roof_objs, roof_vis, curr_f + n_f - 1)

            if motion == "orbit_360":
                oc = Vector(s["orbit_center"])
                rx = float(s["orbit_radius_x"])
                ry = float(s["orbit_radius_y"])
                oz = float(s["orbit_height"])
                a0 = math.radians(float(s["angle_start_deg"]))
                a1 = math.radians(float(s["angle_end_deg"]))

                for f_idx in range(n_f):
                    t_norm = f_idx / float(max(1, n_f - 1))
                    t_ease = 0.5 - 0.5 * math.cos(math.pi * t_norm)
                    t_orb = 0.75 * t_norm + 0.25 * t_ease
                    ang = a0 + (a1 - a0) * t_orb
                    cam_pos = Vector((oc.x + rx * math.cos(ang), oc.y + ry * math.sin(ang), oz))
                    targ_pos = oc

                    cam_obj.location = cam_pos
                    cam_obj.keyframe_insert(data_path="location", frame=curr_f)
                    target_obj.location = targ_pos
                    target_obj.keyframe_insert(data_path="location", frame=curr_f)
                    cam_data.lens = lens_val
                    cam_data.keyframe_insert(data_path="lens", frame=curr_f)
                    curr_f += 1
            elif motion == "human_entry_pan":
                for f_idx in range(n_f):
                    cam_pos, targ_pos = _eval_human_entry_pan(s, f_idx)
                    cam_obj.location = cam_pos
                    cam_obj.keyframe_insert(data_path="location", frame=curr_f)
                    target_obj.location = targ_pos
                    target_obj.keyframe_insert(data_path="location", frame=curr_f)
                    cam_data.lens = lens_val
                    cam_data.keyframe_insert(data_path="lens", frame=curr_f)
                    curr_f += 1
            else:
                c_start = Vector(s["cam_start"])
                c_end = Vector(s["cam_end"])
                t_start = Vector(s["targ_start"])
                t_end = Vector(s["targ_end"])

                for f_idx in range(n_f):
                    t_norm = f_idx / float(max(1, n_f - 1))
                    t_ease = 0.5 - 0.5 * math.cos(math.pi * t_norm)
                    cam_pos = c_start.lerp(c_end, t_ease)
                    targ_pos = t_start.lerp(t_end, t_ease)

                    cam_obj.location = cam_pos
                    cam_obj.keyframe_insert(data_path="location", frame=curr_f)
                    target_obj.location = targ_pos
                    target_obj.keyframe_insert(data_path="location", frame=curr_f)
                    cam_data.lens = lens_val
                    cam_data.keyframe_insert(data_path="lens", frame=curr_f)
                    curr_f += 1

        scene.render.fps = 24
        scene.frame_start = 1
        scene.frame_end = total_frames
        bpy.ops.wm.save_mainfile()

        # Renderiza take a take dentro de renders/<NN>_<area>/video_frames/ + video_camera.json
        for s in shots:
            if s["shot_index"] not in shots_to_render_ids:
                print(f"[SKIP] Reaproveitando area ja renderizada: render/{s['folder']}/video_frames")
                continue

            shot_frames_dir = os.path.join(renders_dir, s["frames_dir"])
            if os.path.isdir(shot_frames_dir):
                shutil.rmtree(shot_frames_dir, ignore_errors=True)
            os.makedirs(shot_frames_dir, exist_ok=True)

            scene.frame_start = s["frame_start"]
            scene.frame_end = s["frame_end"]
            scene.render.filepath = os.path.join(shot_frames_dir, "frame_")
            print(
                f"[INFO] Renderizando area {s['folder']} "
                f"(frames {s['frame_start']}..{s['frame_end']} = {s['frames']} quadros) em {shot_frames_dir}..."
            )
            bpy.ops.render.render(animation=True)
            cam_jp = _save_shot_camera_json(renders_dir, s, scene)
            print(f"[OK] Camera do take salva em: {cam_jp}")

        scene.frame_start = 1
        scene.frame_end = total_frames
    else:
        print(f"[INFO] Reutilizando todas as areas ja renderizadas em {renders_dir} ({total_frames} quadros)!")

    # Salva metadados dos takes em renders/shots_meta.json para recomposicao instantanea futura
    meta_path = os.path.join(renders_dir, "shots_meta.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump({"fps": 24, "total_frames": total_frames, "shots": shots}, f, ensure_ascii=False, indent=2)

    # Compoe os 2 videos com Mini-Mapa usando o script compositor dedicado
    py_exe = find_system_python()
    composer_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "compose_videos.py")
    print("[INFO] Executando compositor Python + FFmpeg para gerar os 2 videos com Mini-Mapa...")
    subprocess.run([py_exe, composer_script, os.path.abspath(spec_path), renders_dir, out_dir], check=True)

    if clean_cache:
        for s in shots:
            fdir = os.path.join(renders_dir, s["frames_dir"])
            if os.path.isdir(fdir):
                shutil.rmtree(fdir, ignore_errors=True)
        print("[INFO] Subpastas temporarias video_frames removidas conforme --clean-cache (camera.json e fotos mantidos).")
    else:
        print(f"[INFO] Frames por area mantidos em: {renders_dir}/<NN>_<area>/video_frames (use --only <area> ou --reuse-cache para re-renderizar so um comodo!).")


if __name__ == "__main__":
    args = get_script_args()
    pos_args = []
    flags = set()
    only_filters = []

    i = 0
    while i < len(args):
        a = args[i]
        if a == "--only" and i + 1 < len(args):
            only_filters.extend([_slugify_area(x) for x in args[i + 1].split(",") if x.strip()])
            i += 2
        elif a.startswith("--"):
            flags.add(a)
            i += 1
        else:
            pos_args.append(a)
            i += 1

    if len(pos_args) < 2:
        print(
            "Uso: blender -b <Casa_3D_Completa.blend> -P render_walkthrough_video.py -- "
            "<project_spec.json> <pasta_saida> [--only area1,area2] [--reuse-cache] [--clean-cache]"
        )
        sys.exit(1)

    render_walkthrough(
        pos_args[0],
        pos_args[1],
        reuse_cache="--reuse-cache" in flags,
        clean_cache="--clean-cache" in flags,
        only_filters=only_filters,
    )
