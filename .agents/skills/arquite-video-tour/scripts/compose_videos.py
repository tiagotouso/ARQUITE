"""
Compositor de Videos Arquitetonicos (Single-Pass 3D Cache -> 2 Videos com Mini-Mapa).

A partir de uma unica renderizacao 3D limpa no Blender (_render_cache_3d/frame_XXXX.jpg),
gera rapidamente (via PIL + pipe direto para FFmpeg, sem gravar frames temporarios em disco):
  1. Video_01_Apresentacao_Comodos.mp4  (Apresentacao pausada: 4s/96 frames por comodo,
                                         Ken Burns suave, cross-dissolve 0.5s, mini-mapa)
  2. Video_02_Tour_Caminhada_Cinema.mp4 (Tour caminhada 24 FPS reais com mini-mapa dinamico
                                         mostrando posicao e cone de visao da camera)
"""

import json
import math
import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont


# Cores arquitetonicas para o mini-mapa
FLOOR_COLORS_MAP = {
    "porcelanato_bege": (232, 226, 214, 245),
    "porcelanato_claro": (240, 238, 232, 245),
    "ceramica_clara": (218, 228, 232, 245),
    "madeira_clara": (208, 166, 122, 245),
    "piso_garagem": (196, 193, 186, 245),
}


