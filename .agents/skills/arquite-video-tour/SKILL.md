---
name: arquite-video-tour
description: Criação e renderização de 2 vídeos cinematográficos de arquitetura com Mini-Mapa da planta no canto superior direito (Apresentação Pausada 4s/cômodo + Tour Caminhada 24 FPS reais) usando renderização única no Blender (Single-Pass 3D Cache). Use sempre que o usuário pedir um vídeo da casa, tour pelos cômodos, apresentação em vídeo ou animação no Blender.
---

# Vídeos Cinematográficos de Arquitetura com Mini-Mapa (`arquite-video-tour`)

Esta skill é o **Gerenciador e Orquestrador Oficial das Edições e Produção de Vídeos** do Agente Arquiteto (acionada na Etapa 6 do `arquite-mestre`). Ela coordena a esteira completa de 5 especialistas e realiza **uma única renderização 3D limpa no Blender** (`_render_cache_3d/`, 1.350 quadros 3D reais a 24 FPS) com **céu azul diurno e chão verde estendido no entorno** (sem áreas pretas/vazias), compondo automaticamente **2 vídeos distintos com Miniatura da Planta (Mini-Mapa) no canto superior direito**.

## Esteira Oficial de Produção de Vídeo (Gerenciada por Esta Skill)

1. 🎥 **Planejamento Cinematográfico** → `arquite-video-planejamento`: definição do roteiro, sequência de ambientes, ângulos, lentes, movimentos de câmera e `shots_meta`.
2. 🎞️ **Animação 3D e Renderização** → `arquite-video-animacao`: keyframes suaves a 24 FPS nativos, trajetórias anti-colisão (`human_entry_pan` + órbita 360°) e cache limpo via `render_walkthrough_video.py`.
3. 🎨 **Pós-Produção** → `arquite-video-pos-producao`: edição, cortes/cross-dissolve, Ken Burns, colorização (color grading), letterbox, Mini-Mapa dinâmico e trilha sonora via `compose_videos.py` + FFmpeg.
4. 🔍 **Revisão (QA)** → `arquite-video-revisao`: auditoria de fidelidade ao `project_spec.json`, checagem de clipping/Z-fighting, sincronia do Mini-Mapa e qualidade visual antes de exportar.
5. 🏆 **Entrega Final** → `arquite-video-entrega`: masterização em alta resolução (`yuv420p`, `faststart`, 1080p/4K), validação via `ffprobe` e empacotamento final para o cliente.

## Os 2 Vídeos Entregues

Ambos os vídeos seguem rigorosamente a **Ordem Narrativa Oficial (Térrea ou Sobrado / Multi-Pavimento)**:
1. **Abertura — Fotos da Fachada**: inicia exibindo as fotos renderizadas da fachada (`fachada/` — Manhã, Tarde e Noite) para apresentar a volumetria, materiais e iluminação externa da residência.
2. **Percurso Piso a Piso (1º Piso → 2º Piso → N-ésimo Piso)**:
   - **1º Piso (Pavimento Térreo)**: percorre os cômodos internos e área de lazer externa do térreo (igual ao fluxo tradicional), com o **Mini-Mapa do 1º Piso** no canto superior direito.
   - **2º Piso (Pavimento Superior)** (e demais pisos, quando houver): percorre todos os cômodos do pavimento superior (suítes, closet, quartos, banheiros, varanda), trocando automaticamente o **Mini-Mapa para a planta do piso atual**.
3. **Encerramento — Sequência Progressiva de Órbitas 360°**:
   - **Órbita 360° do 1º Piso (Aberto)**: giro completo de 360° com os pavimentos superiores e telhado ocultos, revelando toda a distribuição interna do 1º piso.
   - **Órbita 360° do 2º Piso (Aberto)** (e demais pisos, se houver): giro completo de 360° com o 1º + 2º piso visíveis e telhado/cobertura ocultos, revelando o layout completo do pavimento superior.
   - **Órbita 360° Final da Casa Completa com Telhado + Retorno em Câmera Lenta à Frente**: giro completo de 360° em velocidade **0.8x** (`1.6°/frame` ou `0.8°/frame` — 20% mais suave e elegante) com todos os pavimentos e cobertura visíveis, encerrando com uma **rampa final em câmera lenta (`ease_out_cubic`, ~3,5 s)** voltando suavemente para a **frente da casa (fachada principal)**!

