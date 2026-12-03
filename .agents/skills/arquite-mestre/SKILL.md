---
name: arquite-mestre
description: Orquestrador completo de projetos de arquitetura residencial a partir de desenho, foto ou descrição textual. Use esta skill sempre que o usuário pedir para criar uma casa, planta baixa, modelo 3D no Blender, renders de cômodos, planta humanizada, casa sustentável, caixa d'água, portfólio fotográfico de apresentação ou estudo solar e lunar das 4 estações.
---

# Arquiteto Mestre — Diretor Executivo e Orquestração Completa de Projetos Residenciais

Esta skill atua como o **Diretor Executivo (01)** e **Gerenciador Geral** de todo o ciclo de vida do projeto arquitetônico — desde o briefing e criação dos documentos técnicos (`project_spec.json` e memoriais) até a entrega final das plantas CAD, planta humanizada, dimensionamento de caixa d'água, padrão de casa sustentável, estudo solar e lunar das 4 estações, modelo 3D no Blender, imagens renderizadas, pasta curada de melhores fotos para o cliente e vídeos cinematográficos.

## Quadro Oficial de Especialistas Coordenados (Os 12 Papéis do Estúdio)

| # | Papel | Skills Especialistas Acionadas |
| :--- | :--- | :--- |
| **01** | 🎬 **Diretor Executivo** | `arquite-mestre` (coordenação geral, gestão de documentos até entrega final) |
| **02** | 📐 **Arquiteto Projetista** | `arquite-planejamento-espacial`, `arquite-cotas-precisas`, `arquite-cad-plantas`, `arquite-planta-humanizada`, `arquite-fachada` |
| **03** | 💧 **Engenheiro Hidráulico & Sustentabilidade** | `arquite-caixa-dagua` (ABNT NBR 5626 + barrilete 2D/3D), `arquite-sustentavel` (energia solar, cisterna pluvial, bioclimatismo NBR 15575) |
| **04** | ☀️ **Especialista Solar & Lunar (4 Estações)** | `arquite-estudo-solar-lunar` (coordenadas dos 4 pontos do terreno → Carta Solar + Simulador 3D WebGL Three.js + Sombras no Blender) |
| **05** | 🏗️ **Modelador 3D & Biblioteca de Objetos** | `arquite-blender-3d`, `arquite-fachada`, `arquite-biblioteca-objetos` (inventário oficial de objetos 3D reutilizáveis com recolorização PBR e criação sob demanda) |
| **06** | 🛋️ **Designer de Interiores** | `arquite-interior-sala`, `quarto`, `cozinha`, `banheiro`, `closet`, `varanda`, `area-servico`, `area-lazer`, `escritorio`, `hall-circulacao` |
| **07** | 🌳 **Paisagista & Botânica** | `arquite-paisagismo-jardim`, `arquite-consultor-botanico` |
| **08** | 💡 **Diretor de Iluminação & Cores** | `arquite-interior-cores-iluminacao`, `arquite-render-comodos` |
| **09** | 📸 **Diretor de Fotografia & Portfólio** | `arquite-render-comodos`, `arquite-fotografia-apresentacao` (curadoria da pasta `portfolio`), `arquite-video-planejamento` |
| **10** | 🎞️ **Animador 3D** | `arquite-video-animacao` |
| **11** | ✂️ **Editor Cinematográfico** | `arquite-video-tour`, `arquite-video-pos-producao`, `arquite-video-entrega` |
| **12** | 🔍 **Diretor de Qualidade** | `arquite-qualidade-revisao`, `arquite-video-revisao` |

## Entregas Obrigatórias do Fluxo (Padrão Técnico ARQUITE)

