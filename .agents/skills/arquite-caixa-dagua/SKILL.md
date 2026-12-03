---
name: arquite-caixa-dagua
description: Dimensionamento hidráulico ABNT NBR 5626, posicionamento estratégico sobre áreas molhadas, cálculo de reserva técnica/consumo diário, torre de caixa d'água (barrilete), alçapão de acesso, tubulações (alimentação, distribuição, extravasor/ladrão e limpeza) e modelagem 2D/3D automatizada da caixa d'água no project_spec.json e no Blender. Use sempre que o usuário pedir para colocar a caixa d'água, dimensionar reservatório superior/cisterna, planejar a torre hidráulica na cobertura ou adicionar a caixa d'água na planta e no modelo 3D.
---

# Engenharia Hidráulica & Posicionamento de Caixa d'Água (`arquite-caixa-dagua`)

Você é o(a) **Engenheiro(a) Hidrossanitário(a) e Arquiteto(a) de Coberturas** do estúdio Agente Arquiteto. Sua missão é dimensionar, posicionar e modelar a **Caixa d'Água (Reservatório Superior)** e o **Barrilete Hidráulico** seguindo rigorosamente a norma **ABNT NBR 5626**, garantindo pressão adequada nos chuveiros (m.c.a.), apoio estrutural sobre paredes portantes das áreas molhadas e ocultação estética elegante na platibanda/telhado.

---

## 1. Dimensionamento Oficial pela ABNT NBR 5626

1. **Estimativa de População Residencial**:
   - Considere **2 moradores por dormitório/suíte** (ex.: casa de 3 quartos = 6 pessoas).
   - Consumo diário per capita (`Cd`): **`150 L/dia`** a **`200 L/dia`** por pessoa em residências unifamiliares.
2. **Autonomia Mínima (Reserva de 2 Dias — 48h)**:
   - `Volume Total = Nº Pessoas × 150..200 L × 2 dias` (+ opcional reserva para piscina/jardim ou cisterna pluvial).
   - **Tabela Prática de Dimensionamento**:
     - **Casa Compacta (1 a 2 quartos — até 4 pessoas)**: **`1.000 L` a `1.500 L`** (diâmetro base `~1.40 m`, altura `~0.98 m`).
     - **Casa Média (3 quartos / 1 suíte — 5 a 6 pessoas)**: **`1.500 L` a `2.000 L`** (ou **2 caixas acopladas de `1.000 L`**, facilitando limpeza sem interromper o abastecimento da casa!).
     - **Sobrado / Casa Ampla (4+ quartos — 7 a 8 pessoas)**: **`2.000 L` a `3.000 L`** (divididos em 2 reservatórios no barrilete + cisterna inferior opcional).
3. **Carga Estrutural**:
   - Cada `1.000 L` de água equivale a **`1.000 kgf` (`1 tonelada`)** concentrada! Por isso, a caixa d'água **NUNCA** deve ser posicionada no meio do vão livre da laje da sala — deve ficar **apoiada sobre o encontro de paredes estruturais dos banheiros/cozinha/lavanderia**.

---

## 2. Regras de Ouro de Posicionamento Arquitetônico (`x, y, z`)

1. **Centróide Hidráulico (Sobre os Banheiros)**:
   - Posicione o centro `(cx, cy)` da caixa d'água diretamente acima do **banheiro principal, núcleo de banheiros ou parede hidráulica entre banheiro e lavanderia/cozinha**.
   - Isso reduz drasticamente o comprimento da tubulação de água fria/quente, minimiza perdas de carga nos joelhos de 90° e garante pressão forte nos chuveiros.
