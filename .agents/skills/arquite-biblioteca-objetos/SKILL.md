---
name: arquite-biblioteca-objetos
description: >-
  Biblioteca centralizada oficial de objetos 3D domésticos no Blender (móveis,
  utensílios, luminárias, eletrodomésticos, veículos de garagem, plantas,
  jardim e decoração) com inventário atualizado (INVENTARIO_OBJETOS.md),
  importação com recolorização PBR por instância (asset_library.py) e criação
  sob demanda com 4 vistas em estúdio (0°, 90°, 180°, 270°). Use SEMPRE que
  qualquer agente ou usuário for decorar a casa/jardim/garagem (para consultar
  o inventário antes de posicionar objetos) ou precisar criar um objeto 3D que
  ainda não existe na biblioteca.
---

# Blender Home Objects — Biblioteca Centralizada de Objetos 3D, Inventário e Recolorização

Esta skill gerencia a **biblioteca oficial e única** de objetos 3D do estúdio Agente Arquiteto (`.agents/skills/arquite-biblioteca-objetos/blender_objects/`).

## Protocolo Oficial de Integração com Todos os Agentes (OBRIGATÓRIO)

Sempre que qualquer skill de interiores, paisagismo, fachada, planejamento espacial ou modelagem 3D (`arquite-interior-*`, `arquite-paisagismo-jardim`, `arquite-consultor-botanico`, `arquite-planejamento-espacial`, `arquite-blender-3d`, `arquite-fachada`, `arquite-mestre`) for mobiliar ou decorar qualquer ambiente (casa, jardim, área gourmet, varanda, garagem etc.), **DEVE seguir estritamente estas 3 regras**:

1. **Passo 1 — Solicitar / Consultar o Inventário Primeiro**:
   - Leia [INVENTARIO_OBJETOS.md](./INVENTARIO_OBJETOS.md) ou execute:
     ```powershell
     python ".agents/skills/arquite-biblioteca-objetos/scripts/update_inventory.py" --list
     python ".agents/skills/arquite-biblioteca-objetos/scripts/update_inventory.py" --check "<termo>"
     ```
2. **Passo 2 — Se o Item JÁ EXISTIR → Reutilizar e Aplicar a Cor Desejada (NUNCA recriar)**:
   - **NÃO** recrie o objeto apenas por causa de cor ou ambiente diferente.
   - A skill solicitante deve referenciar o `slug` existente no `project_spec.json` (`"asset_id": "<slug>"` ou `"<ambiente>/<slug>"`) e informar a cor desejada da paleta do ambiente em `"color": "#RRGGBB"` (e opcionalmente `"color_overrides": {"<material_ou_parte>": "#RRGGBB"}`).
   - O utilitário [scripts/asset_library.py](./scripts/asset_library.py) (já integrado ao `arquite-blender-3d/scripts/build_blender_house.py`) importa o `.blend` detalhado, isola os materiais da instância e aplica a recolorização PBR preservando texturas (veios de madeira, tramas de tecido, bump, vidros e metais).
3. **Passo 3 — Se o Item NÃO EXISTIR → Solicitar Criação a esta Skill**:
   - Somente quando o objeto (ou equivalente direto) não existir em **nenhum** ambiente do inventário, a skill solicitante deve pedir à `arquite-biblioteca-objetos` a criação do novo objeto (informando ambiente, nome, medidas reais e detalhes).
   - Após criar o objeto, renderizar as 4 vistas (`000.png`..`270.png`), validar visualmente e atualizar `INVENTARIO_OBJETOS.md`, o novo `slug` passa a ficar disponível imediatamente para toda a equipe.

## Localização Oficial da Biblioteca (OBRIGATÓRIO)

Todos os objetos **DEVEM** ficar dentro da pasta **`blender_objects/` desta própria skill**:

