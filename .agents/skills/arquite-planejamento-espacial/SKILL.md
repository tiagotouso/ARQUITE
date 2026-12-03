---
name: arquite-planejamento-espacial
description: Planejamento espacial arquitetônico, conversão de briefing/desenho/foto em coordenadas métricas (project_spec.json) e validação matemática anti-colisão de paredes, portas, janelas, mobília e jardim. Use sempre que precisar projetar o layout de uma casa, posicionar móveis sem sobreposição ou validar ergonomia e circulação.
---

# Planejamento Espacial Arquitetônico e Validação Anti-Colisão

Esta skill resolve os problemas mais críticos de projetos gerados por código: **objetos fora do lugar, móveis sobrepostos, portas batendo em móveis, paredes desalinhadas por conversão de pixels e falta de circulação**.

## Problemas Identificados no Modelo Básico (`projeto/gerar_planta_cadcraft.py`) e Como Evitá-los

1. **Proibição de Coordenadas baseadas em Pixels (`px_x`, `px_y`)**:
   - No modelo básico legado, as paredes eram definidas convertendo pixels de imagem (`add_wall_px(514.0, 455.0, ...)`), o que gerava espessuras de parede inconsistentes e medidas quebradas (`3.4327 m`, `9.6313 m`).
   - **Solução**: Trabalhe sempre diretamente em **metros** com precisão de 2 casas decimais e espessura de parede uniforme (`wall_thickness = 0.15 m`).
2. **Abertura Automática de Vãos em Paredes e Proibição de Parede Saindo de Porta/Janela (Anti T-Junction)**:
   - Em vez de desenhar dezenas de micro-segmentos de parede manualmente ao redor de cada porta e janela, defina as paredes estruturais contínuas (`walls_h` e `walls_v`) e liste `doors`, `windows` e `openings`. O gerador recorta matematicamente os vãos exatos nas paredes em 2D e 3D, inclusive aparando automaticamente qualquer parede perpendicular que invada acidentalmente o vão.
   - **Regra Crítica Anti-T-Junction**: **NUNCA** posicione uma porta (`door`), janela (`window`) ou passagem (`opening`) sobre o eixo onde uma parede perpendicular (`walls_v` ou `walls_h`) encontra a parede hospedeira! Se uma parede vertical tem `x = 4.80..4.95`, nenhuma porta ou janela na parede horizontal pode cruzar o intervalo `[4.70, 5.05]` — mantenha sempre **boneca mínima de `>= 0.10 m`** entre a face da parede perpendicular e o início da porta/janela.
3. **Prevenção de Sobreposição e Colisão (AABB + Arco de Porta)**:
   - Cada móvel possui uma caixa delimitadora `(x, y, w, h)` ou centro + dimensões + orientação (`N`, `S`, `E`, `W`), além de uma folga de uso (`clearance`).
   - O arco de giro de cada porta (`hinge_x, hinge_y, radius, quadrant`) é tratado como **zona proibida** para qualquer móvel.
4. **Orientação Funcional dos Móveis**:
   - Camas devem ter a cabeceira encostada a uma parede cega (sem porta) e espaço livre nas laterais (`>= 0.50 m`).
   - Sofás devem estar alinhados de frente para o rack/painel de TV.
   - Vasos sanitários e pias devem ficar encostados na parede hidráulica, fora do giro da porta do banheiro.
   - Armários, geladeira, fogão e bancadas devem deixar corredor livre de circulação (`>= 0.80 m`).

---

## Estrutura do Arquivo Canônico `project_spec.json`

Todo projeto deve ser salvo em um arquivo `project_spec.json` com a seguinte estrutura:

```json
{
  "project_name": "Casa Compacta com Jardim Relaxante 10x20",
  "lot": {
    "width": 10.0,
    "length": 20.0,
    "wall_thickness": 0.15
  },
  "house_bounds": {
    "x_min": 2.45,
    "x_max": 9.00,
    "y_min": 5.00,
    "y_max": 14.80
  },
  "walls_h": [
    {"id": "wh_front", "x1": 2.45, "x2": 9.00, "y": 5.00, "t": 0.15}
  ],
  "walls_v": [
    {"id": "wv_left", "y1": 5.00, "y2": 14.80, "x": 2.45, "t": 0.15}
  ],
  "doors": [
    {
      "id": "d_main",
      "wall_type": "h",
      "wall_id": "wh_front",
      "pos": 7.75,
      "width": 0.90,
      "height": 2.10,
      "hinge": "right",
      "swing": "+y",
      "room": "sala",
      "has_threshold": true
    }
  ],
  "windows": [
    {
      "id": "w_sala_front",
      "wall_type": "h",
      "wall_id": "wh_front",
      "pos": 5.85,
      "width": 1.50,
      "sill": 0.90,
      "height": 1.20,
      "sliding": true
    }
  ],
  "rooms": [
    {
      "id": "sala",
      "name": "SALA ESTAR/JANTAR",
      "x1": 5.50,
      "y1": 5.15,
      "x2": 8.85,
      "y2": 9.20,
      "floor_type": "porcelanato_bege",
      "label_pos": [7.18, 7.18],
      "is_indoor": true
    }
  ],
  "openings": [
    {
      "id": "op_coz_sala",
      "wall_type": "v",
      "wall_id": "wv_mid_social",
      "pos": 5.50,
      "width": 1.00,
      "height": 2.10
    }
  ],
  "furniture": [
    {
      "id": "sofa_sala",
      "type": "sofa",
      "asset_id": "sofa_3_lugares",
      "name": "Sofá 3 Lugares",
      "room": "sala",
      "x1": 8.00,
      "y1": 5.85,
      "x2": 8.80,
      "y2": 7.85,
      "height": 0.85,
      "facing": "-x",
      "color": "#C8B8A6",
      "color_overrides": {"wood": "#B8926A"}
    }
  ],
  "garden": [
    {
      "id": "deck_relax",
      "type": "deck",
      "name": "Deck Madeira & Pergolado",
      "x1": 2.45,
      "y1": 15.10,
      "x2": 8.85,
      "y2": 18.60,
      "is_walkable_surface": true
    }
  ]
}
```