### Detalhamento dos 2 Arquivos
1. **`09_VID_apresentacao_ambientes.mp4` (Apresentação Pausada — Fachada + Piso a Piso + Órbitas 360° a 0.8x + Retorno Lento à Frente)**:
   - Abre com as **fotos da fachada** (Manhã, Tarde e Noite), segue apresentando cada cômodo do **1º piso** e depois do **2º piso** (e demais pisos) com *Ken Burns* **subpixel (`Image.Transform.AFFINE` em float + `BICUBIC` — zero tremida vertical)** e encerra com as **órbitas 360° em velocidade 0.8x** + **retorno final em câmera lenta para a frente da casa**.
   - **Mini-Mapa no Canto Superior Direito (Obrigatório com Orientação da Câmera)**: alterna automaticamente para a planta do pavimento ativo e exibe **sempre** o marcador da câmera + **cone direcional de visão (`cam_xy → target_xy`)** em todas as cenas.
2. **`10_VID_tour_virtual_cinema.mp4` (Tour Caminhada Cinematográfico — 24 FPS Reais + Fachada + Piso a Piso + Órbitas 360° a 0.8x + Retorno Lento à Frente)**:
   - Abre com as **fotos da fachada**, faz o tour contínuo em **24 FPS nativos** com altura **`Z` rigorosamente travada (zero tremida vertical)** e **1 take separado por cômodo** (nunca atravessando paredes/guarda-roupas entre quartos + raycast anti-obstrução `>= 0.75 m`), e encerra com as **órbitas 360° em velocidade 0.8x** + **retorno final em câmera lenta para a frente da casa**.
   - **Mini-Mapa Dinâmico no Canto Superior Direito (Obrigatório com Orientação da Câmera em Tempo Real)**: exatamente como no Vídeo 1, exibe **sempre** o ponto da câmera + **cone direcional e linha de orientação (`cam_xy → target_xy`)** sincronizados quadro a quadro em todas as cenas (fachada, interiores de cada piso, órbitas 360° e retorno final)!

## Arquitetura de Renderização Única por Área (`render/<NN>_<area>/video_frames/`)

1. **Blender 3D (Pasta Única `render/` — `render_walkthrough_video.py`)**:
   - Garante automaticamente o **World Shader de Céu Azul Diurno + Horizonte Verde** e o plano de **Chão Verde Estendido (`Entorno_Chao_Verde`, 360m+)** ao redor do lote, eliminando qualquer fundo preto/cinza vazio.
   - **Não cria mais `_render_cache_3d/` separada**: salva cada take/área em sua própria subpasta dentro de `<pasta_saida>/render/<NN>_<area>/video_frames/frame_XXXX.jpg` + `video_camera.json` (com coordenadas, movimento, lente e intervalo de quadros) e grava o índice em `render/shots_meta.json`.
   - **Agilidade na correção de um único cômodo (`--only`)**: se for necessário ajustar apenas 1 ou 2 cômodos, basta rodar `--only suite_01,banho_suite_01` para re-renderizar somente os quadros daquela subpasta e recompor os 2 vídeos `.mp4` em segundos!
2. **Compositor Rápido Python + FFmpeg (`compose_videos.py`)**:
   - Pré-renderiza a imagem base do Mini-Mapa **1 única vez** em memória (com supersampling 2x a partir das coordenadas métricas reais do `project_spec.json`) e mantém um cache em memória por `room_id`.
   - Lê os frames diretamente de cada subpasta `render/<NN>_<area>/video_frames/` conforme `render/shots_meta.json` e transmite os quadros compostos (Letterbox Widescreen + tipografia + Mini-Mapa) via pipe para o `ffmpeg`.
   - Permite recompor ambos os vídeos em poucos segundos usando `--reuse-cache` ou executando `compose_videos.py` diretamente sobre `<pasta_saida>/render`.

## Regras Fundamentais para Vídeos Fluidos

1. **Proibição de Baixo FPS e Interpolação Falsa**: nunca use `mi_mode=blend` ou 5–10 FPS; o Blender deve renderizar `24` quadros 3D reais por segundo (`11 takes × 90 + 1 órbita 360° × 360 = 1.350 quadros`).
2. **Renderização Nativa em Lote**: use sempre `bpy.ops.render.render(animation=True)`, nunca `write_still=True` em loop.
3. **Regra por Tipo de Ambiente + Proteção Anti-Parede + Dupla Órbita 360°**:
   - **Cômodos amplos (salas, quartos, cozinha)**: usam `human_entry_pan` entrando pelo eixo livre da porta (`Z = 1.62 m`) com pan limitado (`±22°–28°`) e alvos sempre ancorados no centróide dos móveis dentro do cômodo — **nunca** filmando uma parede de frente nem começando atrás de parede fechada.
   - **Ambientes compactos (banheiro, lavabo, closet, corredor, hall)**: **não** caminham para dentro; usam visão geral ampla a partir da soleira/canto seguro (`compact_overview` / micro-slider de `14 cm`).
   - **Dupla Órbita 360° Final**: 1º giro 360° **SEM telhado** (`roof_visible: false`) para mostrar a distribuição dos cômodos + 2º giro 360° **COM telhado** (`roof_visible: true`) para mostrar a casa externa completa.
