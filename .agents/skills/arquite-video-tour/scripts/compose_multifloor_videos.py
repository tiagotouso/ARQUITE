import json
import math
import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont


def load_font(size):
    for p in ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def make_minimap(plan_path, max_h=215):
    im = Image.open(plan_path).convert("RGBA")
    w, h = im.size
    im = im.crop((int(w * 0.08), int(h * 0.06), int(w * 0.92), int(h * 0.92)))
    ratio = max_h / float(im.height)
    nw = int(im.width * ratio)
    im = im.resize((nw, max_h), Image.Resampling.LANCZOS)
    pad = 8
    card = Image.new("RGBA", (nw + pad * 2, max_h + pad * 2 + 22), (16, 20, 26, 212))
    card.paste(im, (pad, pad + 20), im)
    return card, (pad, pad + 20, nw, max_h)


def overlay_hud(frame_im, title, subtitle, mm_card, mm_label, cam_xy=None, cam_txy=None, mm_box=None, lot_w=10.0, lot_l=25.0):
    im = frame_im.convert("RGBA")
    W, H = im.size

    # Bottom cinematic bar
    bar_h = 64
    bar = Image.new("RGBA", (W, bar_h), (12, 16, 22, 200))
    im.alpha_composite(bar, (0, H - bar_h))
    draw = ImageDraw.Draw(im)
    f_title = load_font(23)
    f_sub = load_font(15)
    draw.text((28, H - bar_h + 10), title, font=f_title, fill=(246, 243, 236, 255))
    draw.text((28, H - bar_h + 39), subtitle, font=f_sub, fill=(196, 202, 210, 238))

    # Top-right Mini-Map
    mx = W - mm_card.width - 20
    my = 18
    mm_copy = mm_card.copy()
    mdraw = ImageDraw.Draw(mm_copy)
    f_mm = load_font(12)
    mdraw.text((10, 4), mm_label, font=f_mm, fill=(240, 216, 168, 255))

    if cam_xy is not None and mm_box is not None:
        ox, oy, mw, mh = mm_box
        # Clamp camera marker smoothly inside minimap margins (even for exterior/360 shots)
        cx = max(0.3, min(lot_w - 0.3, cam_xy[0]))
        cy = max(0.3, min(lot_l - 0.3, cam_xy[1]))
        px = ox + int((cx / lot_w) * mw)
        py = oy + int((1.0 - cy / lot_l) * mh)
        if cam_txy is not None:
            dx = cam_txy[0] - cam_xy[0]
            dy = cam_txy[1] - cam_xy[1]
            ang = math.atan2(-dy, dx)
            r = 26
            p1 = (px + int(r * math.cos(ang - 0.45)), py + int(r * math.sin(ang - 0.45)))
            p2 = (px + int(r * math.cos(ang + 0.45)), py + int(r * math.sin(ang + 0.45)))
            mdraw.polygon([(px, py), p1, p2], fill=(255, 198, 64, 150))
            # Crisp directional indicator line
            tip = (px + int((r + 4) * math.cos(ang)), py + int((r + 4) * math.sin(ang)))
            mdraw.line([(px, py), tip], fill=(255, 224, 112, 240), width=2)
        mdraw.ellipse((px - 5, py - 5, px + 5, py + 5), fill=(255, 68, 52, 255), outline=(255, 255, 255, 255), width=2)

    im.alpha_composite(mm_copy, (mx, my))
    return im.convert("RGB")


def ken_burns_subpixel(im, zoom):
    """Subpixel-accurate AFFINE zoom (floating-point BICUBIC) — eliminates 100% of vertical/horizontal 1px jitter."""
    W, H = im.size
    inv_z = 1.0 / zoom
    tx = (W * (1.0 - inv_z)) * 0.5
    ty = (H * (1.0 - inv_z)) * 0.5
    return im.transform((W, H), Image.Transform.AFFINE, (inv_z, 0.0, tx, 0.0, inv_z, ty), resample=Image.Resampling.BICUBIC)


def stream_slides_to_ffmpeg(proc, slides, proj_dir, mm_terreo, box_t, mm_sup, box_s, fps=24, dur_slide=3.0):
    n_slide = int(round(dur_slide * fps))
    for item in slides:
        rel, title, sub, fl, cam_xy, cam_txy = item
        p = os.path.join(proj_dir, rel)
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
        mm_card = mm_terreo if fl == "terreo" else mm_sup
        mm_box = box_t if fl == "terreo" else box_s
        mm_lbl = "PLANTA 1o PISO (TERREO)" if fl == "terreo" else "PLANTA 2o PISO (SUPERIOR)"
        for k in range(n_slide):
            u = k / float(max(1, n_slide - 1))
            zoom = 1.0 + 0.04 * u
            crop = ken_burns_subpixel(im, zoom)
            out_im = overlay_hud(crop, title, sub, mm_card, mm_lbl, cam_xy=cam_xy, cam_txy=cam_txy, mm_box=mm_box)
            proc.stdin.write(out_im.tobytes())