def load_font(bold=False, size=14):
    candidates = (
        ["arialbd.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf"]
        if bold
        else ["arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"]
    )
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def build_minimap_base(spec, max_map_w=145, max_map_h=260):
    """
    Pre-renderiza a imagem base do Mini-Mapa (1 unica vez em memoria) com supersampling 2x
    a partir das coordenadas metricas reais do project_spec.json.

    Retorna um dicionario 'ctx' contendo a imagem RGBA base e os parametros de mapeamento
    metrico -> pixel para uso rapido em todos os frames.
    """
    lot = spec.get("lot", {"width": 10.0, "length": 20.0})
    lot_w = float(lot.get("width", 10.0))
    lot_l = float(lot.get("length", 20.0))

    # Preserva exatamente a proporcao real do terreno (ex.: 10x20m -> 130x260 px)
    aspect = lot_w / max(lot_l, 0.1)
    map_h = max_map_h
    map_w = int(round(map_h * aspect))
    if map_w > max_map_w:
        map_w = max_map_w
        map_h = int(round(map_w / max(aspect, 0.1)))

    pad_x = 10
    header_h = 24
    footer_h = 22
    box_w = map_w + pad_x * 2
    box_h = header_h + map_h + footer_h

    # Supersampling 2x para linhas e formas nitidas com antialiasing
    ss = 2
    img_ss = Image.new("RGBA", (box_w * ss, box_h * ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img_ss)

    def to_px_ss(x, y):
        px = (pad_x + (x / lot_w) * map_w) * ss
        py = (header_h + ((lot_l - y) / lot_l) * map_h) * ss
        return (px, py)

    def rect_ss(x1, y1, x2, y2):
        p1 = to_px_ss(x1, y2)  # canto superior esquerdo (y maior = norte = topo)
        p2 = to_px_ss(x2, y1)  # canto inferior direito
        return [min(p1[0], p2[0]), min(p1[1], p2[1]), max(p1[0], p2[0]), max(p1[1], p2[1])]

    # 1. Moldura escura translucida com borda dourada
    draw.rounded_rectangle(
        [0, 0, box_w * ss - 1, box_h * ss - 1],
        radius=10 * ss,
        fill=(14, 17, 16, 215),
        outline=(196, 154, 108, 220),
        width=max(1, int(1.5 * ss)),
    )

    # 2. Fundo do terreno (gramado)
    draw.rectangle(rect_ss(0.0, 0.0, lot_w, lot_l), fill=(72, 106, 60, 235))

    # 3. Corredor leste de servico (se houver espaco entre house_bounds e muro leste)
    hb = spec.get("house_bounds")
    if hb and hb.get("x_max", lot_w) < lot_w - 0.20:
        draw.rectangle(
            rect_ss(hb["x_max"], hb["y_min"], lot_w - 0.15, hb["y_max"]),
            fill=(198, 195, 188, 235),
        )

    # 4. Pisos dos comodos
    for rm in spec.get("rooms", []):
        ftype = rm.get("floor_type", "porcelanato_bege")
        if ftype == "grama":
            continue
        col = FLOOR_COLORS_MAP.get(ftype, (232, 226, 214, 245))
        draw.rectangle(rect_ss(rm["x1"], rm["y1"], rm["x2"], rm["y2"]), fill=col)

    # 5. Elementos de jardim (deck, piscina, carro, arvores)
    for g in spec.get("garden", []):
        gtype = g.get("type", "")
        if gtype == "deck":
            draw.rectangle(
                rect_ss(g["x1"], g["y1"], g["x2"], g["y2"]),
                fill=(158, 112, 72, 245),
                outline=(118, 82, 50, 255),
                width=ss,
            )
        elif gtype == "pool":
            # Borda atermica + agua turquesa
            r_pool = rect_ss(g["x1"], g["y1"], g["x2"], g["y2"])
            draw.rectangle(r_pool, fill=(228, 224, 212, 255))
            inset = max(2, int(2.2 * ss))
            if r_pool[2] - r_pool[0] > inset * 2 and r_pool[3] - r_pool[1] > inset * 2:
                draw.rectangle(
                    [r_pool[0] + inset, r_pool[1] + inset, r_pool[2] - inset, r_pool[3] - inset],
                    fill=(46, 172, 204, 255),
                )
        elif gtype == "car":
            draw.rounded_rectangle(
                rect_ss(g["x1"], g["y1"], g["x2"], g["y2"]),
                radius=3 * ss,
                fill=(120, 128, 136, 210),
                outline=(80, 86, 92, 230),
                width=1,
            )
        elif gtype == "tree":
            cx, cy, r = g.get("cx", 0), g.get("cy", 0), g.get("r", 0.5)
            p_tl = to_px_ss(cx - r, cy + r)
            p_br = to_px_ss(cx + r, cy - r)
            is_ipe = "ipe" in g.get("name", "").lower() or "amarelo" in g.get("name", "").lower()
            t_col = (224, 184, 52, 235) if is_ipe else (48, 88, 42, 235)
            draw.ellipse([p_tl[0], p_tl[1], p_br[0], p_br[1]], fill=t_col, outline=(32, 58, 28, 220), width=1)

    # 6. Mobiliario simplificado (sutil, para leitura imediata dos ambientes)
    for furn in spec.get("furniture", []):
        if furn.get("is_flat"):
            continue
        draw.rectangle(
            rect_ss(furn["x1"], furn["y1"], furn["x2"], furn["y2"]),
            fill=(165, 152, 136, 130),
            outline=(110, 100, 88, 150),
            width=1,
        )

    # 7. Paredes horizontais e verticais
    for wh in spec.get("walls_h", []):
        t = wh.get("t", 0.15)
        col = (44, 48, 46, 255) if wh.get("is_perimeter") else (26, 28, 28, 255)
        draw.rectangle(rect_ss(wh["x1"], wh["y"], wh["x2"], wh["y"] + t), fill=col)

    for wv in spec.get("walls_v", []):
        t = wv.get("t", 0.15)
        col = (44, 48, 46, 255) if wv.get("is_perimeter") else (26, 28, 28, 255)
        draw.rectangle(rect_ss(wv["x"], wv["y1"], wv["x"] + t, wv["y2"]), fill=col)

    # Reduz de 2x para 1x com antialiasing LANCZOS
    base_img = img_ss.resize((box_w, box_h), Image.Resampling.LANCZOS)

    # Cabecalho "LOCALIZACAO" + indicador Norte "N"
    draw_1x = ImageDraw.Draw(base_img)
    font_hdr = load_font(bold=True, size=10)
    font_n = load_font(bold=True, size=9)
    draw_1x.text((pad_x, 6), "LOCALIZACAO", fill=(216, 182, 134, 255), font=font_hdr)
    draw_1x.text((box_w - pad_x - 10, 6), "N", fill=(200, 195, 185, 220), font=font_n)

    # Indexa comodos por id para busca O(1)
    rooms_by_id = {rm["id"]: rm for rm in spec.get("rooms", [])}

    return {
        "base_img": base_img,
        "lot_w": lot_w,
        "lot_l": lot_l,
        "map_w": map_w,
        "map_h": map_h,
        "pad_x": pad_x,
        "header_h": header_h,
        "footer_h": footer_h,
        "box_w": box_w,
        "box_h": box_h,
        "rooms_by_id": rooms_by_id,
        "house_bounds": hb,
        "font_footer": load_font(bold=True, size=9),
    }


def _metric_to_px(ctx, x, y):
    px = ctx["pad_x"] + (x / ctx["lot_w"]) * ctx["map_w"]
    py = ctx["header_h"] + ((ctx["lot_l"] - y) / ctx["lot_l"]) * ctx["map_h"]
    return (px, py)


def build_minimap_room_layer(ctx, active_room_id):
    """
    Gera (e pode ser cacheado por room_id) o overlay do mini-mapa com o comodo ativo
    destacado em dourado/amarelo translucido + borda brilhante e legenda no rodape.
    """
    img = ctx["base_img"].copy()
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    label_text = "VISTA GERAL"
    rm = ctx["rooms_by_id"].get(active_room_id) if active_room_id else None

    if rm is not None:
        p1 = _metric_to_px(ctx, rm["x1"], rm["y2"])
        p2 = _metric_to_px(ctx, rm["x2"], rm["y1"])
        rx1, ry1 = min(p1[0], p2[0]), min(p1[1], p2[1])
        rx2, ry2 = max(p1[0], p2[0]), max(p1[1], p2[1])

        # Destaque dourado translucido + borda brilhante 2px
        draw.rectangle(
            [rx1, ry1, rx2, ry2],
            fill=(255, 196, 64, 115),
            outline=(255, 215, 0, 255),
            width=2,
        )
        label_text = rm.get("name", active_room_id.upper())
    elif ctx.get("house_bounds"):
        hb = ctx["house_bounds"]
        p1 = _metric_to_px(ctx, hb["x_min"], hb["y_max"])
        p2 = _metric_to_px(ctx, hb["x_max"], hb["y_min"])
        draw.rectangle(
            [min(p1[0], p2[0]), min(p1[1], p2[1]), max(p1[0], p2[0]), max(p1[1], p2[1])],
            fill=(255, 196, 64, 55),
            outline=(255, 215, 0, 230),
            width=2,
        )

    # Nome do ambiente ativo no rodape da caixa do mini-mapa
    if len(label_text) > 22:
        label_text = label_text[:21] + "."
    font_f = ctx["font_footer"]
    bbox = draw.textbbox((0, 0), label_text, font=font_f)
    tw = bbox[2] - bbox[0]
    tx = max(6, (ctx["box_w"] - tw) // 2)
    ty = ctx["header_h"] + ctx["map_h"] + 5
    draw.text((tx, ty), label_text, fill=(255, 224, 128, 255), font=font_f)

    return Image.alpha_composite(img, overlay)


def build_minimap_overlay(spec, active_room_id, cam_xy=None, target_xy=None, base_ctx=None, room_cache=None):
    """
    Retorna a imagem RGBA pronta do Mini-Mapa para o canto superior direito,
    destacando 'active_room_id' e desenhando o ponto + cone de visao da camera
    (cam_xy -> target_xy) em tempo real.
    """
    ctx = base_ctx if base_ctx is not None else build_minimap_base(spec)

    cache_key = active_room_id or "__all__"
    if room_cache is not None:
        if cache_key not in room_cache:
            room_cache[cache_key] = build_minimap_room_layer(ctx, active_room_id)
        img = room_cache[cache_key].copy()
    else:
        img = build_minimap_room_layer(ctx, active_room_id)

    if cam_xy is not None and target_xy is not None:
        cx_raw, cy_raw = _metric_to_px(ctx, cam_xy[0], cam_xy[1])
        tx_raw, ty_raw = _metric_to_px(ctx, target_xy[0], target_xy[1])

        # Direcao real antes do clamp
        dx = tx_raw - cx_raw
        dy = ty_raw - cy_raw
        angle = math.atan2(dy, dx)

        # Clamp suave para manter o marcador visivel dentro da moldura mesmo em takes externos
        min_x = ctx["pad_x"] + 5
        max_x = ctx["pad_x"] + ctx["map_w"] - 5
        min_y = ctx["header_h"] + 5
        max_y = ctx["header_h"] + ctx["map_h"] - 5
        cx = max(min_x, min(max_x, cx_raw))
        cy = max(min_y, min(max_y, cy_raw))

        cam_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        cdraw = ImageDraw.Draw(cam_layer)

        # Cone de visao (FOV ~52 graus)
        fov_half = math.radians(26.0)
        cone_len = 24.0
        p_left = (cx + math.cos(angle - fov_half) * cone_len, cy + math.sin(angle - fov_half) * cone_len)
        p_right = (cx + math.cos(angle + fov_half) * cone_len, cy + math.sin(angle + fov_half) * cone_len)
        cdraw.polygon([(cx, cy), p_left, p_right], fill=(255, 232, 110, 105))

        # Seta central de direcao
        p_tip = (cx + math.cos(angle) * 14.0, cy + math.sin(angle) * 14.0)
        cdraw.line([(cx, cy), p_tip], fill=(255, 245, 200, 230), width=2)

        # Ponto da camera (halo branco + nucleo vermelho)
        cdraw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(255, 255, 255, 245))
        cdraw.ellipse([cx - 3.3, cy - 3.3, cx + 3.3, cy + 3.3], fill=(235, 52, 42, 255))

        img = Image.alpha_composite(img, cam_layer)

    return img


def apply_hud_and_minimap(frame_rgb, shot, minimap_rgba, project_header, fonts, bar_h=50):
    """
    Aplica barras Widescreen Letterbox (superior e inferior), tipografia minimalista
    e o Mini-Mapa no canto superior direito sobre um frame RGB.
    """
    w, h = frame_rgb.size
    font_title, font_sub = fonts

    # Composicao do mini-mapa no canto superior direito (rgba -> rgb)
    frame_rgba = frame_rgb.convert("RGBA")
    mm_x = w - minimap_rgba.width - 20
    mm_y = bar_h + 14
    frame_rgba.alpha_composite(minimap_rgba, dest=(mm_x, mm_y))

    out_rgb = frame_rgba.convert("RGB")
    draw = ImageDraw.Draw(out_rgb)

    # Barras Letterbox superior e inferior
    draw.rectangle([0, 0, w, bar_h], fill=(14, 17, 16))
    draw.rectangle([0, h - bar_h, w, h], fill=(14, 17, 16))
    draw.line([(0, h - bar_h), (w, h - bar_h)], fill=(196, 154, 108), width=2)
    draw.line([(0, bar_h), (w, bar_h)], fill=(60, 55, 48), width=1)

    draw.text((28, 16), project_header, fill=(185, 178, 166), font=font_sub)
    draw.text((28, h - bar_h + 8), shot["title"], fill=(245, 240, 232), font=font_title)
    draw.text((28, h - bar_h + 30), shot["subtitle"], fill=(196, 154, 108), font=font_sub)

    return out_rgb


def ken_burns_zoom(img_rgb, scale):
    """
    Aplica um zoom suave centralizado (Ken Burns) sem alterar a resolucao final (W x H).
    """
    if scale <= 1.0005:
        return img_rgb
    w, h = img_rgb.size
    crop_w = w / scale
    crop_h = h / scale
    left = (w - crop_w) * 0.5
    top = (h - crop_h) * 0.5
    cropped = img_rgb.crop((left, top, left + crop_w, top + crop_h))
    return cropped.resize((w, h), Image.Resampling.BILINEAR)


def open_ffmpeg_pipe(out_mp4, width, height, fps=24):
    cmd = [
        "ffmpeg",
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{width}x{height}",
        "-r", str(fps),
        "-i", "-",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        out_mp4,
    ]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def _lerp2(p1, p2, t):
    return (p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t)


def _eval_shot_pose(shot, local_i):
    """
    Calcula a posicao exata (cam_xy, targ_xy) da camera no frame local_i do take,
    sincronizada 1:1 com a curva do Blender (slider, human_entry_pan e orbit_360).
    """
    n_f = shot["frames"]
    t_norm = local_i / float(max(1, n_f - 1))
    t_ease = 0.5 - 0.5 * math.cos(math.pi * t_norm)
    motion = shot.get("motion", "slider")

    if motion == "orbit_360":
        oc = shot["orbit_center"]
        rx = float(shot["orbit_radius_x"])
        ry = float(shot["orbit_radius_y"])
        a0 = math.radians(float(shot["angle_start_deg"]))
        a1 = math.radians(float(shot["angle_end_deg"]))
        t_orb = 0.75 * t_norm + 0.25 * t_ease
        ang = a0 + (a1 - a0) * t_orb
        cam_xy = (oc[0] + rx * math.cos(ang), oc[1] + ry * math.sin(ang))
        targ_xy = (oc[0], oc[1])
        return cam_xy, targ_xy

    if motion == "human_entry_pan":
        def ease(u):
            u = max(0.0, min(1.0, u))
            return 0.5 - 0.5 * math.cos(math.pi * u)

        c_out = shot["cam_out"]
        c_in = shot["cam_in"]
        t_center = shot["targ_center"]
        t_left = shot["targ_left"]
        t_right = shot["targ_right"]

        if t_norm <= 0.40:
            cam_xy = _lerp2(c_out, c_in, ease(t_norm / 0.40))
            targ_xy = (t_center[0], t_center[1])
        elif t_norm <= 0.70:
            cam_xy = (c_in[0], c_in[1])
            targ_xy = _lerp2(t_center, t_left, ease((t_norm - 0.40) / 0.30))
        else:
            cam_xy = (c_in[0], c_in[1])
            targ_xy = _lerp2(t_left, t_right, ease((t_norm - 0.70) / 0.30))
        return cam_xy, targ_xy

    cam_xy = _lerp2(shot["cam_start"], shot["cam_end"], t_ease)
    targ_xy = _lerp2(shot["targ_start"], shot["targ_end"], t_ease)
    return cam_xy, targ_xy


def resolve_shot_frame_path(cache_dir, shot, frame_num):
    """Resolve frame_XXXX.jpg dentro da subpasta da area (renders/<NN>_<area>/video_frames) com fallback legado."""
    fname = f"frame_{frame_num:04d}.jpg"
    frames_dir = shot.get("frames_dir") if isinstance(shot, dict) else None
    if frames_dir:
        candidate = os.path.join(cache_dir, frames_dir, fname)
        if os.path.exists(candidate):
            return candidate
    folder = shot.get("folder") if isinstance(shot, dict) else None
    if folder:
        candidate = os.path.join(cache_dir, folder, "video_frames", fname)
        if os.path.exists(candidate):
            return candidate
    return os.path.join(cache_dir, fname)


def compose_video_01_apresentacao(
    cache_dir, spec, shots, out_mp4, base_ctx, room_cache, project_header, fonts, fps=24, hold_seconds=4.0
):
    """
    Video 1: Apresentacao Pausada (4s = 96 quadros @ 24 FPS por comodo) + Orbita 360° Final.
    - Para comodos (slider): reutiliza o quadro central do cache 3D com Ken Burns sutil (1.00 -> 1.04).
    - Para o take final 'orbit_360': reproduz a animacao real completa de 360° sobre a casa
      com o Mini-Mapa girando em tempo real.
    - Transicao cross-dissolve suave de 0.5s (12 frames) entre todos os takes.
    """
    first_shot = shots[0] if shots else {}
    first_img = Image.open(resolve_shot_frame_path(cache_dir, first_shot, 1)).convert("RGB")
    w, h = first_img.size
    hold_frames = int(round(hold_seconds * fps))  # 96 frames = 4.0s
    xfade_frames = min(12, hold_frames // 4)      # 12 frames = 0.5s

    # Prepara os metadados e frames de cada take
    take_entries = []
    curr_f = 1
    for s in shots:
        n_f = s["frames"]
        is_orbit = s.get("motion") == "orbit_360"
        if is_orbit:
            take_entries.append({
                "shot": s,
                "is_orbit": True,
                "start_f": curr_f,
                "dur_frames": n_f,
            })
        else:
            mid_local = int(n_f * 0.45) if s.get("motion") == "human_entry_pan" else (n_f // 2)
            mid_f = curr_f + mid_local
            fp = resolve_shot_frame_path(cache_dir, s, mid_f)
            img_mid = Image.open(fp).convert("RGB")
            cam_mid, targ_mid = _eval_shot_pose(s, mid_local)
            mm_rgba = build_minimap_overlay(
                spec,
                s.get("room_id"),
                cam_xy=cam_mid,
                target_xy=targ_mid,
                base_ctx=base_ctx,
                room_cache=room_cache,
            )
            take_entries.append({
                "shot": s,
                "is_orbit": False,
                "img_mid": img_mid,
                "mm_rgba": mm_rgba,
                "dur_frames": hold_frames,
            })
        curr_f += n_f

    def render_entry_frame(entry, local_i, fade_mul=1.0):
        s = entry["shot"]
        dur_f = entry["dur_frames"]
        clamped_i = max(0, min(dur_f - 1, local_i))
        if entry["is_orbit"]:
            fp = resolve_shot_frame_path(cache_dir, s, entry["start_f"] + clamped_i)
            img = Image.open(fp).convert("RGB")
            if fade_mul < 0.999:
                img = Image.eval(img, lambda px: int(px * fade_mul))
            cam_xy, targ_xy = _eval_shot_pose(s, clamped_i)
            mm_rgba = build_minimap_overlay(
                spec,
                s.get("room_id"),
                cam_xy=cam_xy,
                target_xy=targ_xy,
                base_ctx=base_ctx,
                room_cache=room_cache,
            )
            return apply_hud_and_minimap(img, s, mm_rgba, project_header, fonts)
        else:
            t = clamped_i / float(max(1, dur_f - 1))
            zoomed = ken_burns_zoom(entry["img_mid"], 1.0 + 0.04 * t)
            if fade_mul < 0.999:
                zoomed = Image.eval(zoomed, lambda px: int(px * fade_mul))
            return apply_hud_and_minimap(zoomed, s, entry["mm_rgba"], project_header, fonts)

    proc = open_ffmpeg_pipe(out_mp4, w, h, fps=fps)
    total_written = 0

    try:
        num_takes = len(take_entries)
        for idx, entry in enumerate(take_entries):
            next_entry = take_entries[idx + 1] if idx + 1 < num_takes else None
            dur_f = entry["dur_frames"]
            # Se o take anterior ja fez crossfade para este, pula os xfade_frames iniciais ja exibidos
            start_local = xfade_frames if idx > 0 else 0
            end_local = dur_f - xfade_frames if next_entry else dur_f

            for local_i in range(start_local, end_local):
                fade = 1.0
                if idx == 0 and local_i < 8:
                    fade = (local_i + 1) / 8.0
                elif idx == num_takes - 1 and local_i >= end_local - 12:
                    fade = (end_local - local_i) / 12.0

                framed = render_entry_frame(entry, local_i, fade_mul=fade)
                proc.stdin.write(framed.tobytes())
                total_written += 1

            # Cross-dissolve suave (0.5s = 12 frames) entre este take e o proximo
            if next_entry is not None:
                for x_i in range(xfade_frames):
                    alpha = (x_i + 1) / float(xfade_frames + 1)
                    frame_a = render_entry_frame(entry, end_local + x_i)
                    frame_b = render_entry_frame(next_entry, x_i)
                    blended = Image.blend(frame_a, frame_b, alpha)
                    proc.stdin.write(blended.tobytes())
                    total_written += 1

        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="ignore")
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg falhou no Video 1 (codigo {ret}): {stderr[-500:]}")
    finally:
        if proc.poll() is None:
            proc.kill()

    dur = total_written / float(fps)
    print(f"[OK] Video 01 (Apresentacao 4s/comodo + 360° Final, {total_written} frames, {dur:.1f}s) salvo em: {out_mp4}")


def compose_video_02_tour_cinema(
    cache_dir, spec, shots, out_mp4, base_ctx, room_cache, project_header, fonts, fps=24
):
    """
    Video 2: Tour Caminhada Cinematografico (24 FPS reais nativos) + Orbita 360° Final.
    - Usa todos os 1.182 quadros 3D limpos do cache em movimento continuo.
    - Mini-Mapa Dinamico no canto superior direito com o comodo destacado e
      ponto/cone de visao da camera acompanhando o trajeto exato (incluindo o giro 360°) em tempo real.
    """
    first_shot = shots[0] if shots else {}
    first_img = Image.open(resolve_shot_frame_path(cache_dir, first_shot, 1)).convert("RGB")
    w, h = first_img.size

    proc = open_ffmpeg_pipe(out_mp4, w, h, fps=fps)
    total_written = 0

    try:
        curr_f = 1
        for s in shots:
            n_f = s["frames"]
            room_id = s.get("room_id")

            for local_i in range(n_f):
                fp = resolve_shot_frame_path(cache_dir, s, curr_f)
                img = Image.open(fp).convert("RGB")

                # Posicao exata da camera neste frame (slider ou orbit_360)
                cam_xy, targ_xy = _eval_shot_pose(s, local_i)

                # Fade sutil nas transicoes de take
                fade = 1.0
                if local_i < 6:
                    fade = (local_i + 1) / 6.0
                elif local_i >= n_f - 6:
                    fade = (n_f - local_i) / 6.0
                if fade < 0.999:
                    img = Image.eval(img, lambda px: int(px * fade))

                mm_rgba = build_minimap_overlay(
                    spec,
                    room_id,
                    cam_xy=cam_xy,
                    target_xy=targ_xy,
                    base_ctx=base_ctx,
                    room_cache=room_cache,
                )
                framed = apply_hud_and_minimap(img, s, mm_rgba, project_header, fonts)
                proc.stdin.write(framed.tobytes())

                curr_f += 1
                total_written += 1

        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="ignore")
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg falhou no Video 2 (codigo {ret}): {stderr[-500:]}")
    finally:
        if proc.poll() is None:
            proc.kill()

    dur = total_written / float(fps)
    print(f"[OK] Video 02 (Tour Caminhada Cinema + 360° Final, {total_written} frames 3D reais, {dur:.1f}s) salvo em: {out_mp4}")


def compose_both_videos(spec_path, cache_dir, out_dir):
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    meta_path = os.path.join(cache_dir, "shots_meta.json")
    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)

    shots = meta["shots"]
    fps = int(meta.get("fps", 24))

    os.makedirs(out_dir, exist_ok=True)
    out_v1 = os.path.join(out_dir, "09_VID_apresentacao_ambientes.mp4")
    out_v2 = os.path.join(out_dir, "10_VID_tour_virtual_cinema.mp4")

    proj_name = spec.get("project_name", "PROJETO ARQUITETONICO RESIDENCIAL").upper()
    project_header = f"ARQUITETURA & PAISAGISMO  |  {proj_name}"
    if len(project_header) > 95:
        project_header = project_header[:92] + "..."

    fonts = (load_font(bold=True, size=19), load_font(bold=False, size=13))

    # Pre-renderiza a base do Mini-Mapa 1 unica vez e inicializa cache de comodos em memoria
    base_ctx = build_minimap_base(spec)
    room_cache = {}

    print("[INFO] Compondo Video 01 (Apresentacao Pausada 4s/comodo + Mini-Mapa)...")
    compose_video_01_apresentacao(
        cache_dir, spec, shots, out_v1, base_ctx, room_cache, project_header, fonts, fps=fps, hold_seconds=4.0
    )

    print("[INFO] Compondo Video 02 (Tour Caminhada Cinema 24 FPS + Mini-Mapa Dinamico)...")
    compose_video_02_tour_cinema(
        cache_dir, spec, shots, out_v2, base_ctx, room_cache, project_header, fonts, fps=fps
    )

    return out_v1, out_v2


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Uso: python compose_videos.py <project_spec.json> <_render_cache_3d> <pasta_saida>")
        sys.exit(1)
    compose_both_videos(sys.argv[1], sys.argv[2], sys.argv[3])