```text
<skill_dir>/
├── SKILL.md
├── INVENTARIO_OBJETOS.md            # Inventário oficial atualizado (OBRIGATÓRIO consultar e manter)
├── blender_objects/                 # Biblioteca oficial de todos os objetos 3D
│   ├── area_externa/<slug>/
│   ├── area_gourmet/<slug>/
│   ├── banheiro/<slug>/
│   ├── cozinha/<slug>/
│   ├── escritorio/<slug>/
│   ├── garagem/<slug>/
│   ├── lavanderia/<slug>/
│   ├── plantas_jardim/<slug>/
│   ├── quarto_casal/<slug>/
│   ├── quarto_solteiro/<slug>/
│   └── sala/<slug>/
├── scripts/
│   ├── asset_library.py             # Importação limpa + posicionamento + recolorização PBR por instância
│   ├── studio_render.py             # Helper de estúdio fotográfico e materiais PBR
│   └── update_inventory.py          # Atualiza INVENTARIO_OBJETOS.md, lista (--list/--json) e busca duplicidades (--check)
├── references/
│   └── modeling-guidelines.md
└── examples/
    └── coffee_mug_example.py
```

**NUNCA** crie novos objetos fora de `<skill_dir>/blender_objects/<ambiente>/<slug>/`.

## Fluxo de Trabalho Obrigatório

### 0. Verificar se o Objeto Já Existe em QUALQUER Ambiente (OBRIGATÓRIO)

**Antes de modelar qualquer item solicitado**, você **DEVE**:

1. Consultar [INVENTARIO_OBJETOS.md](./INVENTARIO_OBJETOS.md) **ou** executar:
   ```powershell
   python "<skill_dir>\scripts\update_inventory.py" --check "<nome_ou_palavra_chave>"
   ```
2. **Verificar TODOS os ambientes, não apenas o ambiente pedido!**
   - Muitos objetos servem para vários cômodos e **não devem ser duplicados**:
     - Exemplos: `banqueta_alta`, `geladeira_duplex`, `freezer_horizontal`, `freezer_vertical`, `balcao_pia`, `mesa_jantar` (em `cozinha/`); `churrasqueira_alvenaria`, `mesa_jardim_externa` (em `area_externa/`); `cadeira_escritorio`, `escrivaninha_estudos` (em `quarto_solteiro/`); `vaso_planta_chao`, `estante_livreiro` (em `sala/`); `toalheiro_cesto_roupa` (em `banheiro/`).
   - Considere também sinônimos e variações de nome (ex.: "geladeira" vs `geladeira_duplex`, "sofá" vs `sofa_3_lugares`, "ipê amarelo" vs `arvore_ipe_ornamental`, "rosa" vs `planta_rosa`).
3. **Regra de decisão:**
   - **Se o objeto já existir em qualquer ambiente:** **NÃO crie novamente.** Informe ao agente/usuário que o objeto já existe, mostrando o `asset_id` (`<ambiente>/<slug>`), o caminho do `.blend` e das imagens prontas, para que a skill solicitante reutilize o modelo e aplique a cor desejada (`color` / `color_overrides` via `asset_library.py`).
   - **Só crie um novo objeto** se ele realmente não existir na biblioteca **ou** se for solicitada explicitamente uma variação **geométrica** diferente (ex.: "formato em L", "mesa redonda em vez de retangular", "sem pés para painel"). **Nunca** crie um novo objeto apenas para mudar a cor!

### 1. Localizar o executável do Blender

No Windows, procure nesta ordem:
1. `blender` no `PATH` (`where.exe blender`)
2. `C:\Program Files\Blender Foundation\Blender *\blender.exe` (preferir a versão mais recente)

### 2. Planejar o objeto com medidas reais e detalhes

Antes de escrever o script, leia [references/modeling-guidelines.md](./references/modeling-guidelines.md) e decomponha o objeto doméstico em **subcomponentes reais** (nunca um cubo ou cilindro genérico):

