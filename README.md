# 🏛️ ARQUITE — Estúdio de Arquitetura Gerido por Agentes de IA

> **🤖 33 Skills Especializadas** · **🔌 Multi-Harness (Antigravity, Claude, Codex, GPT, Cursor, Windsurf)** · **📐 CAD 2D + 3D Blender + Vídeos** · **📜 ABNT NBR 5626 & NBR 15575** · **🏠 Residencial & Comercial**

> **Transforme um rascunho, foto, esquema ou simples descrição textual em um projeto arquitetônico completo — com plantas técnicas CAD, planta humanizada, estudo solar/lunar, modelo 3D no Blender, renders fotorrealistas, portfólio comercial e vídeos de tour virtual.**

---

## 📋 Sobre o Projeto

O **ARQUITE** é um ecossistema modular e **multi-harness** de **agentes e skills de Inteligência Artificial** voltado à elaboração completa de **projetos de construção residencial e comercial**.

Por ser estruturado no padrão aberto de skills em `.agents/skills/`, o **ARQUITE é agnóstico de plataforma (*multi-harness*)** e pode ser executado em diferentes ambientes e agentes de IA — como **Antigravity**, **Claude (Claude Code)**, **GPT / Codex**, **Cursor**, **Windsurf** e demais ferramentas compatíveis com skills e execução local de scripts.

Funciona como um **estúdio digital multidisciplinar**: em vez de depender de prompts genéricos, o projeto organiza o trabalho em **12 papéis especializados** e **33 skills dedicadas** (coordenadas pelo agente **`arquite-mestre`**). Cada especialista cuida de uma disciplina — do planejamento espacial e validação matemática anti-colisão até o design de interiores, paisagismo, hidráulica, sustentabilidade, iluminação, modelagem 3D, fotografia e edição de vídeo.

### ✨ Como funciona na prática?
Você não precisa começar com um arquivo técnico pronto. Basta fornecer:
- 📝 **Uma descrição em texto** (ex.: dimensões do terreno, número de ambientes, estilo arquitetônico, necessidades comerciais ou residenciais);
- ✏️ **Um croqui ou esquema desenhado à mão**;
- 📷 **Uma foto ou imagem de referência**;
- 📍 **Opcionalmente, as coordenadas do terreno** (para estudo solar e lunar real nas 4 estações).

A partir daí, os agentes interpretam o briefing, geram a especificação métrica unificada (`project_spec.json`) e executam automaticamente toda a esteira de projeto até a auditoria final de qualidade.

---

## 🖼️ Exemplo Real Gerado pelo ARQUITE — Casa da Praia (10×30 m)

Amostra real gerada pelos agentes do **ARQUITE** na pasta [`Casa da Praia/`](./Casa%20da%20Praia) (lote 10×30 m com lazer frontal, garagem para 2 carros, área gourmet integrada e 4 suítes):

![Fachada Principal — Casa da Praia](./Casa%20da%20Praia/portfolio/01_HERO_Fachada_Golden_Hour.png)

### 📸 Galeria da Fachada (Manhã, Tarde e Noite)

| Período | Vista Esquerda | Vista Central | Vista Direita |
| :--- | :---: | :---: | :---: |
| **☀️ Manhã** | ![Fachada Esquerda Manhã](./Casa%20da%20Praia/fachada/Fachada_01_Esquerda_Manha.png) | ![Fachada Centro Manhã](./Casa%20da%20Praia/fachada/Fachada_02_Centro_Manha.png) | ![Fachada Direita Manhã](./Casa%20da%20Praia/fachada/Fachada_03_Direita_Manha.png) |
| **🌅 Tarde (Golden Hour)** | ![Fachada Esquerda Tarde](./Casa%20da%20Praia/fachada/Fachada_04_Esquerda_Tarde.png) | ![Fachada Centro Tarde](./Casa%20da%20Praia/fachada/Fachada_05_Centro_Tarde.png) | ![Fachada Direita Tarde](./Casa%20da%20Praia/fachada/Fachada_06_Direita_Tarde.png) |
| **🌙 Noite (Cênica)** | ![Fachada Esquerda Noite](./Casa%20da%20Praia/fachada/Fachada_07_Esquerda_Noite.png) | ![Fachada Centro Noite](./Casa%20da%20Praia/fachada/Fachada_08_Centro_Noite.png) | ![Fachada Direita Noite](./Casa%20da%20Praia/fachada/Fachada_09_Direita_Noite.png) |

