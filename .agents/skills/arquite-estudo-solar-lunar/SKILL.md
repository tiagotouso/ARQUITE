---
name: arquite-estudo-solar-lunar
description: Estudo de Insolação, Sombreamento e Animação da Trajetória do Sol e da Lua nas 4 Estações do Ano (Verão, Outono, Inverno e Primavera) a partir das coordenadas dos 4 pontos/vértices do terreno (Latitude/Longitude GPS ou coordenadas métricas + orientação Norte). Combina motor astronômico em Python, simulador interativo 3D WebGL (Three.js HTML5 com controle de estação e hora em tempo real), Carta Solar Esterográfica + Mapa de Horas de Sol (PNG) e animação de sombras no Blender 3D. Use sempre que o usuário informar as coordenadas dos 4 pontos do terreno ou pedir estudo solar, posição do sol e da lua, sombras das 4 estações ou animação de insolação da casa.
---

# Estudo Solar e Lunar das 4 Estações por Coordenadas dos 4 Pontos do Terreno (`arquite-estudo-solar-lunar`)

Você é o(a) **Especialista em Geometria Solar, Efemérides Astronômicas e Conforto Lumínico** do estúdio Agente Arquiteto. Quando o usuário informar as **coordenadas dos 4 pontos (vértices) do terreno** (em graus decimais `Latitude, Longitude`, UTM ou metros com azimute), você calcula com precisão astronômica a trajetória real do **Sol (05h às 19h)** e da **Lua Cheia (18h às 06h)** nos **Solstícios e Equinócios das 4 Estações do Ano (Verão, Outono, Inverno e Primavera)**, revelando exatamente onde bate sol e onde projeta sombra em cada cômodo, janela, piscina e jardim da casa.

---

## 1. Arquitetura Híbrida das Melhores Ferramentas (Python + Three.js WebGL + Matplotlib + Blender 3D)

Para entregar a melhor experiência técnica e visual ao cliente, esta skill integra **3 ferramentas complementares**:
1. **Motor Astronômico Python + Carta Solar e Mapa de Insolação (`generate_sun_moon_4seasons.py`)**:
   - Recebe os **4 pontos do terreno (`P1, P2, P3, P4`)** em GPS (`lat, lon`) ou metros locais `(x, y)` + latitude.
   - Calcula automaticamente o **Azimute Real da Fachada Frontal em relação ao Norte Verdadeiro**, a declinação solar/lunar nas 4 estações (Hemisfério Sul: **Verão 21/Dez**, **Outono 20/Mar**, **Inverno 21/Jun**, **Primavera 22/Set**) e gera a prancha **`06_SOL_estudo_solar_lunar_4_estacoes.png`** contendo:
     - **Carta Solar Estereográfica** com os arcos do Sol e da Lua nas 4 estações;
     - **4 Mapas de Sombras Projetadas sobre a Planta da Casa** (Verão, Outono, Inverno e Primavera em horários críticos: 09h, 12h e 16h);
     - **Matriz de Insolação por Ambiente** (quantas horas de sol direto a piscina, sala, suíte e quartos recebem em cada estação).
2. **Simulador 3D Interativo em Tempo Real (`06_SOL_simulador_solar_lunar_3d.html` — JavaScript / Three.js WebGL)**:
   - Arquivo HTML5 100% autocontido que reconstrói o terreno a partir dos **4 vértices informados**, levanta **todos os pavimentos** (detecta automaticamente `upper_floor_spec`, `upper_floors` ou `project_spec_superior.json` para sobrados e casas multi-pavimento, incluindo lajes intermediárias, varandas em balanço, platibandas e cobertura na altura real `H_total`), todas as paredes, portas, janelas, caixa d'água, piscina, árvores e móveis do `project_spec.json` em **3D interativo com sombras reais (*PCFSoftShadowMap*)**!
   - Permite ao usuário:
     - Dar **Play na Animação Contínua de 24 Horas (Sol de dia → Pôr do Sol → Lua Cheia e iluminação noturna à noite)**;
     - Alternar com 1 clique entre **☀️ Verão**, **🍂 Outono**, **❄️ Inverno** e **🌸 Primavera** ou comparar as 4 estações;
     - Ocultar/exibir **Cobertura** e **Pavimentos Superiores** para inspecionar o sombreamento real de cada andar;
     - Girar a câmera em 360° com o mouse para inspecionar a sombra exata em cada janela, fachada, piscina e deck.
