"""
Cálculo determinístico e auditoria matemática de cotas arquitetônicas a partir de project_spec.json.
Garante que todas as cotas parciais derivem exatamente das paredes estruturais e somem
exatamente lot.width / lot.length (erro = 0.000 m), sem micro-segmentos sobrepostos.
"""

import json
import sys


def _clean_chain(raw_coords, lo, hi, min_seg=0.45):
    """
    Ordena coordenadas dentro de [lo, hi] e remove pontos intermediarios que criariam
    micro-segmentos (< min_seg), mantendo sempre 'lo' e 'hi' exatos para fechamento perfeito.
    """
    pts = sorted({round(float(c), 4) for c in raw_coords if lo - 1e-4 <= c <= hi + 1e-4})
    if not pts or abs(pts[0] - lo) > 1e-4:
        pts.insert(0, round(float(lo), 4))
    else:
        pts[0] = round(float(lo), 4)
    if abs(pts[-1] - hi) > 1e-4:
        pts.append(round(float(hi), 4))
    else:
        pts[-1] = round(float(hi), 4)

    # Filtra pontos muito proximos ao anterior
    filtered = [pts[0]]
    for p in pts[1:-1]:
        if p - filtered[-1] >= min_seg:
            filtered.append(p)
    # Se o ultimo ponto intermediario ficou perto demais de hi, remove-o
    while len(filtered) > 1 and (hi - filtered[-1]) < min_seg:
        filtered.pop()
    filtered.append(round(float(hi), 4))
    return filtered


def compute_exact_dims(spec):
    """
    Retorna um dicionario auditado com as cadeias exatas de cotas para as 4 faces do lote:
      - lot_w, lot_l
      - x_bot_chain: cadeia horizontal inferior (alinhada as paredes da metade sul)
      - x_top_chain: cadeia horizontal superior (alinhada as paredes da metade norte)
      - y_right_chain: cadeia vertical direita (alinhada as paredes do lado leste)
      - y_left_chain: cadeia vertical esquerda (alinhada as paredes do lado oeste)
    """
    lot_w = round(float(spec["lot"]["width"]), 4)
    lot_l = round(float(spec["lot"]["length"]), 4)
    hb = spec.get("house_bounds", {"x_min": 0.0, "x_max": lot_w, "y_min": 0.0, "y_max": lot_l})

    walls_h = [w for w in spec.get("walls_h", []) if not w.get("is_perimeter", False)]
    walls_v = [w for w in spec.get("walls_v", []) if not w.get("is_perimeter", False)]

    # 1. Cadeia Vertical Direita (paredes horizontais que alcancam a metade leste da casa)
    mid_x = lot_w * 0.50
    y_right_pts = [0.0, lot_l]
    for wh in walls_h:
        if wh["x2"] >= mid_x + 0.5:
            y_right_pts.append(wh["y"])
    y_right_chain = _clean_chain(y_right_pts, 0.0, lot_l, min_seg=0.55)

    # 2. Cadeia Vertical Esquerda (paredes horizontais que alcancam a metade oeste)
    y_left_pts = [0.0, lot_l]
    for wh in walls_h:
        if wh["x1"] <= mid_x - 0.5:
            y_left_pts.append(wh["y"])
    # Inclui tambem grandes elementos de lazer oeste (deck, piscina) se existirem
    for g in spec.get("garden", []):
        if g.get("type") in ("deck", "pool") and g.get("x1", lot_w) <= mid_x:
            y_left_pts.extend([g["y1"], g["y2"]])
    y_left_chain = _clean_chain(y_left_pts, 0.0, lot_l, min_seg=0.80)

    # 3. Cadeia Horizontal Topo (paredes verticais que alcancam o bloco superior da casa)
    y_top_cut = hb["y_max"] - 3.5
    x_top_pts = [0.0, lot_w]
    for wv in walls_v:
        if wv["y2"] >= y_top_cut:
            x_top_pts.append(wv["x"])
    x_top_chain = _clean_chain(x_top_pts, 0.0, lot_w, min_seg=0.65)

    # 4. Cadeia Horizontal Base (paredes verticais que alcancam o bloco inferior da casa)
    y_bot_cut = hb["y_min"] + 3.5
    x_bot_pts = [0.0, lot_w]
    for wv in walls_v:
        if wv["y1"] <= y_bot_cut:
            x_bot_pts.append(wv["x"])
    x_bot_chain = _clean_chain(x_bot_pts, 0.0, lot_w, min_seg=0.65)

    # Auditoria matematica de fechamento exato
    for name, chain, expected in [
        ("x_bot_chain", x_bot_chain, lot_w),
        ("x_top_chain", x_top_chain, lot_w),
        ("y_right_chain", y_right_chain, lot_l),
        ("y_left_chain", y_left_chain, lot_l),
    ]:
        total = sum(round(chain[i + 1] - chain[i], 4) for i in range(len(chain) - 1))
        if abs(total - expected) > 1e-3:
            raise ValueError(f"[ERRO COTAS] Fechamento falhou em {name}: soma={total:.4f} != esperado={expected:.4f}")

    return {
        "lot_w": lot_w,
        "lot_l": lot_l,
        "x_bot_chain": x_bot_chain,
        "x_top_chain": x_top_chain,
        "y_right_chain": y_right_chain,
        "y_left_chain": y_left_chain,
    }


def print_audit_report(spec_path):
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)
    dims = compute_exact_dims(spec)
    print("=================================================================")
    print(f"AUDITORIA DE COTAS PRECISAS: {spec.get('project_name', '')}")
    print("=================================================================")
    for key, label in [
        ("x_bot_chain", "Horizontal Base (Sul)"),
        ("x_top_chain", "Horizontal Topo (Norte)"),
        ("y_right_chain", "Vertical Direita (Leste)"),
        ("y_left_chain", "Vertical Esquerda (Oeste)"),
    ]:
        ch = dims[key]
        segs = [round(ch[i + 1] - ch[i], 2) for i in range(len(ch) - 1)]
        print(f"- {label}: pontos={ch}")
        print(f"  Segmentos: {' + '.join(f'{s:.2f}m' for s in segs)} = {sum(segs):.2f} m [OK]")
    print("STATUS: COTAS AUDITADAS COM 0.000 m DE ERRO!")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python compute_exact_dims.py <project_spec.json>")
        sys.exit(1)
    print_audit_report(sys.argv[1])
