---
name: arquite-cad-plantas
description: Geração determinística de plantas baixas em CAD (DXF, DWG, PNG, SVG, PDF) usando CADCraft CLI a partir do project_spec.json: Planta Limpa, Planta com Dimensões e Planta com Mobília e Jardim. Use sempre que precisar gerar arquivos CAD 2D técnicos, cotados ou mobiliados.
---

# Geração de Plantas Baixas em CAD (CADCraft CLI)

Esta skill utiliza o `C:\Program Files\CADCraft\cadcraft-cli.exe` para produzir três pacotes distintos de plantas técnicas 2D a partir do mesmo arquivo `project_spec.json` já validado:

1. **Planta Limpa (`01_ARQ_planta_baixa.dxf/.dwg/.png/.svg/.pdf`)**:
   - Contém exclusivamente a arquitetura construtiva:
     - `A-WALL` (Branco, 0.35 mm): Paredes internas, externas e muros de divisa com recorte automático nos vãos de portas, janelas e passagens.
     - `A-DOOR` (Verde, 0.18 mm): Folhas de porta com espessura `0.045 m` e arcos de abertura de 90°.
     - `A-GLAZ` (Ciano, 0.18 mm): Esquadrias de vidro (correr ou fixas/basculantes) perfeitamente encaixadas nos vãos das paredes.
     - `A-DETL` (Cinza 8, 0.13 mm): Linhas de soleira em todas as portas e vãos (`doors` e `openings`), box de banheiro e projeções sutis.
   - **Garantia**: Zero textos, zero cotas e zero móveis na Planta Limpa.

2. **Planta com Dimensões (`02_ARQ_planta_baixa_cotada.dxf/.dwg/.png/.svg/.pdf`)**:
   - Geometria base da Planta Limpa +
   - `A-TEXT` (Amarelo, 0.18 mm): Nome do ambiente, dimensões internas (`L x C m`) e área em `m²` centralizados no ponto `label_pos` de cada cômodo.
   - `A-DIMS` (Cor 30 / Laranja, 0.15 mm): Cotas lineares externas do lote, cotas parciais dos recuos e blocos da edificação utilizando o estilo `METROS`.

3. **Planta com Mobília e Jardim (`03_ARQ_planta_layout_paisagismo.dxf/.dwg/.png/.svg/.pdf`)**:
   - Geometria base da Planta Limpa +
   - `A-FURN` (Cor 40 / Dourado suave, 0.15 mm): Desenho técnico detalhado em vista superior de cada móvel (camas com travesseiros e dobra de lençol, sofás com encosto, braços e almofadas, mesa de jantar com 4 cadeiras, bancada de pia com cuba e torneira, fogão com 4 queimadores, geladeira, vaso sanitário com acoplada, lavatório, chuveiro, máquina de lavar, tanque, guarda-roupas, veículo na garagem).
   - `A-LAND` (Cor 82 / Verde paisagismo, 0.13 mm): Deck de madeira com réguas longitudinais, vigas do pergolado, sofá/poltronas do lounge relaxante, espreguiçadeira/rede, fonte/espelho d'água, pisadas/caminho de pedras, copas de árvores com ramificações radiais e arbustos ornamentais.
   - `A-TEXT-COMPACT` (Amarelo claro, 0.13 mm): Rótulos discretos posicionados onde não colidem com a mobília.

## Como Executar

```powershell
python ".agents/skills/arquite-cad-plantas/scripts/generate_cad_plans.py" "<caminho>/project_spec.json" "<pasta_saida>"
```

## Detalhes Técnicos Críticos do Script (`generate_cad_plans.py`)
- **Recorte Automático de Paredes**: Cada parede horizontal (`y` a `y+t`, de `x1` a `x2`) ou vertical (`x` a `x+t`, de `y1` a `y2`) verifica automaticamente todas as `doors`, `windows` e `openings` associadas ao seu `wall_id`, dividindo a parede em segmentos fechados com bonecas/testos precisos. Isso impede que linhas de parede cruzem vãos de porta.
- **Execução em Sessão Única do CADCraft CLI**: Todos os comandos (`--cmd`) são passados em uma única execução `cadcraft-cli.exe run --metric` por arquivo DXF, garantindo preservação de layers e `dimstyle`, seguido de `cadcraft-cli.exe convert` para `.dwg`, `.png`, `.svg` e `.pdf`.