def stream_cache_frames_to_ffmpeg(proc, frames_meta, cache_dir, mm_terreo, box_t, mm_sup, box_s):
    for m in frames_meta:
        p = os.path.join(cache_dir, m["file"])
        im = Image.open(p).convert("RGB")
        fl = m["floor"]
        mm_card = mm_terreo if fl == "terreo" else mm_sup
        mm_box = box_t if fl == "terreo" else box_s
        mm_lbl = "1o PISO (TERREO)" if fl == "terreo" else "2o PISO (SUPERIOR)"
        out_im = overlay_hud(
            im, m["title"], m["subtitle"], mm_card, mm_lbl,
            cam_xy=(m["x"], m["y"]), cam_txy=(m["tx"], m["ty"]), mm_box=mm_box
        )
        proc.stdin.write(out_im.tobytes())


def start_ffmpeg_pipe(out_mp4, fps=24):
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", "1280x720", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
        "-movflags", "+faststart", out_mp4
    ]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def compose_all(proj_dir, cache_dir):
    with open(os.path.join(cache_dir, "tour_meta.json"), "r", encoding="utf-8") as f:
        meta = json.load(f)

    hum_terreo = os.path.join(proj_dir, "04_ARQ_planta_humanizada.png")
    if not os.path.exists(hum_terreo):
        hum_terreo = os.path.join(proj_dir, "Planta_Humanizada.png")
    mm_terreo, box_t = make_minimap(hum_terreo)
    sup_plan = os.path.join(proj_dir, "pavimento_superior", "04_ARQ_planta_humanizada_superior.png")
    if not os.path.exists(sup_plan):
        sup_plan = os.path.join(proj_dir, "pavimento_superior", "Planta_Humanizada_Superior.png")
    mm_sup, box_s = make_minimap(sup_plan) if os.path.exists(sup_plan) else (mm_terreo, box_t)

    # 1. Opening Facade Photos with camera orientation on Mini-Map (Mandatory first section in BOTH videos)
    facade_slides = [
        ("fachada/Fachada_02_Centro_Manha.png", "FACHADA PRINCIPAL — MANHA", "Sobrado Moderno em Tijolinho Aparente e Muro de Bloco de Cimento (10x25m)", "terreo", (5.0, 0.4), (5.0, 6.5)),
        ("fachada/Fachada_04_Esquerda_Tarde.png", "FACHADA 3/4 — TARDE (GOLDEN HOUR)", "Varanda em Balanco, Garagem 2 Carros e Recuos de 1,50m", "terreo", (0.8, 0.4), (5.0, 6.5)),
        ("fachada/Fachada_07_Esquerda_Noite.png", "FACHADA CENICA — NOITE", "Iluminacao Arquitetonica 3000K + Plafons LED 4000K na Garagem", "terreo", (0.8, 0.4), (5.0, 6.5)),
    ]

    # 2. Floor 1 (Terreo) & Floor 2 (Superior) Presentation Slides with exact camera pos + target orientation
    floor1_slides = [
        ("renders/04_Sala_Estar_Jantar_Terreo.png", "1o PISO — SALA DE ESTAR E JANTAR", "Conceito Aberto Integrado com Escada Moderna em U", "terreo", (2.4, 7.2), (6.4, 9.0)),
        ("renders/05_Cozinha_Integrada_Terreo.png", "1o PISO — COZINHA INTEGRADA", "Ilha Gourmet, Bancada em L e Acesso a Area Gourmet", "terreo", (4.7, 15.2), (2.2, 12.2)),
        ("renders/06_Area_Gourmet_Terreo.png", "1o PISO — AREA GOURMET", "Churrasqueira, Mesa Gourmet e Pergolado em Madeira", "terreo", (1.9, 19.1), (5.8, 17.0)),
        ("renders/02_Area_Lazer_Piscina_Gourmet.png", "1o PISO — PISCINA, LAZER E BANHO LAZER", "Deck Madeira Cumaru, Piscina e Banheiro Independente", "terreo", (8.1, 23.1), (3.6, 18.2)),
    ]
    floor2_slides = [
        ("renders/07_Suite_Master_Superior.png", "2o PISO — SUITE MASTER (CASAL)", "Cama Queen, Varanda Panoramica e Tijolinho Aparente", "superior", (5.35, 9.85), (2.6, 8.2)),
        ("renders/08_Closet_Master_Superior.png", "2o PISO — CLOSET MASTER", "Marcenaria Aberta em L com Divisorias, Maleiro e Cabideiros", "superior", (6.20, 8.25), (7.9, 7.1)),
        ("renders/09_Banho_Master_Superior.png", "2o PISO — BANHEIRO SUITE MASTER", "Bancada Ampla, Box de Vidro Temperado e Ventilacao Natural", "superior", (6.20, 8.95), (7.7, 9.75)),
        ("renders/10_Suite_02_Superior.png", "2o PISO — SUITE 02", "Conforto e Privacidade com Banheiro Exclusivo", "superior", (4.50, 10.65), (2.55, 12.15)),
        ("renders/11_Quarto_Solteiro_01_Superior.png", "2o PISO — QUARTO DE SOLTEIRO 01", "Cama, Escrivaninha de Estudos e Guarda-Roupa Planejado", "superior", (4.55, 16.05), (2.35, 17.85)),
        ("renders/12_Quarto_Solteiro_02_Superior.png", "2o PISO — QUARTO DE SOLTEIRO 02", "Layout Simetrico com Vista para a Area de Lazer", "superior", (5.45, 16.05), (7.55, 17.85)),
    ]

    walk_p1 = [m for m in meta if m["phase"] == "walk_p1"]
    walk_p2 = [m for m in meta if m["phase"] == "walk_p2"]
    orbit_p1 = [m for m in meta if m["phase"] == "orbit_360_p1"]
    orbit_p2 = [m for m in meta if m["phase"] == "orbit_360_p2"]
    orbit_roof = [m for m in meta if m["phase"] == "orbit_360_roof"]
    final_return = [m for m in meta if m["phase"] == "final_front_slowmo"]

    # === VIDEO 01: APRESENTACAO (Fachada -> 1o Piso -> 2o Piso -> 360 P1 -> 360 P2 -> 360 Telhado -> SlowMo Frente) ===
    v1_path = os.path.join(proj_dir, "09_VID_apresentacao_ambientes.mp4")
    p1 = start_ffmpeg_pipe(v1_path, fps=24)
    stream_slides_to_ffmpeg(p1, facade_slides, proj_dir, mm_terreo, box_t, mm_sup, box_s, fps=24, dur_slide=3.0)
    stream_slides_to_ffmpeg(p1, floor1_slides, proj_dir, mm_terreo, box_t, mm_sup, box_s, fps=24, dur_slide=3.5)
    stream_slides_to_ffmpeg(p1, floor2_slides, proj_dir, mm_terreo, box_t, mm_sup, box_s, fps=24, dur_slide=3.5)
    stream_cache_frames_to_ffmpeg(p1, orbit_p1, cache_dir, mm_terreo, box_t, mm_sup, box_s)
    stream_cache_frames_to_ffmpeg(p1, orbit_p2, cache_dir, mm_terreo, box_t, mm_sup, box_s)
    stream_cache_frames_to_ffmpeg(p1, orbit_roof, cache_dir, mm_terreo, box_t, mm_sup, box_s)
    stream_cache_frames_to_ffmpeg(p1, final_return, cache_dir, mm_terreo, box_t, mm_sup, box_s)
    p1.stdin.close()
    p1.wait()
    if p1.returncode != 0:
        sys.exit(p1.returncode)
    print("[OK] 09_VID_apresentacao_ambientes.mp4 concluido!")

    # === VIDEO 02: TOUR CINEMA (Fachada -> Tour 1o Piso -> Tour 2o Piso -> 360 P1 -> 360 P2 -> 360 Telhado -> SlowMo Frente) ===
    v2_path = os.path.join(proj_dir, "10_VID_tour_virtual_cinema.mp4")
    p2 = start_ffmpeg_pipe(v2_path, fps=24)
    stream_slides_to_ffmpeg(p2, facade_slides, proj_dir, mm_terreo, box_t, mm_sup, box_s, fps=24, dur_slide=2.5)
    stream_cache_frames_to_ffmpeg(p2, walk_p1, cache_dir, mm_terreo, box_t, mm_sup, box_s)
    stream_cache_frames_to_ffmpeg(p2, walk_p2, cache_dir, mm_terreo, box_t, mm_sup, box_s)
    stream_cache_frames_to_ffmpeg(p2, orbit_p1, cache_dir, mm_terreo, box_t, mm_sup, box_s)
    stream_cache_frames_to_ffmpeg(p2, orbit_p2, cache_dir, mm_terreo, box_t, mm_sup, box_s)
    stream_cache_frames_to_ffmpeg(p2, orbit_roof, cache_dir, mm_terreo, box_t, mm_sup, box_s)
    stream_cache_frames_to_ffmpeg(p2, final_return, cache_dir, mm_terreo, box_t, mm_sup, box_s)
    p2.stdin.close()
    p2.wait()
    if p2.returncode != 0:
        sys.exit(p2.returncode)
    print("[OK] 10_VID_tour_virtual_cinema.mp4 concluido!")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: py -3 compose_multifloor_videos.py <pasta_projeto> <pasta_cache_3d>")
        sys.exit(1)
    compose_all(sys.argv[1], sys.argv[2])