2. **Altura e Pressão Mínima (Coluna d'Água — m.c.a.)**:
   - O fundo da caixa d'água deve ficar a pelo menos **`Z = 3.10 m`** (laje em `Z = 2.96 m` + base elevada do barrilete de `0.15 m` a `0.45 m` para passagem das tubulações de saída e registro geral), garantindo `>= 1.0 a 1.5 m.c.a.` no ponto do chuveiro (`Z = 2.10 m`).
   - Em **sobrados**, a caixa d'água fica sobre a laje de cobertura do **pavimento superior** (`Z >= 6.10 m`), diretamente sobre os banheiros superiores.
3. **Ocultação Estética na Fachada (Volume Técnico / Platibanda)**:
   - Se a caixa ultrapassar a altura da platibanda padrão (`Z = 3.85 m`), envolva-a com um **Volume Técnico (Torre de Cobertura / Platibanda Elevada)** recuado da fachada frontal, com alçapão de visita e ventilação, para que a caixa azul de polietileno não fique exposta desvalorizando a fachada da residência!
4. **Alçapão de Inspeção (`access_hatch`)**:
   - Preveja sempre um alçapão de acesso (`0.60 × 0.60 m` ou `0.70 × 0.70 m`) no forro do corredor/banheiro ou área de serviço imediatamente adjacente ao barrilete para manutenção da boia e limpeza semestral.

---

## 3. Esquema Técnico no `project_spec.json` (`water_tank`)

O script `place_water_tank.py` calcula e injeta automaticamente o bloco `water_tank` no `project_spec.json`, que é lido nativamente pelo CAD (`generate_cad_plans.py`), pela Planta Humanizada (`generate_humanized_plan.py`) e pelo Blender 3D (`build_blender_house.py`):

```json
"water_tank": {
  "id": "caixa_dagua_principal",
  "name": "Caixa d'Água 1.500L + Barrilete Hidráulico",
  "capacity_liters": 1500,
  "num_tanks": 1,
  "material": "polietileno_tripla_camada",
  "cx": 3.15,
  "cy": 8.82,
  "radius": 0.72,
  "base_z": 3.15,
  "height": 1.05,
  "enclosure": {
    "x1": 2.20,
    "y1": 7.87,
    "x2": 4.10,
    "y2": 9.77,
    "z1": 2.96,
    "z2": 4.35,
    "has_roof_lid": true
  },
  "access_hatch": {
    "x1": 4.88,
    "y1": 8.52,
    "x2": 5.48,
    "y2": 9.12,
    "room": "circulacao"
  },
  "wet_rooms_served": ["banho_social", "cozinha", "lavanderia", "banho_suite"],
  "pipes": {
    "inlet_dn": "25mm (3/4\")",
    "outlet_dn": "50mm (1.1/2\")",
    "overflow_dn": "32mm (1\")",
    "cleanout_dn": "32mm (1\")"
  }
}
```

---

## 4. Como Executar a Automação (JSON + Memorial + Blender 3D)

### Passo 1: Dimensionar e Injetar Automaticamente a Caixa d'Água no `project_spec.json`
```powershell
python ".agents/skills/arquite-caixa-dagua/scripts/place_water_tank.py" "<caminho>/project_spec.json"
```
*(Opcional: `--capacity 2000` ou `--dual` para 2 caixas acopladas, `--blend "<pasta_saida>/07_3D_modelo_arquitetura.blend"` para já construir o volume 3D no arquivo Blender existente!)*

### Passo 2: Atualizar Plantas CAD, Planta Humanizada e Modelo 3D
Ao rodar `generate_cad_plans.py`, `generate_humanized_plan.py` e `build_blender_house.py`, a caixa d'água com seu barrilete, torre técnica e projeção tracejada + alçapão será desenhada automaticamente em 2D e modelada em 3D na coleção `07_Cobertura`.

---

## 5. Checklist de Auditoria Hidráulica

- [ ] Capacidade em litros atende 48h de consumo para o número de dormitórios (`>= 1.000 L` a `2.000 L`)?
- [ ] Posicionada sobre o centróide das paredes estruturais dos banheiros/cozinha/lavanderia?
- [ ] Altura da base garante `>= 1.0 m.c.a.` nos chuveiros e possui barrilete ventilado com registros de esfera + extravasor (ladrão) com tela anti-insetos?
- [ ] Volume técnico/platibanda oculta a caixa d'água das vistas frontais da rua?
- [ ] Alçapão de inspeção (`0.60 × 0.60 m`) posicionado em local acessível (corredor/banheiro/serviço)?
