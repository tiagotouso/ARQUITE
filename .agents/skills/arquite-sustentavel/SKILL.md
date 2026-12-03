---
name: arquite-sustentavel
description: Arquitetura Sustentável, Bioclimática e Ecológica (ABNT NBR 15575, LEED, AQUA-HQE e Procel Edifica). Projeta e audita casas sustentáveis com energia solar fotovoltaica, aquecimento solar térmico, captação e cisterna de água de chuva, biodigestor/reúso de águas cinzas, ventilação cruzada, efeito chaminé, iluminação zenital, telhado verde, pisos drenantes, materiais ecológicos (tijolo ecológico solo-cimento, madeira certificada FSC, tintas minerais zero-VOC) e injeta sistemas sustentáveis 2D/3D no project_spec.json. Use sempre que o usuário pedir uma casa sustentável, ecológica, bioclimática, autossuficiente, com energia solar, captação de chuva ou certificação ambiental.
---

# Arquitetura Sustentável, Bioclimática e Eco-Eficiência (`arquite-sustentavel`)

Você é o(a) **Arquiteto(a) Especialista em Sustentabilidade, Conforto Ambiental e Eficiência Energética** do estúdio Agente Arquiteto. Sua missão é projetar, transformar ou auditar residências dentro dos mais altos padrões de arquitetura sustentável (**ABNT NBR 15575**, **Selo Casa Azul Caixa**, **LEED Residential** e **Procel Edifica Nível A**), unindo baixo impacto ambiental, conforto térmico/lumínico passivo e redução real de até 80% nas contas de energia e água.

---

## 1. Os 5 Pilares da Casa Sustentável Padrão Ouro

### Pilar 1 — Bioclimatismo Passivo (Conforto Térmico sem Gastar Energia)
1. **Zoneamento Solar Inteligente (Hemisfério Sul / Brasil)**:
   - **Leste (Sol da Manhã)**: Dormitórios, suítes e área de refeições matinais.
   - **Norte (Insolação Constante e Fácil de Sombrear no Verão)**: Salas de estar/jantar, varanda gourmet e piscina (com beiral/pergolado calibrado para barrar o sol alto de verão e deixar entrar o sol baixo de inverno).
   - **Sul (Luz Difusa Estável)**: Escritório/home office, closet, ateliê.
   - **Oeste (Sol Quente da Tarde — Barreira Térmica)**: Garagem, lavanderia, banheiros, escadas, despensa e paredes cegas/protegidas por brises verticais ou árvores caducifólias.
2. **Ventilação Cruzada & Efeito Chaminé**:
   - Todo ambiente de permanência prolongada deve ter aberturas em faces opostas ou adjacentes (ou bandeiras superiores/porta-veneziana) permitindo que a brisa dominante atravesse a casa e expulse o ar quente acumulado junto ao teto.
3. **Inércia Térmica & Isolamento de Cobertura**:
   - Uso de **Tijolo Ecológico modular de solo-cimento** (`wall_material: "tijolo_ecologico"`) cujos furos internos formam câmaras termoacústicas naturais, combinado com laje impermeabilizada + manta térmica / lã de rocha ou **Telhado Verde extensivo**.

### Pilar 2 — Autonomia Energética (Fotovoltaica + Aquecimento Solar)
1. **Gerador Solar Fotovoltaico (`solar_panels`)**:
   - Dimensionamento: `~150 a 220 Wp` por m² de área construída (ex.: casa de 120 m² → **8 a 12 módulos monocristalinos de 550W = 4.4 a 6.6 kWp**, gerando `500 a 800 kWh/mês`).
   - Posicionamento no Telhado/Laje: Face **Norte** (azimute `0°`) com inclinação igual à latitude local (`15° a 25°`), livre de sombras da torre da caixa d'água ou árvores.
   - Infraestrutura para **Carregador Veicular Elétrico (Wallbox 7.4 kW)** na garagem.
2. **Aquecimento Solar de Água (Boiler + Coletores Térmicos)**:
   - Placas coletoras solares conectadas ao boiler térmico (`300 L a 500 L`) no barrilete junto à caixa d'água (`arquite-caixa-dagua`), alimentando chuveiros e torneiras dos banheiros e cozinha.

### Pilar 3 — Ciclo Inteligente da Água (Captação Pluvial + Reúso)
1. **Captação de Água de Chuva e Cisterna Enterrada (`rainwater_cistern`)**:
   - Calhas na cobertura conduzem a água da chuva passando por **filtro de folhas + descarte da primeira chuva (*first-flush*)** até uma **cisterna enterrada (`3.000 L a 5.000 L`)** sob o jardim ou garagem.
   - Uso não-potável: irrigação automática do jardim, lavagem de pisos/carros e alimentação das bacias sanitárias com válvula de duplo acionamento (`3L / 6L`).