4. **Entorno Verde e Céu Azul (Sem Fundo Preto)**: o script sempre configura `Entorno_Chao_Verde` (gramado amplo ao redor do lote) e `Arquitetura_Sky_Azul_Verde` no `World` (céu azul diurno + horizonte verde).
5. **Acabamento Widescreen Letterbox + Mini-Mapa**: barras superior/inferior de `50 px`, tipografia minimalista e Mini-Mapa posicionado no canto superior direito (`x = W - mm_w - 20`, `y = bar_h + 14`).

## Roteiro dos 12 Takes Cinematográficos (com `room_id` para o Mini-Mapa)

| Take | Quadros | `room_id` | Ambiente / Enquadramento |
| :--- | :---: | :--- | :--- |
| **01** | 1–90 | `garagem` | Exterior Frontal (Sul): Fachada Principal, Garagem Coberta com Pergolado e Jardim Frontal |
| **02** | 91–180 | `jardim_lateral` | Em Volta da Casa (Jardim Lateral Oeste): Caminho de pedras e paisagismo lateral |
| **03** | 181–270 | `sala` | Sala de Estar e Jantar: Sofá em linho, tapete, mesa de centro e mesa de jantar |
| **04** | 271–360 | `sala` | Sala de Estar (Painel Ripado): Rack e painel ripado 3D em madeira Freijó |
| **05** | 361–450 | `cozinha` | Cozinha Integrada: Bancada em quartzo, pia, janela, fogão e geladeira inox |
| **06** | 451–540 | `servico` | Área de Serviço: Máquina de lavar, tanque e acesso ao jardim lateral |
| **07** | 541–630 | `banheiro` | Banheiro Social: Bancada com cuba, espelho, vaso sanitário e box de vidro |
| **08** | 631–720 | `quarto1` | Quarto 01 (Casal): Cama de casal, criados-mudos e janela ampla para o deck |
| **09** | 721–810 | `quarto2` | Quarto 02 (Solteiro / Home Office): Cama, guarda-roupa, bancada home office e vista para a piscina |
| **10** | 811–900 | `jardim_relaxante` | Em Volta da Casa (Piscina & Ipê Amarelo): Piscina com borda atérmica e pastilhas turquesas |
| **11** | 901–990 | `jardim_relaxante` | Fundos (Deck, Pergolado & Área Relaxante): Deck em madeira, sofá lounge, lareira ecológica e espreguiçadeiras |
| **12** | 991–1350 | `None` (Vista Geral 360°) | Vista Aérea 360° — Implantação Completa: Voo orbital lento e completo de 360° (15s, 1°/frame) por cima da casa, terreno, jardim e entorno verde |

## Como Executar

### Pipeline Casa Térrea (Renderização Única no Blender → 2 Vídeos com Mini-Mapa)
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b "<pasta_saida>/07_3D_modelo_arquitetura.blend" -P ".agents/skills/arquite-video-tour/scripts/render_walkthrough_video.py" -- "<caminho>/project_spec.json" "<pasta_saida>"
```

### Pipeline Sobrado / Multi-Pavimento (Fachada → 1º Piso → 2º Piso → 360° 1º Piso → 360° 2º Piso → 360° com Telhado)
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b "<pasta_saida>/07_3D_modelo_arquitetura.blend" -P ".agents/skills/arquite-video-tour/scripts/render_multifloor_video.py" -- "<pasta_saida>/_render_cache_3d"
py -3 ".agents/skills/arquite-video-tour/scripts/compose_multifloor_videos.py" "<pasta_saida>" "<pasta_saida>/_render_cache_3d"
```

### Flags Opcionais
- `--only <area1,area2>`: Re-renderiza **apenas** os takes/cômodos informados (ex.: `--only suite_01,cozinha`), reaproveitando todas as demais subpastas em `render/` e recompondo os 2 `.mp4` automaticamente.
- `--reuse-cache`: Reutiliza todos os quadros 3D já existentes em `<pasta_saida>/render/<NN>_<area>/video_frames/` sem re-renderizar no Blender.
- `--clean-cache`: Remove apenas as subpastas temporárias `video_frames/` após gerar os 2 vídeos (mantendo fotos estáticas e `camera.json`).

### Recomposição Instantânea Standalone (quando `render/shots_meta.json` já existe)
```powershell
python ".agents/skills/arquite-video-tour/scripts/compose_videos.py" "<caminho>/project_spec.json" "<pasta_saida>/render" "<pasta_saida>"
```
