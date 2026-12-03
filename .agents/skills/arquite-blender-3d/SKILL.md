---
name: arquite-blender-3d
description: Construção automatizada do modelo 3D completo da casa no Blender (.blend) com paredes recortadas para portas e janelas, pisos sem Z-fighting, mobília 3D detalhada em cada cômodo, jardim paisagístico e área relaxante com deck e pergolado. Use sempre que precisar criar o arquivo Blender da casa.
---

# Modelagem 3D Completa no Blender (`07_3D_modelo_arquitetura.blend`)

Esta skill converte o `project_spec.json` diretamente em uma cena 3D completa e organizada por coleções no **Blender 5.1**, garantindo correspondência métrica 1:1 com as plantas CAD 2D.

## Prevenção de Problemas 3D Comuns

1. **Zero Z-Fighting (Conflito de Superfícies Coplanares)**:
   - Nunca coloque terreno, grama, caminhos, piso interno e tapetes na mesma cota `Z = 0.00`.
   - O script aplica uma hierarquia estrita de elevações (`Z`):
     - Entorno paisagístico verde estendido (`Entorno_Chao_Verde`, 360m+ ao redor do lote): `Z = -0.12` a `-0.02 m` (elimina qualquer área preta/vazia nas vistas aéreas)
     - Base do terreno/calçada perimetral (`Terreno_Base`): `Z = -0.10` a `0.00 m`
     - Gramado do jardim: `Z = 0.00` a `0.02 m`
     - Pisadas de pedra e piso da garagem: `Z = 0.02` a `0.045 m`
     - Deck de madeira da área relaxante: `Z = 0.02` a `0.08 m`
     - Laje/Piso interno dos cômodos: `Z = 0.00` a `0.06 m`
     - Tapetes internos: `Z = 0.062` a `0.072 m`
     - Paredes estruturais: iniciam em `Z = 0.06 m` até `Z = 2.96 m` (pé-direito livre `2.90 m`).
2. **Aberturas Reais nas Paredes 3D e Soleiras em Todas as Portas (Sem Portas "Coladas" ou Vãos sem Soleira)**:
   - Cada parede é subdividida/recortada nos intervalos exatos das portas (`doors`), janelas (`windows`) e vãos (`openings`):
     - Nas **portas**: a parede é aberta de `Z = 0.06` até `Z = 2.16 m`, mantendo a verga superior de `Z = 2.16` até `Z = 2.96 m`, **soleira de granito/pedra polida (`threshold_stone`)** sob todo o vão da parede (`Z = 0.01` até `Z = 0.068 m`, ou `0.072 m` em banheiros/portas externas com leve desnível chanfrado), batentes de madeira e folha da porta semiaberta (35°) acima da soleira.
     - Nos **vãos abertos (`openings`)**: filete/soleira de transição nivelada cobrindo a espessura da parede entre pisos adjacentes.
     - Nas **janelas**: a parede possui peitoril sólido (`Z = 0.06` até `sill`), vão aberto com esquadria metálica e vidro translúcido (`sill` até `sill + height`), e verga superior (`sill + height` até `2.96 m`).