---

## 🚀 Como Começar

### 1. Pré-requisitos
Para aproveitar o pipeline completo (CAD 2D, 3D, renders e vídeos), recomenda-se ter instalado no ambiente:
- **Qualquer Harness / Agente de IA compatível (Multi-Harness)**: **Antigravity (`agy`)**, **Claude Code**, **OpenAI Codex / GPT**, **Cursor**, **Windsurf** ou outro agente capaz de ler `.agents/skills/` e executar comandos locais;
- **Python 3.10+** (para validação espacial, plantas CAD, planta humanizada, hidráulica, estudo solar e pós-produção);
- **Blender 5.x** (para modelagem 3D automatizada, biblioteca de objetos, renders de cômodos, fachada e animação);
- **FFmpeg** (para composição, colorização e masterização dos vídeos finais).

### 2. Como instalar a partir do GitHub

Repositório oficial: **[https://github.com/tiagotouso/ARQUITE/tree/main](https://github.com/tiagotouso/ARQUITE/tree/main)**

#### Passo 1 — Clonar o repositório via Git
No terminal (PowerShell, CMD, Bash ou Terminal do macOS/Linux), execute:

```bash
git clone https://github.com/tiagotouso/ARQUITE.git
cd ARQUITE
```

> 💡 **Não tem Git instalado?** Acesse [github.com/tiagotouso/ARQUITE](https://github.com/tiagotouso/ARQUITE/tree/main), clique no botão verde **`<> Code`** → **`Download ZIP`** e extraia a pasta no seu computador.

#### Passo 2 — Instalar as dependências Python básicas
```bash
pip install pillow numpy
```

#### Passo 3 — Ativar as skills no seu Harness (Multi-Harness)

Você pode usar o **ARQUITE** de duas formas:

##### Opção A — Direto na pasta clonada (Recomendado)
1. Abra a pasta `ARQUITE` clonada no seu harness preferido (**Antigravity**, **Claude Code**, **OpenAI Codex / GPT**, **Cursor**, **Windsurf**, etc.).
2. O diretório `.agents/skills/` é descoberto automaticamente e as **33 skills `arquite-*`** já ficam prontas para uso imediato.

##### Opção B — Instalação global no Harness (usar em qualquer pasta)
Dentro da pasta `ARQUITE`, copie as pastas `arquite-*` de `.agents/skills/` para o diretório global de skills do seu agente:

| Harness / Agente | Caminho das Skills (Global) | Comando rápido (Windows PowerShell) |
| :--- | :--- | :--- |
| **Antigravity (`agy`) / Padrão `.agents`** | `~/.agents/skills/` | `Copy-Item ".agents\skills\arquite-*" "$env:USERPROFILE\.agents\skills\" -Recurse -Force` |
| **Claude Code** | `~/.claude/skills/` *(ou `.claude/skills/` no projeto)* | `Copy-Item ".agents\skills\arquite-*" "$env:USERPROFILE\.claude\skills\" -Recurse -Force` |
| **Codex / GPT** | `~/.codex/skills/` *(ou `.agents/skills/` no workspace)* | `Copy-Item ".agents\skills\arquite-*" "$env:USERPROFILE\.codex\skills\" -Recurse -Force` |
| **Cursor / Windsurf** | Workspace `.agents/skills/` | Abra a pasta `ARQUITE` como workspace ou referencie `.agents/skills/` nas regras. |

> 💡 **Em Linux / macOS**, use `mkdir -p ~/.agents/skills && cp -r .agents/skills/arquite-* ~/.agents/skills/` (ajustando o destino para `~/.claude/skills/` ou `~/.codex/skills/` conforme o harness).

### 3. Programas recomendados para visualizar os arquivos gerados
Para conseguir abrir, navegar e conferir todos os arquivos que o **ARQUITE** gera (3D, plantas técnicas, simuladores interativos e vídeos), instale as ferramentas gratuitas abaixo:

| Tipo de Arquivo Gerado | Programa Recomendado (Gratuito) | Onde Baixar |
| :--- | :--- | :--- |
| **Modelos 3D** (`07_3D_*.blend`, `08_3D_*.blend`) | **Blender** *(obrigatório para abrir/editar o 3D e renderizar)* | [blender.org/download](https://www.blender.org/download/) |
| **Plantas Técnicas CAD** (`.dwg` e `.dxf`) | **Autodesk DWG TrueView**, **LibreCAD** ou **QCAD** | [autodesk.com](https://www.autodesk.com/viewers) · [librecad.org](https://librecad.org/) |
| **Pranchas PDF, Portfólio HTML e Simulador Solar 3D** (`.pdf`, `.html`) | **Google Chrome**, **Microsoft Edge** ou **Firefox** | Já instalado no sistema |
| **Vídeos Cinematográficos** (`09_VID_*.mp4`, `10_VID_*.mp4`) | **VLC Media Player** ou player nativo do sistema | [videolan.org/vlc](https://www.videolan.org/vlc/) |
| **Execução dos Scripts & Vídeo** (`.py`, composição MP4) | **Python 3.10+** e **FFmpeg** | [python.org](https://www.python.org/downloads/) · [ffmpeg.org](https://ffmpeg.org/download.html) |

### 4. Iniciando um novo projeto
Abra o agente nesta pasta e descreva o que deseja construir ou envie seu croqui/imagem. Exemplos de comandos:

```text
Crie um projeto completo de casa térrea moderna em um terreno de 10x25m,
com garagem para 2 carros, sala integrada com cozinha americana, 3 quartos
(sendo 1 suíte com closet), área gourmet com piscina e padrão sustentável.
```

```text
A partir deste esquema [anexar croqui/foto], monte o projeto completo de
um espaço comercial/consultório com recepção, 3 salas de atendimento,
copa, lavabo acessível e fachada contemporânea.
```

```text
Faça o estudo solar e lunar das 4 estações para o projeto usando as
coordenadas dos 4 vértices do terreno e gere o portfólio de apresentação.
```

---

## 🎯 Entregas Geradas Automaticamente

Ao final da orquestração completa, o diretório do projeto recebe um pacote pronto para revisão técnica e apresentação ao cliente:

| Categoria | Arquivos / Artefatos Entregues (Padrão Técnico ARQUITE) |
| :--- | :--- |
| **Especificação Única** | `project_spec.json` — Fonte única da verdade (*Single Source of Truth*) em metros, validada contra colisões, sobreposições e erros geométricos. |
| **Plantas Técnicas CAD** | `01_ARQ_planta_baixa`, `02_ARQ_planta_baixa_cotada` (cotas auditadas com erro `0.000 m`) e `03_ARQ_planta_layout_paisagismo` em `.dxf`, `.dwg`, `.pdf`, `.svg` e `.png`. |
| **Planta Humanizada** | `04_ARQ_planta_humanizada.png` — Representação colorida de alta resolução com pisos, texturas, mobiliário, vegetação, sombras, norte e legenda. |
| **Hidráulica & Sustentabilidade** | Dimensionamento de caixa d'água/barrilete (ABNT NBR 5626) + `05_SUST_memorial_sustentabilidade.md` (energia solar, cisterna pluvial e bioclimatismo NBR 15575). |
| **Estudo Solar & Lunar (4 Estações)** | `06_SOL_estudo_solar_lunar_4_estacoes.png` (Carta Solar + mapas de sombra), `06_SOL_simulador_solar_lunar_3d.html` (WebGL 3D interativo) e `06_SOL_relatorio_insolacao_4_estacoes.md`. |
| **Modelagem 3D (Blender)** | `07_3D_modelo_arquitetura.blend` e `08_3D_modelo_fachada.blend` em escala 1:1 com aberturas reais, mobiliário reutilizável PBR, cobertura, caixa d'água e painéis solares. |
| **Renders & Fachada** | Pasta única `render/<NN>_<area>/` (fotos, `camera.json`, `video_camera.json` e `video_frames/` por ambiente com re-render seletivo `--only`) + 9 vistas da fachada (`fachada/*.png`). |
| **Portfólio Comercial** | Pasta `portfolio/` com curadoria editorial, prancha resumo 4K (`Prancha_Editorial_Resumo_Cliente.png`) e `Portfolio_Apresentacao_Cliente.html`. |
| **Vídeos Cinematográficos** | `09_VID_apresentacao_ambientes.mp4` (apresentação pausada) e `10_VID_tour_virtual_cinema.mp4` (tour 24 FPS com Mini-Mapa dinâmico). |

---

## 🤖 Quadro de Agentes e Skills Especializadas

O ecossistema conta com **12 papéis coordenados** distribuídos em `.agents/skills/`:

| # | Papel no Estúdio | Skills Especializadas |
| :-: | :--- | :--- |
| **01** | 🎬 **Diretor Executivo** | `arquite-mestre` — Orquestração completa de ponta a ponta até a entrega final. |
| **02** | 📐 **Arquiteto Projetista** | `arquite-planejamento-espacial`, `arquite-cotas-precisas`, `arquite-cad-plantas`, `arquite-planta-humanizada`, `arquite-fachada`. |
| **03** | 💧 **Hidráulica & Sustentabilidade** | `arquite-caixa-dagua` (ABNT NBR 5626) e `arquite-sustentavel` (ABNT NBR 15575, solar, reúso e eficiência). |
| **04** | ☀️ **Especialista Solar & Lunar** | `arquite-estudo-solar-lunar` — Insolação, sombreamento e trajetórias do Sol e da Lua nas 4 estações. |
| **05** | 🏗️ **Modelador 3D & Biblioteca** | `arquite-blender-3d` e `arquite-biblioteca-objetos` (inventário centralizado de objetos 3D com recolorização PBR e criação sob demanda). |
| **06** | 🛋️ **Design de Interiores** | 10 especialistas dedicados: `sala`, `quarto`, `cozinha`, `banheiro`, `closet`, `varanda`, `area-servico`, `area-lazer`, `escritorio` e `hall-circulacao`. |
| **07** | 🌳 **Paisagismo & Botânica** | `arquite-paisagismo-jardim` e `arquite-consultor-botanico`. |
| **08** | 💡 **Iluminação & Cores** | `arquite-interior-cores-iluminacao` e `arquite-render-comodos`. |
| **09** | 📸 **Fotografia & Portfólio** | `arquite-fotografia-apresentacao` e `arquite-video-planejamento`. |
| **10** | 🎞️ **Animador 3D** | `arquite-video-animacao` — Câmeras suaves a 24 FPS com trajetórias anti-colisão. |
| **11** | ✂️ **Editor Cinematográfico** | `arquite-video-tour`, `arquite-video-pos-producao` e `arquite-video-entrega`. |
| **12** | 🔍 **Diretor de Qualidade (QA)** | `arquite-qualidade-revisao` e `arquite-video-revisao` — Auditoria cruzada antes da entrega. |

---

## 🔄 Fluxo do Pipeline

```mermaid
flowchart LR
    A["Briefing / Croqui / Foto"] --> B["1. Planejamento Espacial\n+ Hidráulica + Sustentabilidade\n+ Validação Anti-Colisão"]
    B --> C["2. Estudo Solar & Lunar\n(4 Estações + Simulador 3D)"]
    C --> D["3. Plantas CAD 2D\n+ Cotas Precisas\n+ Planta Humanizada"]
    D --> E["4. Biblioteca de Objetos\n+ Modelo 3D no Blender"]
    E --> F["5. Renders de Ambientes\n+ Fachada + Portfólio"]
    F --> G["6. Vídeos Cinematográficos\ncom Mini-Mapa"]
    G --> H["7. Auditoria Final (QA)\n& Entrega ao Cliente"]
```

---

## 📂 Estrutura do Repositório

```text
ARQUITE - 2026/
├── .agents/
│   └── skills/                           # 33 skills arquitetônicas + skill-creator
│       ├── arquite-mestre/             # Orquestrador principal do estúdio
│       ├── arquite-biblioteca-objetos/ # Inventário e assets 3D reutilizáveis (.blend)
│       ├── arquite-blender-3d/         # Construtor automatizado 3D no Blender
│       ├── arquite-cad-plantas/        # Gerador de plantas CAD (DXF/DWG/PDF/PNG/SVG)
│       ├── arquite-estudo-solar-lunar/ # Motor astronômico + simulador WebGL Three.js
│       ├── arquite-interior-*/         # Especialistas de interiores por ambiente
│       ├── arquite-video-*/            # Esteira completa de vídeo cinematográfico
│       └── ...
├── Casa da Praia/                        # Projeto de exemplo completo (10x30m — padrão técnico ARQUITE)
│   ├── estudo_solar_lunar/               # Carta solar, relatório e simulador 3D WebGL
│   ├── fachada/                          # 9 vistas da fachada (manhã, tarde e noite)
│   ├── portfolio/                        # Melhores fotos curadas, prancha 4K e portfólio HTML
│   └── render/                           # Renders e video_frames separados por ambiente + camera.json
├── .gitignore                            # Regras de arquivos ignorados no Git
└── README.md                             # Documentação principal do projeto
```

---

## 🗺️ Em Desenvolvimento — Integração com Ferramentas & Contribuição da Comunidade

O **ARQUITE** está em evolução contínua. Estamos estruturando a arquitetura futura do projeto em torno de **integrações profundas com ferramentas técnicas**, organizadas em três pilares principais — e **toda a comunidade está convidada a participar, sugerir melhorias e contribuir**:

| Pilar | Ferramenta / Tecnologia | Escopo e Responsabilidades |
| :--- | :--- | :--- |
| **1. CAD 2D & Documentação** | **CAD / CadCraft** | Desenhos técnicos, plantas 2D, medidas e cotas, cortes, elevações, fachadas e documentação executiva. |
| **2. Visualização & 3D** | **Blender** | Modelagem 3D paramétrica, biblioteca de mobiliário, materiais PBR, iluminação, ambientação, renders fotorrealistas e animações. |
| **3. BIM & Compatibilização** | **OpenBIM / IFC** *(em desenvolvimento)* | Integração entre disciplinas (arquitetura, estrutural, hidráulica e elétrica), metadados inteligentes dos elementos construtivos e detecção automática de interferências (*clash detection*). |

### 🤝 Como a comunidade pode ajudar
Se você é arquiteto, engenheiro, desenvolvedor, artista 3D ou entusiasta de IA, há várias formas de fortalecer o **ARQUITE**:
- **Novas Skills e Disciplinas**: propor ou criar skills especializadas (ex.: projetos comerciais, estrutural, elétrico, acessibilidade NBR 9050, orçamento/quantitativos);
- **Integração CAD / CadCraft**: expandir geração automática de cortes, fachadas técnicas 2D, carimbos e pranchas normatizadas;
- **Biblioteca 3D (Blender)**: contribuir com novos objetos `.blend`, materiais PBR e melhorias nos scripts de renderização;
- **BIM e Compatibilização**: ajudar a estruturar a exportação/integração IFC (ex.: *IfcOpenShell* / *Bonsai BIM*) e regras de compatibilização entre disciplinas;
- **Testes e Feedback**: testar o fluxo com diferentes terrenos, croquis e tipologias (residenciais e comerciais) e reportar melhorias.

---

## ⚠️ Aviso Técnico

Os projetos, memoriais, dimensionamentos e representações técnicas gerados pelo **ARQUITE** servem como **estudo preliminar, anteprojeto, visualização 3D e apoio à concepção arquitetônica**. Para aprovação legal em prefeituras, emissão de alvarás e execução em obra, todo projeto deve ser revisado e assinado por um profissional habilitado (**Arquiteto e Urbanista — CAU** ou **Engenheiro Civil — CREA**) com a respectiva RRT/ART.

---

<p align="center">
  <strong>ARQUITE</strong> — Arquitetura assistida por agentes de IA, do primeiro rascunho à entrega cinematográfica.
</p>