- **Dimensões reais em metros** (ex.: cadeira ~0,45 m de assento; caneca ~0,095 m de altura; mesa ~0,75 m).
- **Estrutura + detalhes secundários + microdetalhes**:
  - Chanfros/arredondamentos (`Bevel` ou `Subdivision`) — nenhum objeto real tem quinas perfeitamente afiadas.
  - Espessura real em partes ocas (`Solidify` em xícaras, cúpulas, caixas, portas).
  - Componentes funcionais visíveis: pés/sapatas, puxadores, dobradiças, parafusos, botões, cabos, costuras, almofadas com abaulamento, encaixes, frisos, tampas, rótulos ou painéis.
  - **Nenhuma peça flutuando ou vazando** de forma errada.
- **Materiais PBR realistas**: use os geradores procedurais de [scripts/studio_render.py](./scripts/studio_render.py) (`make_wood`, `make_metal`, `make_ceramic`, `make_fabric`, `make_plastic`, `make_glass`, `make_rubber`) ou os helpers compartilhados em `blender_objects/house_common.py`, `blender_objects/sala/sala_common.py`, `blender_objects/cozinha/kitchen_common.py`.
- **Orientação padrão**: a **frente** do objeto deve apontar para **`-Y`** (para que `000.png` mostre a frente, `090.png` a lateral direita, `180.png` a traseira e `270.png` a lateral esquerda).

### 3. Escrever o script do objeto dentro da skill

Crie o script dentro da pasta da skill em:
`<skill_dir>/blender_objects/<ambiente>/<slug>/build_<slug>.py`

O script deve:
1. Importar `studio_render` (diretamente de `<skill_dir>/scripts/` ou via `house_common` / `sala_common` / `kitchen_common`).
2. Chamar `studio_render.reset_scene()`.
3. Criar uma coleção para o objeto (`col = studio_render.create_collection("<NomeObjeto>")`) e colocar **todas** as peças nela.
4. Modelar cada peça com detalhes, aplicar `smooth_object(...)` e atribuir materiais PBR.
5. Chamar `studio_render.finalize_and_render(...)` gerando `<slug>.blend`, `000.png`, `090.png`, `180.png` e `270.png` na mesma pasta `<skill_dir>/blender_objects/<ambiente>/<slug>/`.

### 4. Executar no Blender em modo headless

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" --background --python "<skill_dir>\blender_objects\<ambiente>\<slug>\build_<slug>.py"
```

Verifique que o comando terminou com código `0` e que os 5 arquivos foram gerados (`<slug>.blend`, `000.png`, `090.png`, `180.png`, `270.png`).

### 5. Validação Visual Obrigatória

**Sempre** inspecione as imagens geradas usando `read_file` (`000.png`, `090.png`, `180.png`, `270.png`):
- Proporções e reconhecimento imediato.
- Junções limpas (sem peças flutuando, sem z-fighting, sem peças vazando).
- Enquadramento, iluminação e orientação (`000.png` frente, `180.png` traseira).

Se detectar qualquer problema visual, ajuste o script e re-renderize antes de entregar.

### 6. Atualizar o Inventário Oficial (OBRIGATÓRIO)

Após criar, corrigir, mover ou remover qualquer objeto, **sempre** execute:

```powershell
python "<skill_dir>\scripts\update_inventory.py"
```

Isso garante que [INVENTARIO_OBJETOS.md](./INVENTARIO_OBJETOS.md) esteja sempre 100% atualizado para evitar duplicidades futuras. Se o projeto também tiver `revisor_server.py` na raiz do workspace, rode `python revisor_server.py --catalog-only` para atualizar o revisor HTML.

## Entregáveis ao Usuário

Ao concluir, informe os links clicáveis para:
- O script Python de modelagem (`build_<slug>.py`)
- O arquivo `.blend`
- As 4 fotos (`000.png`, `090.png`, `180.png`, `270.png`)
- Confirmação de que [INVENTARIO_OBJETOS.md](./INVENTARIO_OBJETOS.md) foi atualizado (ou, se já existia, o caminho do objeto reutilizado).
