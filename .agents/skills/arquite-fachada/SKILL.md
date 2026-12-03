---
name: arquite-fachada
description: Modelagem 3D arquitetônica e renderização fotorrealista de fachadas residenciais no Blender a partir do project_spec.json e 07_3D_modelo_arquitetura.blend (platibandas escalonadas, pórtico estruturado de garagem, beiral/marquise, painel ripado de madeira, revestimento em pedra, pingadeiras, arandelas cênicas e renders diurno, 3/4 e crepúsculo iluminado). Use sempre que o usuário pedir para criar, melhorar ou renderizar a fachada de uma casa.
---

# Design e Renderização de Fachada Arquitetônica (`arquite-fachada`)

Esta skill transforma a frente básica do modelo 3D (`07_3D_modelo_arquitetura.blend`) em uma **fachada residencial contemporânea completa**, derivada 100% das coordenadas reais do `project_spec.json`, sem alterar a planta interna e preservando a compatibilidade com vistas aéreas de corte.

## Elementos Arquitetônicos Construídos (`08_Fachada_e_Cobertura`)

Todos os elementos da fachada são organizados na coleção dedicada **`08_Fachada_e_Cobertura`** (permitindo ligá-la para renders de fachada e ocultá-la facilmente em vistas axonométricas internas):

1. **Volumetria de Platibandas Escalonadas**:
   - Platibanda principal da fachada frontal (`Z = 2.96 m` até `3.85 m`) com recuo/pingadeira metálica preta no topo (`Z = 3.85..3.91 m`).
   - Volume de destaque (pórtico/moldura avançada `0.45 m` em concreto aparente ou grafite) envolvendo o bloco da Sala de Estar e a entrada social.
   - Laje de cobertura ocultável sobre o bloco frontal para impedir vazamento de céu azul nas vistas frontais ao nível do olhar.
2. **Pórtico Estruturado da Garagem**:
   - Pilares estruturais apoiados no piso (`Z = 0.04..2.92 m`) sustentando a viga frontal de amarração e as vigas de madeira do pergolado (eliminando vigas "flutuando" sem apoio).
   - Opção de acabamento amadeirado Cumaru/Freijó com contraste em aço preto fosco.
3. **Revestimentos Nobres PBR na Fachada**:
   - **Painel Ripado 3D em Madeira Freijó** emoldurando a porta de entrada principal.
   - **Painel em Pedra Natural / Travertino** na lateral frontal ou pilar de destaque.
   - **Molduras externas (pingadeiras/alhetas)** em alumínio preto nas esquadrias frontais.
4. **Iluminação Cênica e Funcional da Garagem e Fachada**:
   - **Iluminação de Teto na Garagem**: 2 perfis/plafons LED lineares (`4000K` branco neutro funcional, `Garagem_Plafon_0/1` + `Area Lights` direcionadas para o piso e veículos) instalados sob a cobertura/pergolado da garagem, com ajuste automático de intensidade para Manhã, Tarde e Noite.
   - Arandelas arquitetônicas de **duplo facho (up/down)** com luz quente (`3000K`) na fachada e nos pilares da garagem.
   - Balizadores baixos de jardim ao longo das pisadas do acesso social.
   - Canteiro frontal estruturado com vegetação ornamental baixa.

## 9 Imagens Entregues (`<pasta_saida>/fachada/` — 3 Ângulos × 3 Horários)

A skill renderiza automaticamente **9 imagens fotográficas** combinando **3 ângulos** (Esquerda, Centro e Direita) com **3 horários de iluminação** (Manhã, Tarde e Noite):

| # | Arquivo | Ângulo | Horário / Iluminação |
| :---: | :--- | :--- | :--- |
| 01 | `Fachada_01_Esquerda_Manha.png` | Lado Esquerdo (3/4 Oeste) | Manhã (sol fresco Leste + céu azul claro) |
| 02 | `Fachada_02_Centro_Manha.png` | Centro (Frontal) | Manhã (sol fresco Leste + céu azul claro) |
| 03 | `Fachada_03_Direita_Manha.png` | Lado Direito (3/4 Leste) | Manhã (sol fresco Leste + céu azul claro) |
| 04 | `Fachada_04_Esquerda_Tarde.png` | Lado Esquerdo (3/4 Oeste) | Tarde (*Golden Hour* quente + sombras longas) |
| 05 | `Fachada_05_Centro_Tarde.png` | Centro (Frontal) | Tarde (*Golden Hour* quente + sombras longas) |
| 06 | `Fachada_06_Direita_Tarde.png` | Lado Direito (3/4 Leste) | Tarde (*Golden Hour* quente + sombras longas) |
| 07 | `Fachada_07_Esquerda_Noite.png` | Lado Esquerdo (3/4 Oeste) | Noite (arandelas duplo facho + balizadores + luz interna) |
| 08 | `Fachada_08_Centro_Noite.png` | Centro (Frontal) | Noite (arandelas duplo facho + balizadores + luz interna) |
| 09 | `Fachada_09_Direita_Noite.png` | Lado Direito (3/4 Leste) | Noite (arandelas duplo facho + balizadores + luz interna) |

## Como Executar

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b "<pasta_saida>/07_3D_modelo_arquitetura.blend" -P ".agents/skills/arquite-fachada/scripts/build_and_render_facade.py" -- "<caminho>/project_spec.json" "<pasta_saida>/fachada"
```

### Flags Opcionais
- `--save-blend`: Salva a coleção `08_Fachada_e_Cobertura` no próprio `07_3D_modelo_arquitetura.blend` (por padrão a fachada é salva em `<pasta_saida>/08_3D_modelo_fachada.blend` para manter o arquivo de corte interno intacto).
- `--style contemporanea|minimalista|tropical`: Define a paleta de materiais da fachada (padrão: `contemporanea`).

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
