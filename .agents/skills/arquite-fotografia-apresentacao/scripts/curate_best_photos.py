"""
Curadoria Fotografica Automatizada, Pos-Processamento Editorial Sutil e Geracao da Pasta
'portfolio' + Prancha Editorial Resumo (PNG) + Portfolio HTML Interativo.
"""

import base64
import glob
import json
import os
import shutil
import sys
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw, ImageFont


def score_architectural_photo(img_path):
    """
    Avalia a qualidade fotografica de um render arquitetonico (0 a 100):
      - Equilibrio de exposicao (penaliza fotos muito escuras ou estouradas)
      - Nitidez e riqueza de detalhes (variancia de gradiente/bordas - descarta paredes lisas!)
      - Riqueza cromatica (desvio padrao entre canais RGB)
    """
    try:
        im = Image.open(img_path).convert("RGB")
    except Exception:
        return -1.0

    arr = np.asarray(im, dtype=np.float32) / 255.0
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

    mean_lum = float(np.mean(lum))
    std_lum = float(np.std(lum))

    # Gradiente espacial (detalhe arquitetonico vs parede vazia)
    gx = np.abs(np.diff(lum, axis=1))
    gy = np.abs(np.diff(lum, axis=0))
    edge_density = float(np.mean(gx) + np.mean(gy))

    # Riqueza de cor
    color_spread = float(np.std(arr[:, :, 0] - arr[:, :, 1]) + np.std(arr[:, :, 1] - arr[:, :, 2]))

    # Fotos noturnas de fachada tem media mais baixa mas alto contraste de luzes
    is_night = "noite" in os.path.basename(img_path).lower()
    if is_night:
        exp_score = max(0.0, 1.0 - abs(mean_lum - 0.24) * 2.2)
    else:
        exp_score = max(0.0, 1.0 - abs(mean_lum - 0.52) * 1.8)

    detail_score = min(1.0, edge_density * 18.0)
    contrast_score = min(1.0, std_lum * 4.2)
    color_score = min(1.0, color_spread * 4.5)

    total = (exp_score * 32.0) + (detail_score * 36.0) + (contrast_score * 18.0) + (color_score * 14.0)
    return round(total, 2)


def apply_editorial_polish(src_path, dst_path):
    """Aplica micro-contraste, nitidez editorial suave e salva em alta qualidade."""
    im = Image.open(src_path).convert("RGB")
    im = ImageEnhance.Contrast(im).enhance(1.04)
    im = ImageEnhance.Color(im).enhance(1.04)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=45, threshold=2))
    im.save(dst_path, "PNG", optimize=True)


def build_editorial_board(selected_items, spec, out_board_path):
    """Cria uma Prancha Executiva 4K (2400x1500) com as 6 melhores imagens + cabeçalho do projeto."""
    W, H = 2400, 1500
    board = Image.new("RGB", (W, H), (244, 241, 234))
    draw = ImageDraw.Draw(board)

    # Header escuro elegante
    draw.rectangle([0, 0, W, 130], fill=(24, 32, 28))
    proj_name = spec.get("project_name", "PROJETO ARQUITETÔNICO RESIDENCIAL").upper()
    lot = spec.get("lot", {"width": 10.0, "length": 20.0})
    sub_txt = f"PORTFÓLIO DE APRESENTAÇÃO AO CLIENTE  |  TERRENO: {lot.get('width', 10):.1f}m x {lot.get('length', 20):.1f}m ({lot.get('width', 10)*lot.get('length', 20):.0f} m²)"

    try:
        f_title = ImageFont.truetype("arialbd.ttf", 34)
        f_sub = ImageFont.truetype("arial.ttf", 21)
        f_cap = ImageFont.truetype("arialbd.ttf", 20)
    except Exception:
        f_title = f_sub = f_cap = ImageFont.load_default()

    draw.text((48, 28), proj_name[:72], fill=(245, 240, 230), font=f_title)
    draw.text((48, 78), sub_txt, fill=(198, 168, 118), font=f_sub)

    # Grid 3x2 com as 6 principais imagens
    grid_items = [it for it in selected_items if os.path.exists(it["dst"])][:6]
    cols, rows = 3, 2
    pad = 36
    cell_w = (W - pad * (cols + 1)) // cols
    cell_h = (H - 150 - pad * (rows + 1)) // rows

    for idx, it in enumerate(grid_items):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * (cell_w + pad)
        y0 = 145 + pad + r * (cell_h + pad)

        # Sombra e moldura
        draw.rectangle([x0 + 6, y0 + 6, x0 + cell_w + 6, y0 + cell_h + 6], fill=(210, 205, 195))
        draw.rectangle([x0, y0, x0 + cell_w, y0 + cell_h], fill=(255, 255, 255), outline=(185, 178, 166), width=2)

        im = Image.open(it["dst"]).convert("RGB")
        img_h = cell_h - 48
        im_ratio = im.width / max(1, im.height)
        target_ratio = (cell_w - 16) / max(1, img_h - 12)
        if im_ratio > target_ratio:
            nw = cell_w - 16
            nh = int(nw / im_ratio)
        else:
            nh = img_h - 12
            nw = int(nh * im_ratio)
        im_resized = im.resize((max(1, nw), max(1, nh)), Image.Resampling.LANCZOS)
        ox = x0 + (cell_w - nw) // 2
        oy = y0 + 8 + (img_h - nh) // 2
        board.paste(im_resized, (ox, oy))

        # Legenda
        draw.rectangle([x0, y0 + cell_h - 42, x0 + cell_w, y0 + cell_h], fill=(32, 40, 36))
        draw.text((x0 + 16, y0 + cell_h - 33), f"{it['title']}  (Score Editorial: {it['score']:.1f})", fill=(242, 238, 230), font=f_cap)

    board.save(out_board_path, "PNG", optimize=True)


