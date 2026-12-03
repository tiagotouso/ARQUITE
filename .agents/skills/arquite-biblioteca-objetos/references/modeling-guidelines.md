# Guia de Modelagem Detalhada de Objetos de Casa (Blender 4.x / 5.x)

## 1. Convenções de Orientação e Escala

- **Unidade**: sempre trabalhe em **metros reais** (`1.0 = 1 m`).
- **Eixo frontal**: a frente do objeto deve apontar para **`-Y`**.
  - `000.png` → câmera em `-Y` (vê a frente)
  - `090.png` → câmera em `+X` (vê a lateral direita)
  - `180.png` → câmera em `+Y` (vê a traseira)
  - `270.png` → câmera em `-X` (vê a lateral esquerda)
- **Apoio**: o `studio_render.finalize_and_render()` centraliza em `X=0, Y=0` e apoia a parte mais baixa em `Z=0`.

## 2. Dimensões Reais de Referência (em metros)

| Objeto | Largura (X) | Profundidade (Y) | Altura (Z) |
| :--- | :---: | :---: | :---: |
| Caneca / xícara | 0.08–0.11 | 0.08–0.09 | 0.09–0.11 |
| Prato / pires | 0.14–0.26 | 0.14–0.26 | 0.02–0.03 |
| Abajur de mesa | 0.22–0.32 | 0.22–0.32 | 0.40–0.55 |
| Vaso decorativo | 0.14–0.24 | 0.14–0.24 | 0.25–0.45 |
| Cadeira de jantar | 0.45–0.52 | 0.48–0.55 | 0.80–0.92 (assento 0.45) |
| Mesa de jantar (4–6 lug.) | 1.40–1.80 | 0.85–0.95 | 0.74–0.76 |
| Mesa de centro | 0.90–1.20 | 0.55–0.65 | 0.38–0.45 |
| Sofá 3 lugares | 2.00–2.30 | 0.85–0.95 | 0.80–0.90 (assento 0.42) |
| Estante / livreiro | 0.80–1.20 | 0.30–0.38 | 1.80–2.10 |
| Geladeira duplex | 0.68–0.75 | 0.68–0.75 | 1.75–1.90 |
| Fogão 4 bocas | 0.52–0.60 | 0.60–0.65 | 0.88–0.92 |
| Cama de casal | 1.48–1.60 | 1.98–2.08 | 0.55 (colchão) / 1.15 (cabeceira) |

## 3. Checklist de Realismo e Detalhes

Um objeto parece "amador" quando é feito de primitivas puras sem acabamento. Para atingir qualidade de produto/catálogo:

1. **Quebre todas as quinas vivas**: aplique `add_bevel(obj, width=..., segments=3)` ou `add_subsurf(...)`. Quinas vivas não refletem luz como objetos reais.
2. **Dê espessura real a partes ocas**: nunca deixe uma xícara, cúpula de abajur, tigela ou porta de armário como plano sem espessura — use `add_solidify(...)` ou modele a parede interna e externa.
3. **Adicione peças secundárias e ferragens**:
   - **Móveis**: sapatas/pés com ponteira, travessas inferiores, puxadores, dobradiças, folga real (gap de `2–4 mm`) entre portas e gavetas.
   - **Estofados**: almofadas separadas com leve arredondamento, vivos/costuras nas bordas, pés inclinados com base metálica ou de madeira.
   - **Eletrodomésticos**: painel de controle com botões/mostrador em relevo, borrachas de vedação na porta, grade traseira ou pés niveladores, cabo ou saída traseira.
   - **Utensílios / luminárias**: alça ergonomicamente curvada (via `Curve` com `bevel_depth` convertida ou `bmesh`), borda arredondada (lábio), anel de apoio na base, soquete/lâmpada e interruptor no abajur.
4. **Contraste de materiais**: combine pelo menos 2–3 materiais coerentes (ex.: madeira + metal escovado + tecido; cerâmica esmaltada + metal polido + borracha fosca).
5. **Detalhes em todos os 4 lados**: como serão geradas fotos em `0°`, `90°`, `180°` e `270°`, **a traseira (`180°`) e as laterais (`90°` e `270°`) também precisam de acabamento real** (painel traseiro, parafusos, encaixes, curvatura correta do encosto/alça).

## 4. Armadilhas de API no Blender 4.x e 5.x

- **Idioma da interface**: em instalações em português, o nó padrão chama-se `"BSDF - Pré-fundamentado"` em vez de `"Principled BSDF"`. **Nunca** faça `nodes["Principled BSDF"]` — sempre use os helpers de `studio_render.py` ou busque por `node.type == "BSDF_PRINCIPLED"`.
- **`Material.use_nodes`**: já vem habilitado no Blender 5.x e gera `DeprecationWarning` se atribuído desnecessariamente. Só chame se `mat.node_tree is None`.
- **`mesh.use_auto_smooth`**: removido no Blender 4.1+. Use `studio_render.smooth_object(obj)` em vez de acessar `use_auto_smooth` diretamente.
- **`Principled BSDF` inputs (Blender 4.0+)**:
  - Use `"Specular IOR Level"` (não `"Specular"`).
  - Use `"Coat Weight"` e `"Coat Roughness"` (não `"Clearcoat"`).
  - Use `"Transmission Weight"` (não `"Transmission"`).
  - Use `"Sheen Weight"` (não `"Sheen"`).
- **Render engine**: no Blender 5.x o Eevee chama-se `"BLENDER_EEVEE"` (no 4.2–4.5 era `"BLENDER_EEVEE_NEXT"`). `studio_render.py` resolve isso automaticamente.
