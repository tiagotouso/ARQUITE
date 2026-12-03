---
name: arquite-planta-humanizada
description: Geração de Planta Baixa Humanizada colorida de alta resolução e apresentação visual humanizada da casa com texturas de piso, grama, madeira, sombras projetadas, mobiliário detalhado e paisagismo. Use sempre que o usuário pedir planta humanizada ou casa humanizada.
---

# Planta Baixa Humanizada e Casa Humanizada

Esta skill transforma o `project_spec.json` em uma **Planta Baixa Humanizada (`04_ARQ_planta_humanizada.png`)** com padrão de apresentação comercial de arquitetura e imobiliária, além de orientar a geração da vista externa da **Casa Humanizada (`Casa_Humanizada_Exterior.png`)**.

## Características Visuais da Planta Humanizada

1. **Pisos e Revestimentos Realistas por Ambiente**:
   - **Área Externa / Jardim**: Gramado verde natural texturizado, canteiros floridos, caminho de pisadas em pedra natural clara.
   - **Local Relaxante**: Deck em réguas de madeira Cumaru/Ipê com sombreamento das vigas do pergolado e espelho d'água azul-turquesa com pedras ornamentais.
   - **Quartos**: Piso amadeirado aconchegante com réguas demarcadas.
   - **Sala e Cozinha**: Porcelanato acetinado claro com paginação sutil em grid (`0.80 x 0.80 m`).
   - **Banheiro e Área de Serviço**: Cerâmica clara antiderrapante com paginação (`0.60 x 0.60 m`) e box de vidro demarcado.
   - **Garagem**: Piso cimentício drenante / blocos intertravados com faixas verdes.
2. **Sombras Projetadas (Drop Shadows)**:
   - Paredes, móveis e copas das árvores projetam sombra suave a 45° (Sudeste), conferindo sensação imediata de profundidade e volume 3D na planta 2D.
3. **Mobiliário, Soleiras e Paisagismo Coloridos**:
   - Soleiras em pedra/granito desenhadas em todas as portas e vãos abertos (`doors` e `openings`); closets com divisórias internas e linha de cabideiro; guarda-roupas com divisão de portas orientada por `facing`; camas com travesseiros, colchas e mantas decorativas; sofás estofados com almofadas; tapetes; mesa de jantar com cadeiras e centro de mesa; eletrodomésticos em inox; louças sanitárias brancas; árvores e arbustos com múltiplas camadas de folhagem e flores.
4. **Quadro Técnico e Legenda**:
   - Título do projeto, quadro de áreas (Área do Terreno, Área Construída da Casa, Área de Jardim e Lazer, Garagem), Rosa dos Ventos (Norte) e Escala Gráfica em metros.

## Como Executar

```powershell
python ".agents/skills/arquite-planta-humanizada/scripts/generate_humanized_plan.py" "<caminho>/project_spec.json" "<pasta_saida>/04_ARQ_planta_humanizada.png"
```