def build_html_portfolio(selected_items, spec, out_html_path):
    """Gera uma Galeria HTML5 Interativa Autocontida (com imagens relativas na mesma pasta) para apresentacao ao cliente."""
    proj_name = spec.get("project_name", "Projeto Arquitetônico Residencial")
    lot = spec.get("lot", {"width": 10.0, "length": 20.0})
    lot_area = float(lot.get("width", 10)) * float(lot.get("length", 20))
    rooms = spec.get("rooms", [])
    indoor_area = sum((r["x2"] - r["x1"]) * (r["y2"] - r["y1"]) for r in rooms if r.get("is_indoor", True))
    wt = spec.get("water_tank", {})
    sust = spec.get("sustainability", {})

    cards_html = []
    for it in selected_items:
        fname = os.path.basename(it["dst"])
        cards_html.append(f"""
        <div class="card" onclick="openLightbox('{fname}', '{it['title']} — {it['caption']}')">
          <div class="badge">{it['category']} • Score {it['score']:.0f}/100</div>
          <img src="{fname}" alt="{it['title']}" loading="lazy" />
          <div class="card-body">
            <h3>{it['title']}</h3>
            <p>{it['caption']}</p>
          </div>
        </div>
        """)

    wt_badge = f"Caixa d'Água: {wt.get('capacity_liters', 1500)}L (ABNT)" if wt else "Hidráulica Integrada"
    sust_badge = f"{sust.get('certification_target', 'Design Bioclimático')}" if sust else "Conforto Ambiental & Paisagismo"

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Portfólio de Apresentação — {proj_name}</title>
<style>
  :root {{ --bg: #111614; --card: #1b221f; --gold: #cfa968; --text: #f3efe6; --muted: #a9b2ad; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', system-ui, sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; padding-bottom: 60px; }}
  header {{ background: linear-gradient(135deg, #18221e 0%, #0d1210 100%); padding: 42px 6%; border-bottom: 1px solid rgba(207,169,104,0.3); }}
  header .eyebrow {{ color: var(--gold); text-transform: uppercase; letter-spacing: 2px; font-size: 0.82rem; font-weight: 700; }}
  header h1 {{ font-size: 2.0rem; margin: 8px 0 16px; font-weight: 700; }}
  .stats {{ display: flex; flex-wrap: wrap; gap: 14px; }}
  .stat-pill {{ background: rgba(255,255,255,0.06); border: 1px solid rgba(207,169,104,0.28); padding: 8px 16px; border-radius: 999px; font-size: 0.9rem; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 26px; padding: 38px 6%; }}
  .card {{ background: var(--card); border-radius: 14px; overflow: hidden; border: 1px solid rgba(255,255,255,0.08); cursor: pointer; transition: transform 0.22s ease, box-shadow 0.22s ease; position: relative; }}
  .card:hover {{ transform: translateY(-5px); box-shadow: 0 16px 34px rgba(0,0,0,0.45); border-color: var(--gold); }}
  .card img {{ width: 100%; height: 250px; object-fit: cover; display: block; background: #0c0f0e; }}
  .badge {{ position: absolute; top: 12px; right: 12px; background: rgba(17,22,20,0.86); color: var(--gold); padding: 4px 11px; border-radius: 999px; font-size: 0.76rem; font-weight: 600; border: 1px solid rgba(207,169,104,0.4); }}
  .card-body {{ padding: 16px 20px 20px; }}
  .card-body h3 {{ font-size: 1.08rem; margin-bottom: 5px; color: #fff; }}
  .card-body p {{ font-size: 0.88rem; color: var(--muted); }}
  #lightbox {{ display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.92); z-index: 9999; align-items: center; justify-content: center; flex-direction: column; padding: 24px; }}
  #lightbox img {{ max-width: 94vw; max-height: 82vh; border-radius: 8px; box-shadow: 0 0 40px rgba(0,0,0,0.8); }}
  #lightbox p {{ margin-top: 14px; color: var(--gold); font-size: 1.05rem; }}
</style>
</head>
<body>
<header>
  <div class="eyebrow">Dossiê Fotográfico de Apresentação ao Cliente</div>
  <h1>{proj_name}</h1>
  <div class="stats">
    <div class="stat-pill">📐 Terreno: <b>{lot.get('width',10):.1f} x {lot.get('length',20):.1f} m ({lot_area:.0f} m²)</b></div>
    <div class="stat-pill">🏠 Área Interna: <b>{indoor_area:.1f} m²</b></div>
    <div class="stat-pill">💧 {wt_badge}</div>
    <div class="stat-pill">🌱 {sust_badge}</div>
  </div>
</header>
<main class="grid">
  {''.join(cards_html)}
</main>
<div id="lightbox" onclick="this.style.display='none'">
  <img id="lb-img" src="" alt="" />
  <p id="lb-cap"></p>
</div>
<script>
function openLightbox(src, cap) {{
  document.getElementById('lb-img').src = src;
  document.getElementById('lb-cap').textContent = cap;
  document.getElementById('lightbox').style.display = 'flex';
}}
</script>
</body>
</html>"""
    with open(out_html_path, "w", encoding="utf-8") as f:
        f.write(html)


def curate_project_photos(proj_dir):
    proj_dir = os.path.abspath(proj_dir)
    spec_path = os.path.join(proj_dir, "project_spec.json")
    if not os.path.exists(spec_path):
        raise FileNotFoundError(f"project_spec.json não encontrado em {proj_dir}")

    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    out_dir = os.path.join(proj_dir, "portfolio")
    os.makedirs(out_dir, exist_ok=True)

    fachada_files = sorted(glob.glob(os.path.join(proj_dir, "fachada", "**", "*.png"), recursive=True))
    render_files = sorted(glob.glob(os.path.join(proj_dir, "render", "**", "*.png"), recursive=True))
    for legacy_pat in (os.path.join(proj_dir, "renders", "**", "*.png"), os.path.join(proj_dir, "renders_*", "**", "*.png")):
        for sub in sorted(glob.glob(legacy_pat, recursive=True)):
            if sub not in render_files:
                render_files.append(sub)

    selected = []

    def pick_best(candidates, title, category, caption, out_name):
        scored = [(score_architectural_photo(p), p) for p in candidates if os.path.exists(p)]
        scored = [s for s in scored if s[0] > 0]
        if not scored:
            return
        best_score, best_path = sorted(scored, key=lambda x: x[0], reverse=True)[0]
        dst = os.path.join(out_dir, out_name)
        apply_editorial_polish(best_path, dst)
        selected.append({
            "src": best_path,
            "dst": dst,
            "score": best_score,
            "title": title,
            "category": category,
            "caption": caption,
        })

    # 1. Melhores Fachadas (Tarde Golden Hour, Noite Iluminada e Manhã)
    f_tarde = [p for p in fachada_files if "tarde" in os.path.basename(p).lower()]
    f_noite = [p for p in fachada_files if "noite" in os.path.basename(p).lower()]
    f_manha = [p for p in fachada_files if "manha" in os.path.basename(p).lower()]

    pick_best(f_tarde or fachada_files, "Fachada Principal — Golden Hour (Tarde)", "HERO EXTERIOR", "Luz dourada de fim de tarde valorizando a volumetria, madeira e sombras arquitetônicas.", "01_HERO_Fachada_Golden_Hour.png")
    pick_best(f_noite, "Fachada Principal — Iluminação Cênica Noturna", "HERO NOTURNO", "Arandelas duplo facho 2700K, fita de LED na marquise, balizadores e iluminação funcional 4000K na garagem.", "02_HERO_Fachada_Noturna_Cenica.png")
    pick_best(f_manha, "Fachada Principal — Luz Natural da Manhã", "FACHADA DIURNA", "Insolação matinal leste sob céu azul limpo destacando revestimentos e paisagismo frontal.", "03_HERO_Fachada_Diurna_Manha.png")

    # 2. Vista Geral Aérea 3/4
    r_geral = [p for p in render_files if any(k in os.path.basename(p).lower() for k in ("vista_geral", "01_casa", "implantacao"))]
    pick_best(r_geral, "Implantação Geral 3D & Integração com o Lote", "VISTA AÉREA 3/4", "Perspectiva geral mostrando a relação entre a residência, garagem, recuos ajardinados e área de lazer.", "04_Vista_Geral_Implantacao_3D.png")

    # 3. Planta Baixa Humanizada (novo padrao ARQUITE + fallback legado)
    hum_candidates = [
        os.path.join(proj_dir, "04_ARQ_planta_humanizada.png"),
        os.path.join(proj_dir, "Planta_Humanizada.png"),
        os.path.join(proj_dir, "Planta_Humanizada_Terreo.png"),
    ]
    pick_best(hum_candidates, "Planta Baixa Humanizada Executiva", "PLANTA HUMANIZADA", "Layout humanizado com paginação de pisos, sombras projetadas, mobiliário, paisagismo e quadro de áreas.", "05_Planta_Baixa_Humanizada.png")

    # 4. Melhores Cômodos e Área de Lazer (ordenados por score e relevância)
    used_srcs = {it["src"] for it in selected}
    remaining_renders = [p for p in render_files if p not in used_srcs]
    scored_rem = sorted([(score_architectural_photo(p), p) for p in remaining_renders], key=lambda x: x[0], reverse=True)

    idx_out = 6
    for sc, rpath in scored_rem[:6]:
        if sc < 15.0:
            continue
        bname = os.path.splitext(os.path.basename(rpath))[0]
        clean_title = bname.lstrip("0123456789_").replace("_", " ").title()
        out_name = f"{idx_out:02d}_Destaque_{clean_title.replace(' ', '_')}.png"
        dst = os.path.join(out_dir, out_name)
        apply_editorial_polish(rpath, dst)
        selected.append({
            "src": rpath,
            "dst": dst,
            "score": sc,
            "title": f"Ambiente: {clean_title}",
            "category": "INTERIOR & LAZER",
            "caption": f"Fotografia arquitetônica grande-angular com materiais PBR e iluminação natural + artificial calibrada.",
        })
        idx_out += 1

    # 5. Gera Prancha Editorial Resumo (PNG) e Portfolio HTML Interativo
    board_path = os.path.join(out_dir, f"{idx_out:02d}_Prancha_Editorial_Resumo_Cliente.png")
    if selected:
        build_editorial_board(selected, spec, board_path)
    html_path = os.path.join(out_dir, "Portfolio_Apresentacao_Cliente.html")
    build_html_portfolio(selected, spec, html_path)

    print("=" * 70)
    print(f"CURADORIA FOTOGRÁFICA CONCLUÍDA: {spec.get('project_name')}")
    print("=" * 70)
    print(f"- Pasta do Cliente: {out_dir}")
    print(f"- Total de Melhores Fotos Selecionadas e Tratadas: {len(selected)}")
    for it in selected:
        print(f"  * [{it['score']:5.1f} pts] {os.path.basename(it['dst'])} <- ({os.path.basename(it['src'])})")
    print(f"- Prancha Editorial 4K: {board_path}")
    print(f"- Portfólio Interativo HTML: {html_path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python curate_best_photos.py <pasta_projeto>")
        sys.exit(1)
    curate_project_photos(sys.argv[1])
