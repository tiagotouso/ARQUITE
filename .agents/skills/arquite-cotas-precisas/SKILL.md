---
name: arquite-cotas-precisas
description: Cálculo determinístico e auditoria matemática de cotas arquitetônicas externas e parciais (ABNT) a partir do project_spec.json. Use sempre que precisar gerar, corrigir ou validar cotas em plantas baixas CAD para garantir 100% de precisão geométrica e soma exata igual às dimensões do terreno.
---

# Cotagem Arquitetônica Precisa e Auditável (`arquite-cotas-precisas`)

Esta skill elimina completamente erros de cotagem em plantas baixas (cotas fora de parede, números hardcoded de outros projetos, somas que não batem com o terreno e textos sobrepostos em micro-segmentos).

## Regras Matemáticas de Cotagem (ABNT NBR 6492)

1. **Fonte Única da Verdade (`project_spec.json`)**:
   - Nenhuma coordenada de cota pode ser fixa/hardcoded. Todas as cadeias de cotas são derivadas automaticamente das coordenadas reais das paredes estruturais (`walls_h`, `walls_v`) e limites do terreno (`lot.width`, `lot.length`).
2. **Fechamento Exato (Erro `0.000 m`)**:
   - Em cada face cotada (Topo, Base, Esquerda, Direita), a soma de todas as cotas parciais **deve** ser matematicamente idêntica à cota total do terreno (`abs(sum(parciais) - total) < 1e-4`).
3. **Prevenção de Micro-Segmentos e Sobreposição de Texto**:
   - Segmentos menores que `0.45 m` (como espessuras de muro de divisa `0.15 m` isoladas na extremidade da cadeia externa) são fundidos ao segmento adjacente para manter o desenho limpo e legível, preservando o fechamento exato.
4. **Hierarquia Visual em 2 Níveis**:
   - **Linha Interna (`offset = 0.65 m` a `0.85 m`)**: Cadeia de cotas parciais alinhadas exatamente às faces das paredes estruturais dos blocos da fachada correspondente.
   - **Linha Externa (`offset = 1.35 m` a `1.45 m`)**: Cota total geral do terreno (`lot_w` e `lot_l`).

## Como Executar a Auditoria de Cotas

```powershell
python ".agents/skills/arquite-cotas-precisas/scripts/compute_exact_dims.py" "<caminho>/project_spec.json"
```

O script `compute_exact_dims.py` também é importado diretamente pelo `generate_cad_plans.py` da skill `arquite-cad-plantas`.