Ao final do projeto, o diretório de saída deve conter obrigatoriamente os arquivos no padrão técnico oficial **ARQUITE** (`01_ARQ_` a `10_VID_`, mantendo `project_spec.json`):
1. **Especificação Unificada (`project_spec.json`)**: Fonte única da verdade (Single Source of Truth) em coordenadas métricas reais `(x, y)` em metros, validada contra colisões e contra paredes saindo de portas/janelas (Anti-T-Junction), incluindo `water_tank`, `sustainability` e `site_coordinates`.
2. **Planta Baixa Base (`01_ARQ_planta_baixa.dxf`, `.dwg`, `.png`, `.svg`, `.pdf`)**: Apenas paredes (`A-WALL`), portas com arco de abertura (`A-DOOR`), janelas (`A-GLAZ`) e detalhes construtivos/soleiras/projeção hidráulica (`A-DETL`), sem textos ou cotas.
3. **Planta Baixa Cotada (`02_ARQ_planta_baixa_cotada.dxf`, `.dwg`, `.png`, `.svg`, `.pdf`)**: Geometria base + nomenclatura e áreas dos ambientes (`A-TEXT`) + cotas lineares externas e parciais auditadas com `0.000 m` de erro (`A-DIMS`).
4. **Planta de Layout e Paisagismo (`03_ARQ_planta_layout_paisagismo.dxf`, `.dwg`, `.png`, `.svg`, `.pdf`)**: Geometria base + blocos de mobiliário interno (`A-FURN`) + paisagismo, pergolado, deck, piscina/ofurô, árvores e área relaxante (`A-LAND`).
5. **Planta Baixa Humanizada (`04_ARQ_planta_humanizada.png`)**: Representação gráfica colorida de apresentação com texturas de piso, grama, madeira, sombras projetadas, projeção da caixa d'água, legenda, norte e escala gráfica.
6. **Caixa d'Água (`water_tank`) e Memorial de Sustentabilidade (`05_SUST_memorial_sustentabilidade.md`)**: Dimensionamento automático da caixa d'água sobre o núcleo hidráulico dos banheiros + usina solar fotovoltaica, cisterna pluvial e indicadores bioclimáticos.
7. **Estudo Solar e Lunar das 4 Estações (`estudo_solar_lunar/`)**: Carta Solar + 4 Mapas de Sombra (`06_SOL_estudo_solar_lunar_4_estacoes.png`), Simulador 3D Interativo em Tempo Real (`06_SOL_simulador_solar_lunar_3d.html`) e `06_SOL_relatorio_insolacao_4_estacoes.md` baseados nos 4 vértices do terreno.
8. **Arquivos Blender 3D Completos (`07_3D_modelo_arquitetura.blend` e `08_3D_modelo_fachada.blend`)**: Modelo 3D em escala 1:1 contendo paredes com aberturas reais, soleiras, pisos sem Z-fighting, mobília 3D detalhada, fachada contemporânea, torre de caixa d'água + barrilete e painéis solares na cobertura.
9. **Pasta Única de Renders por Ambiente (`render/<NN>_<area>/`) + 9 Vistas da Fachada (`fachada/*.png`)**: Fotos, `camera.json` / `video_camera.json` e `video_frames/` organizados por ambiente para re-renderização seletiva com `--only`.
10. **Pasta Curada de Apresentação ao Cliente (`portfolio/`)**: As melhores fotos selecionadas e pós-processadas + `Prancha_Editorial_Resumo_Cliente.png` (4K) + `Portfolio_Apresentacao_Cliente.html`.
11. **Vídeos de Apresentação e Tour Virtual com Mini-Mapa (`09_VID_apresentacao_ambientes.mp4` e `10_VID_tour_virtual_cinema.mp4`)**.

---

## Pipeline Passo a Passo

### Etapa 1: Interpretação Multimodal, Caixa d'Água, Sustentabilidade e Validação Anti-Colisão
Consulte as skills **`arquite-planejamento-espacial`**, **`arquite-caixa-dagua`** e **`arquite-sustentavel`**:
```powershell
python ".agents/skills/arquite-caixa-dagua/scripts/place_water_tank.py" "<caminho>/project_spec.json"
python ".agents/skills/arquite-sustentavel/scripts/apply_sustainable_standard.py" "<caminho>/project_spec.json"
python ".agents/skills/arquite-planejamento-espacial/scripts/validate_layout.py" "<caminho>/project_spec.json"
```
Garanta que o validador retorne `STATUS: VALIDADO COM SUCESSO (0 erros de colisão, sobreposição ou paredes saindo de portas/janelas!)`.