3. **Biblioteca Oficial de Objetos 3D (`arquite-biblioteca-objetos`) + Recolorização PBR por Instância (OBRIGATÓRIO)**:
   - O script `build_blender_house.py` está integrado ao módulo `.agents/skills/arquite-biblioteca-objetos/scripts/asset_library.py`.
   - **Antes de decorar qualquer ambiente**, consulte o inventário da skill `arquite-biblioteca-objetos` (`INVENTARIO_OBJETOS.md` ou `update_inventory.py --check "<termo>"`):
     - **Se o objeto já existir**: informe `"asset_id": "<slug>"` (ou `"<ambiente>/<slug>"`) no `project_spec.json` e defina a cor desejada em `"color": "#HEX"` (e opcionalmente `"color_overrides": {"<parte>": "#HEX"}`). O `asset_library.py` importa o `.blend` detalhado de alta precisão, posiciona exatamente no piso (`Z = 0.06 m` interno ou cota correta do deck/garagem/jardim), rotaciona conforme `facing` e aplica a cor desejada sem recriar a geometria.
     - **Se o objeto NÃO existir**: solicite sua criação à skill **`arquite-biblioteca-objetos`** antes de gerar o modelo final da casa (evitando fallbacks genéricos).
   - **Itens arquitetônicos sob medida** (tapetes `rug`, closets abertos `closet`, guarda-roupas sob medida `wardrobe`, box de banheiro `shower`, bancadas `vanity`/`kitchen_sink`, deck, pergolado, piscina e ofurô) continuam gerados parametricamente com medidas exatas ao vão — a menos que um `asset_id` explícito seja informado no item.
   - **Closets (`type: "closet"` / `"closet_open"` / `"closet_module"`)**: **nunca** são modelados como caixa fechada! Possuem frente aberta orientada por `facing`, fundo, rodapé, **divisórias verticais internas**, **prateleiras para roupas dobradas**, **gaveteiros com puxadores**, **sapateira**, **cabideiros metálicos (simples/duplo)** e **maleiro superior**.
   - **Guarda-Roupas (`type: "wardrobe"`)**: modelados com corpo recuado, rodapé, **folhas de porta 3D individuais** com frisos/frestas reais (de abrir ou de correr conforme `door_style`), **puxadores metálicos** e **portas de maleiro superior independentes** quando `has_maleiro: true` (ativado automaticamente para alturas `>= 2.20 m`).
   - **Banheiros e Lavabos (`vanity` e `shower`)**: o espelho com moldura e a torneira da bancada (`vanity`) respeitam rigorosamente o `facing` para ficarem sempre **colados na parede traseira da pia** (nunca flutuando perpendicularmente fora da parede); o box de vidro temperado (`shower`) com trilho metálico e filete de granito é posicionado **apenas nos lados abertos para o interior do banheiro** (nunca grudado na parede de tijolo/alvenaria), com a ducha instalada na parede fechada oposta.
4. **Texturas Procedurais PBR Humanizadas (Shader Node Graphs)**:
   - Nunca use apenas cores sólidas chapadas (`Base Color` simples) que deixam o render com aparência de argila/plástico.
   - Construa árvores de nós (`ShaderNodeTexCoord` + `ShaderNodeMapping`) para cada família de material:
     - **Madeiras (`make_wood_mat`)**: Combina `ShaderNodeTexWave` (anéis e veios da madeira) + `ShaderNodeValToRGB` (dois tons naturais de madeira) + `ShaderNodeBump` conectado ao `Normal` para relevo tátil nos pisos de carvalho dos quartos, réguas individuais do deck Cumaru, pergolado, portas e móveis.
     - **Porcelanatos, Cerâmicas e Pastilhas de Piscina (`make_tile_mat`)**: Utiliza `ShaderNodeTexBrick` com proporção quadrada (`squash = 1.0`, `offset = 0.0`), linhas de rejunte reais e `ShaderNodeBump` nos frisos, além de baixa rugosidade (`roughness = 0.12..0.20`) para reflexo arquitetônico. O interior da piscina utiliza pastilhas azul-turquesa com degraus submersos.
     - **Grama Natural e Paisagismo (`make_grass_mat`)**: Utiliza `ShaderNodeTexNoise` multi-escala com `ColorRamp` (variação natural de verde-esmeralda e verde-oliva) e `Bump` forte (`0.55`) para textura de gramado vivo.
     - **Tecidos, Linho e Tapetes (`make_fabric_mat`)**: Trama micro-texturizada via `Noise`/`Bump` com `Sheen Weight` ativado para aspecto aveludado em sofás, roupas de cama, cortinas e tapetes.
     - **Água Cristalina com Ondulação (`make_water_mat`)**: Transmissão alta (`0.82`), baixa rugosidade (`0.04`) e `Noise` conectado ao `Bump` para simular pequenas ondas na superfície da piscina.
     - **Paredes com Textura de Reboco Fino (`make_stucco_mat`)**: Micro-relevo sutil de pintura acetinada.
5. **Coleções Organizadas no Arquivo `.blend`**:
   - `01_Terreno_e_Muros`
   - `02_Paredes_e_Pisos`
   - `03_Portas_e_Janelas`
   - `04_Mobilia_Interna`
   - `05_Jardim_e_Area_Relaxante`
   - `06_Iluminacao_e_Cameras`
   - `07_Cobertura_Telhado` (ocultável para renders internos/axonométricos).

## Como Executar

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b -P ".agents/skills/arquite-blender-3d/scripts/build_blender_house.py" -- "<caminho>/project_spec.json" "<pasta_saida>/07_3D_modelo_arquitetura.blend"
```