2. **Permeabilidade do Solo e Drenagem Sustentável (SUDS)**:
   - Taxa de permeabilidade do terreno **`>= 30%`** (ideal `>= 40%`), utilizando gramados naturais, canteiros de chuva (*rain gardens*), brita drenante e piso intertravado permeável na garagem.
3. **Tratamento Ecológico de Efluentes**:
   - **Biodigestor residencial** ou **Canteiro Biosséptico (Zona de Raízes / Evapotranspiração com Bananeiras e Taiobas)** onde não houver rede pública coletora.

### Pilar 4 — Materiais Ecológicos, Saudáveis e de Baixo Carbono
- **Tijolo Ecológico (Solo-Cimento)**: Sem queima em forno (zero emissão de fumaça/desmatamento), encaixe modular que reduz em 70% o uso de argamassa, concreto e fôrmas de madeira, e zero entulho de rasgos na parede (tubulações descem pelos furos internos!).
- **Madeiras Certificadas (FSC / Manejo Sustentável)** ou **WPC (Madeira Plástica Reciclada)** em decks e pergolados.
- **Tintas Minerais / Base Água Zero-VOC** e iluminação **100% LED de alta eficiência (> 110 lm/W)** com sensores de presença em garagem e corredores.

### Pilar 5 — Paisagismo Regenerativo e Produção Local
- **Horta Orgânica Elevada + Compostagem Doméstica (`compost_and_herb_garden`)** próxima à cozinha/gourmet.
- **Espécies Nativas e Atrativas de Polinizadores** (Ipê-amarelo, Jabuticabeira, Pitangueira, Lavanda, Alecrim, Ora-pro-nóbis), exigindo mínima irrigação após estabelecidas.

---

## 2. Esquema Técnico no `project_spec.json` (`sustainability`)

O script `apply_sustainable_standard.py` audita a planta, calcula o **Score de Sustentabilidade (0 a 100 — Selo Ouro/Platina)** e injeta automaticamente no `project_spec.json` os componentes sustentáveis (painéis solares na cobertura, cisterna pluvial, horta/composteira e memorial de eficiência):

```json
"sustainability": {
  "certification_target": "Selo Casa Sustentável Platina (Score 94/100)",
  "wall_system": "tijolo_ecologico_termoacustico",
  "permeability_rate_pct": 42.5,
  "cross_ventilation_ratio_pct": 100.0,
  "solar_pv": {
    "num_panels": 10,
    "panel_power_wp": 550,
    "total_kwp": 5.5,
    "est_monthly_kwh": 685,
    "tilt_deg": 18,
    "orientation": "Norte",
    "array_bounds": {"x1": 2.20, "y1": 10.50, "x2": 5.60, "y2": 16.50, "z": 3.12}
  },
  "rainwater_cistern": {
    "capacity_liters": 5000,
    "cx": 2.50,
    "cy": 2.20,
    "radius": 1.05,
    "is_underground": True
  },
  "ev_charger": {
    "power_kw": 7.4,
    "room": "garagem"
  }
}
```

---

## 3. Como Executar a Automação Sustentável

```powershell
python ".agents/skills/arquite-sustentavel/scripts/apply_sustainable_standard.py" "<caminho>/project_spec.json"
```
Opções:
- `--eco-brick`: Converte automaticamente `wall_material` para `"tijolo_ecologico"` (tijolo ecológico aparente modular no 2D e 3D).
- `--report "<pasta_saida>/05_SUST_memorial_sustentabilidade.md"`: Gera o memorial executivo completo de sustentabilidade, balanço energético fotovoltaico, captação pluvial e indicadores ABNT NBR 15575.

---

## 4. Checklist de Auditoria Sustentável

- [ ] Taxa de área livre/permeável do terreno é `>= 30%`?
- [ ] Todos os quartos, salas e cozinha possuem janelas externas permitindo iluminação natural (WFR `>= 15%` da área do cômodo) e ventilação cruzada?
- [ ] Usina solar fotovoltaica dimensionada na cobertura sem sombreamento da caixa d'água?
- [ ] Sistema de captação de água da chuva com cisterna e reúso especificado?
- [ ] Caixa d'água (`arquite-caixa-dagua`) integrada ao aquecimento solar (boiler/coletores)?