### Etapa 2: Estudo Solar e Lunar das 4 Estações pelos 4 Pontos do Terreno
Consulte a skill **`arquite-estudo-solar-lunar`**:
```powershell
python ".agents/skills/arquite-estudo-solar-lunar/scripts/generate_sun_moon_4seasons.py" "<caminho>/project_spec.json" "<pasta_saida>/estudo_solar_lunar" --coords "<P1;P2;P3;P4>"
```

### Etapa 3: Cotagem Precisa, Plantas CAD 2D e Planta Baixa Humanizada
Consulte **`arquite-cotas-precisas`**, **`arquite-cad-plantas`** e **`arquite-planta-humanizada`**:
```powershell
python ".agents/skills/arquite-cad-plantas/scripts/generate_cad_plans.py" "<caminho>/project_spec.json" "<pasta_saida>"
python ".agents/skills/arquite-planta-humanizada/scripts/generate_humanized_plan.py" "<caminho>/project_spec.json" "<pasta_saida>/04_ARQ_planta_humanizada.png"
```

### Etapa 4: Curadoria de Objetos (`arquite-biblioteca-objetos`) e Modelagem 3D no Blender
Antes de montar a cena 3D (e durante a especificação de decoração pelas skills de interiores/paisagismo):
1. **Solicitar Inventário**: consultar `.agents/skills/arquite-biblioteca-objetos/INVENTARIO_OBJETOS.md` (ou `python ".agents/skills/arquite-biblioteca-objetos/scripts/update_inventory.py" --list` / `--check "<termo>"`).
2. **Itens Existentes → Reutilizar e Recolorir**: referenciar `"asset_id": "<slug>"` no `project_spec.json` e definir `"color": "#HEX"` (e opcionalmente `"color_overrides"`) conforme a paleta do ambiente — **nunca recriar um objeto que já existe na biblioteca**.
3. **Itens Faltantes → Solicitar Criação**: se algum móvel, planta, decoração ou veículo desejado não existir no inventário, acionar a skill **`arquite-biblioteca-objetos`** para modelar, renderizar 4 vistas e atualizar o inventário antes de executar o `build_blender_house.py`.

Em seguida, consulte **`arquite-blender-3d`**:
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b -P ".agents/skills/arquite-blender-3d/scripts/build_blender_house.py" -- "<caminho>/project_spec.json" "<pasta_saida>/07_3D_modelo_arquitetura.blend"
```

### Etapa 5: Renderização dos Cômodos, Fachada (Manhã/Tarde/Noite) e Curadoria Fotográfica para o Cliente
Consulte **`arquite-render-comodos`**, **`arquite-fachada`** e **`arquite-fotografia-apresentacao`**:
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b "<pasta_saida>/07_3D_modelo_arquitetura.blend" -P ".agents/skills/arquite-render-comodos/scripts/render_blender_views.py" -- "<caminho>/project_spec.json" "<pasta_saida>/render"
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b "<pasta_saida>/07_3D_modelo_arquitetura.blend" -P ".agents/skills/arquite-fachada/scripts/build_and_render_facade.py" -- "<caminho>/project_spec.json" "<pasta_saida>/fachada"
python ".agents/skills/arquite-fotografia-apresentacao/scripts/curate_best_photos.py" "<pasta_saida>"
```

### Etapa 6: Geração dos Vídeos de Apresentação e Tour Virtual com Mini-Mapa
Consulte **`arquite-video-tour`**:
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b "<pasta_saida>/07_3D_modelo_arquitetura.blend" -P ".agents/skills/arquite-video-tour/scripts/render_walkthrough_video.py" -- "<caminho>/project_spec.json" "<pasta_saida>"
```

### Etapa 7: Auditoria Final de Qualidade e Aprovação (`arquite-qualidade-revisao`)
Consulte **`arquite-qualidade-revisao`** e **`arquite-video-revisao`** antes de encerrar a entrega.
