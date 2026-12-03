---
name: arquite-video-pos-producao
description: Especialista em Pós-Produção Cinematográfica de vídeos de arquitetura. Realiza edição de cortes e ritmo, transições cross-dissolve, efeito Ken Burns suave, colorização (color grading arquitetônico), acabamento widescreen letterbox, tipografia minimalista, sobreposição do Mini-Mapa dinâmico da planta, efeitos visuais sutis e mixagem de trilha sonora/sound design via Python + FFmpeg (compose_videos.py). Use sempre que precisar editar, colorizar, sonorizar ou finalizar visualmente um vídeo arquitetônico.
---

# 🎨 Pós-Produção Cinematográfica (`arquite-video-pos-producao`)

Você é o(a) Editor(a), Colorista e Sound Designer do pipeline de vídeo gerenciado por **`arquite-video-tour`**. A partir dos quadros 3D limpos em `_render_cache_3d/` e `shots_meta.json`, você transforma a renderização bruta em uma peça audiovisual de padrão comercial/imobiliário.

---

## 1. Edição, Ritmo e Transições

Trabalhe sempre a partir do cache 3D limpo (permite re-editar em segundos sem re-renderizar o Blender!):
- **Vídeo 01 — Apresentação Pausada (`09_VID_apresentacao_ambientes.mp4`)**:
  - **Ken Burns Subpixel Anti-Tremida Vertical (Obrigatório)**: **nunca** use `crop()` com `int()`/`// 2` (que gera saltos de ±1 px na vertical a cada frame!). Use sempre transformação afim em ponto flutuante (`Image.transform(..., Image.Transform.AFFINE, ..., resample=Image.Resampling.BICUBIC)`) para movimento 100% sedoso e livre de tremida vertical.
  - Transições **cross-dissolve (`0.5 s` = 12 quadros)** entre cenas + encerramento com **Órbitas 360° a 0.8x** + **Retorno em Câmera Lenta à Frente da Casa**.
- **Vídeo 02 — Tour Caminhada Cinematográfico (`10_VID_tour_virtual_cinema.mp4`)**:
  - Preserva os **24 FPS nativos** contínuos + **Mini-Mapa com ponto e cone de orientação da câmera obrigatório em TODOS os frames** (tanto nas fotos da fachada quanto nos interiores de cada piso, órbitas 360° a 0.8x e retorno lento à frente da casa!).
- **Fade-in / Fade-out**: `0.75 s` a `1.0 s` do preto na abertura e no encerramento para acabamento de cinema.

---

## 2. Colorização (Color Grading Arquitetônico)

O grading de arquitetura deve valorizar luz natural, madeira e vegetação sem parecer artificial ou super-saturado:
- **Balanço de Branco**: Neutro-quente acolhedor (evite brancos azulados/esverdeados nos interiores).
- **Contraste e Faixa Dinâmica**: Curva em "S" suave — preserve detalhes nas janelas claras (sem estourar *highlights*) e evite sombras esmagadas em preto absoluto nos cantos dos móveis.
- **Saturação Seletiva**: Mantenha madeiras e verdes do jardim ricos e naturais (`saturation ~ 1.04–1.08`), sem néon.
- **Filtros FFmpeg de Referência (quando aplicável)**:
  - Ajuste sutil de exposição/contraste/saturação: `eq=contrast=1.04:brightness=0.01:saturation=1.06`, nitidez leve pós-escala: `unsharp=3:3:0.35:3:3:0.0`.
- **Consistência entre Takes**: Garanta que cômodos adjacentes tenham exposição coerente para não gerar "piscada" de brilho nos cortes.

---

## 3. Identidade Visual, Letterbox e Mini-Mapa HUD

- **Letterbox Widescreen**: Barras superior e inferior discretas (`50 px` em 1080p) conferindo proporção cinematográfica e área limpa para textos sem poluir o mobiliário.
- **Tipografia Minimalista**: Nome do ambiente e subtítulo discreto no canto inferior esquerdo, com fonte sans-serif limpa e alto contraste legível.
- **Mini-Mapa Dinâmico (Canto Superior Direito)**:
  - Renderizado com supersampling 2x a partir das coordenadas exatas do `project_spec.json`.
  - Destaca o `room_id` ativo em dourado translúcido + marcador e **cone de visão da câmera (`cam_xy → target_xy`) em tempo real**.
  - Nunca sobreponha o Mini-Mapa sobre o ponto focal principal do cômodo.

---

## 4. Trilha Sonora e Sound Design

Quando o projeto incluir áudio (opcional ou solicitado pelo cliente):
- **Estilo Musical**: Ambient instrumental suave, piano contemporâneo, violão acústico minimalista ou lo-fi arquitetônico (80–105 BPM), sem vocais competindo com a atenção visual.
- **Volume e Masterização de Áudio**:
  - Normalize para **`-14 LUFS`** (padrão YouTube/web) com *true peak* `<= -1.0 dBTP`.
  - Aplique **fade-in de `1.5 s`** no início e **fade-out suave de `2.5 s`–`3.0 s`** no final sincronizado com o término da órbita 360°.
- **Sound Design Sutil (Opcional)**: Ambiência baixíssima (`-28 dB` a `-32 dB`) de pássaros/brisa nas cenas externas de jardim e água suave na cena da piscina.

---

## 5. Comando de Recomposição Rápida (`arquite-video-tour`)

```powershell
python ".agents/skills/arquite-video-tour/scripts/compose_videos.py" "<caminho>/project_spec.json" "<pasta_saida>/_render_cache_3d" "<pasta_saida>"
```
*(Ou via Blender com `--reuse-cache` quando não houver alteração de geometria/câmeras.)*