## Como Validar o Layout (`validate_layout.py`)

Sempre execute o script de validação após criar ou editar o `project_spec.json`:

```powershell
python ".agents/skills/arquite-planejamento-espacial/scripts/validate_layout.py" "<caminho>/project_spec.json"
```

O script verifica automaticamente:
1. **Geometria dos Cômodos**: Se todos os cômodos estão dentro do terreno, sem sobreposição entre cômodos internos e com áreas calculadas exatamente.
2. **Contenção dos Móveis**: Se cada móvel (`furniture`) está 100% contido dentro dos limites internos `(x1, y1, x2, y2)` do seu respectivo cômodo (com tolerância zero de invasão de parede).
3. **Colisão Móvel vs. Móvel**: Verifica se nenhum par de móveis sólidos se sobrepõe (permitindo apenas que objetos do tipo `rug`/`tapete` fiquem sob mesas/sofás).
4. **Colisão Móvel vs. Abertura de Porta e Passagens**: Calcula a caixa de varredura (bounding box do quadrante de giro da porta + folga de entrada de 0.60m) de todas as portas e vãos (`openings`) e garante que nenhum móvel sólido bloqueie a passagem.
5. **Colisão no Jardim**: Garante que árvores, bancos, poltronas externas, piscina (`pool`) e carro na garagem não se sobreponham entre si nem invadam paredes da casa.
6. **Fidelidade Estrita de Elementos (`pool` vs. `pond`)**: Nunca substitua uma piscina (`type: "pool"`) por um lago natural de pedras/vitórias-régias (`pond`) a menos que o cliente peça explicitamente um lago. Em áreas de lazer residenciais com deck, utilize `type: "pool"` (piscina retangular com borda atérmica e degraus) de forma consistente no JSON, no CAD 2D, na Planta Humanizada, no Blender 3D e no prompt de apresentação humanizada.

Consulte `references/ergonomia_abnt_regras.md` para dimensões padrão de móveis e recuos recomendados.

---

## Integração Obrigatória com o Inventário de Objetos 3D (`arquite-biblioteca-objetos`)

Sempre que especificar, posicionar ou decorar com móveis, utensílios, luminárias, eletrodomésticos, plantas, itens de jardim ou veículos de garagem, **siga obrigatoriamente este fluxo**:

1. **Solicite / Consulte o Inventário Primeiro**:
   - Verifique `.agents/skills/arquite-biblioteca-objetos/INVENTARIO_OBJETOS.md` ou execute:
     ```powershell
     python ".agents/skills/arquite-biblioteca-objetos/scripts/update_inventory.py" --check "<termo>"
     ```
2. **Se o Item JÁ EXISTIR no Inventário → Reutilize e Aplique a Cor Desejada (NUNCA recrie)**:
   - Use o `slug` existente no campo `"asset_id"` do `project_spec.json` (ex.: `"asset_id": "sofa_3_lugares"`).
   - Defina a **cor desejada** da paleta do ambiente em `"color": "#HEX"` (e opcionalmente `"color_overrides": {"<material_ou_parte>": "#HEX"}`). O módulo `asset_library.py` importará o modelo pronto e aplicará a recolorização PBR preservando as texturas.
3. **Se o Item NÃO EXISTIR no Inventário → Solicite a Criação**:
   - Acione a skill **`arquite-biblioteca-objetos`** informando ambiente, nome, dimensões reais e detalhes desejados para criar o objeto na biblioteca oficial antes de finalizar a cena 3D.

---

## Itens Apoiados em Bancadas/Mesas (`z_base` e `is_tabletop`)

Para adicionar itens de vida real sobre bancadas de cozinha, mesas de centro/jantar ou painéis de TV (ex.: cafeteira, microondas, airfryer, vaso de orquídea, TV de painel):
- Defina `"z_base"` igual à altura do tampo de apoio (ex.: `0.92` na bancada da cozinha, `0.42` na mesa de centro) e `"is_tabletop": true` (ou `"is_wall_mounted": true` para TV/quadros).
- O validador `validate_layout.py` verifica automaticamente a sobreposição em 3D (eixo Z), permitindo que o objeto fique sobre a bancada/mesa enquanto ainda impede colisões entre dois objetos no mesmo tampo!