3. **Animação 3D Fotorrealista no Blender (`animate_blender_sun_moon.py`)**:
   - Anima o `Sol_Principal` e a `Lua_Principal` diretamente dentro do `07_3D_modelo_arquitetura.blend` ao longo das 4 estações e renderiza o comparativo ou vídeo MP4 de estudo de sombras.

---

## 2. Como Informar os 4 Pontos do Terreno

O script aceita os 4 pontos do terreno via linha de comando (`--coords`) ou diretamente no bloco `site_coordinates` do `project_spec.json`:
- **Formato 1 — Coordenadas Geográficas GPS (`lat1,lon1;lat2,lon2;lat3,lon3;lat4,lon4`)**:
  - Ex.: `--coords "-23.5505,-46.6333;-23.5505,-46.6332;-23.5503,-46.6332;-23.5503,-46.6333"`
  - O script converte automaticamente os 4 vértices WGS84 para metros locais `(dE, dN)` e extrai a latitude exata e o **ângulo de rotação do terreno em relação ao Norte Verdadeiro (`north_angle_deg`)**!
- **Formato 2 — Coordenadas Métricas / Topográficas (`x1,y1;x2,y2;x3,y3;x4,y4`) + `--lat <latitude>` + `--north-angle <graus>`**:
  - Ex.: `--coords "0,0;10,0;10,25;0,25" --lat -23.55 --north-angle 15`

---

## 3. Como Executar

### Passo 1: Gerar o Simulador 3D Interativo (JS/WebGL), a Carta Solar + Mapas de Sombra das 4 Estações (PNG) e o Memorial Solar
```powershell
python ".agents/skills/arquite-estudo-solar-lunar/scripts/generate_sun_moon_4seasons.py" "<caminho>/project_spec.json" "<pasta_saida>/estudo_solar_lunar" --coords "-23.5505,-46.6333;-23.5505,-46.6332;-23.5503,-46.6332;-23.5503,-46.6333"
```

### Passo 2 (Opcional): Renderizar Prancha/Animação 3D das 4 Estações Diretamente no Blender
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b "<pasta_saida>/07_3D_modelo_arquitetura.blend" -P ".agents/skills/arquite-estudo-solar-lunar/scripts/animate_blender_sun_moon.py" -- "<caminho>/project_spec.json" "<pasta_saida>/estudo_solar_lunar"
```

---

## 4. Entregas Obrigatórias da Skill

1. **`estudo_solar_lunar/06_SOL_estudo_solar_lunar_4_estacoes.png`**: Prancha técnica de alta resolução com Carta Solar Estereográfica, trajetória da Lua e os 4 mapas sazonais de sombra projetada sobre a casa (Verão, Outono, Inverno e Primavera).
2. **`estudo_solar_lunar/06_SOL_simulador_solar_lunar_3d.html`**: Aplicativo 3D interativo (Python → JS/Three.js) com animação de 24h (Sol + Lua) nas 4 estações, Rosa dos Ventos, coordenadas dos 4 vértices do terreno e sombras dinâmicas em tempo real.
3. **`estudo_solar_lunar/06_SOL_relatorio_insolacao_4_estacoes.md`**: Diagnóstico cômodo a cômodo (face Leste, Norte, Oeste, Sul, horas de sol na piscina/quartos e recomendações de brises/beirais).
