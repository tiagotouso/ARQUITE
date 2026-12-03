---
name: arquite-render-comodos
description: Configuração de iluminação realista, posicionamento inteligente de câmeras arquitetônicas e renderização de imagens no Blender organizadas em pasta única `render/` com subpastas por ambiente conforme o mapa (`01_vista_geral/`, `02_garagem_fachada/`, `03_...`) + arquivo `camera.json` em cada ambiente para re-renderização seletiva sem refazer todas as fotos. Use sempre que precisar tirar ou refazer fotos/imagens do Blender dos cômodos e da casa.
---

# Renderização Arquitetônica de Cômodos e Jardim no Blender

Esta skill posiciona câmeras fotográficas arquitetônicas no arquivo `.blend` gerado pela skill `arquite-blender-3d`, configura iluminação natural (Sol + Céu) combinada com iluminação interna quente por ambiente, e renderiza imagens de alta definição de **todos os cômodos e áreas externas** em uma **única pasta `render/` organizada por local**.

## Regra Obrigatória de Organização (`render/` Única por Ambiente + `camera.json`)

- **Pasta única de renders**: todo projeto deve manter **somente uma pasta `render/`** para fotos dos ambientes (nunca duplicar com pastas temporárias como `_render_cache_3d/` na entrega final).
- **Subpastas numeradas conforme o mapa (`project_spec.json`)**: cada área/cômodo da casa ganha sua própria subpasta numerada, permitindo alterar e re-renderizar **apenas um único cômodo** sem precisar refazer todas as imagens da casa:

```text
render/
├── cameras_index.json                     # Índice consolidado de todas as câmeras e imagens
├── 01_vista_geral/
│   ├── 01_vista_geral.png
│   └── camera.json                        # Posição XYZ, alvo, rotação, lente (mm) e resolução
├── 02_garagem_fachada/
│   ├── 02_garagem_fachada.png
│   └── camera.json
├── 03_area_gourmet_piscina/               # (ou 03_jardim_relaxante / 03_area_gourmet_ofuro)
│   ├── 03_area_gourmet_piscina.png
│   └── camera.json
├── 04_sala/
│   ├── 04_sala.png
│   └── camera.json
├── 05_cozinha/
│   ├── 05_cozinha.png
│   └── camera.json
└── ... (demais quartos, suítes, banheiros e áreas conforme o mapa)
```

- **Arquivo `camera.json` em cada ambiente**: gravado automaticamente na hora da foto com `room_id`, `room_name`, `room_bounds`, `location` `[x, y, z]`, `target` `[x, y, z]`, `rotation_euler_deg`, `lens_mm`, `clip_start`, `clip_end`, `resolution`, `engine`, `has_full_roof` e `rendered_at`. Isso permite reproduzir exatamente o mesmo enquadramento (ou ajustar o ângulo editando o JSON) ao refazer somente um cômodo.

## Problemas Comuns de Renderização 3D e Como Esta Skill os Resolve

1. **Câmera Dentro da Parede, Bloqueada por Armário ou Olhando para Parede Vazia**:
   - Cada câmera de cômodo avalia automaticamente todos os cantos e centros de parede internos (`0.32 m` de margem) contra os móveis altos (`height >= 1.15 m`, como guarda-roupas, closets, geladeiras, box e painéis de TV), escolhendo sempre um ponto **100% livre de obstrução** na altura do olhar humano (`Z = 1.62 m`) apontando para o centro focal do ambiente.
   - Utiliza lente grande-angular arquitetônica (`focal_length = 16.5 mm` a `18 mm`, `clip_start = 0.12 m`) para capturar todo o cômodo sem distorção excessiva.
   - **Regra da Placa Solar e Cobertura (`07_Cobertura`)**: Nas fotos por cima da casa em corte interno (sem telhado completo, como `01_vista_geral.png`), a coleção `07_Cobertura` (incluindo `Usina_Solar_Fotovoltaica` e caixa d'água) é **ocultada automaticamente**, aparecendo somente quando o telhado completo estiver montado e visível.
2. **Ambientes Internos Escuros ou Fundo Preto/Cinza Chapado**:
   - O shader `World` (`Arquitetura_Sky_Azul_Verde`) utiliza `ShaderNodeNewGeometry` (`Incoming` invertido) + `ColorRamp` com **céu azul diurno** acima do horizonte e **verde suave** abaixo, garantindo céu azul limpo nas vistas externas e janelas.
   - O script também garante a presença do plano `Entorno_Chao_Verde` (gramado estendido ao redor do terreno, `clip_end = 350 m`), eliminando completamente fundos pretos ou vazios nas vistas aéreas.
   - Cada cômodo interno recebe uma `Area Light` suave no teto (`Z = 2.75 m`, temperatura de cor quente suave, energia calibrada pela área em m² do cômodo) combinada com luz solar direcional (`Sun Light`) entrando pelas janelas de vidro.
   - **Iluminação Dedicada da Garagem e Áreas Cobertas**: A garagem (`garagem` / `garage`, mesmo marcada como `is_indoor: false`) recebe **2 luminárias lineares de teto (`Area Lights` 4000K branco neutro funcional em `Z = 2.68 m`)** distribuídas sob a cobertura/pergolado para iluminar completamente o piso e os veículos; varandas e áreas gourmet cobertas também recebem iluminação de teto quente (`3000K`).
   - Para evitar estouro do buffer de sombras do Eevee Next (`Shadow buffer full`), ative sombras de alta precisão no Sol principal e nas luzes principais, desativando sombras redundantes (`use_shadow = False`) nas luzes secundárias de preenchimento.

## Como Executar

### 1. Renderizar todos os ambientes da casa (primeira geração)
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b "<pasta_saida>/07_3D_modelo_arquitetura.blend" -P ".agents/skills/arquite-render-comodos/scripts/render_blender_views.py" -- "<caminho>/project_spec.json" "<pasta_saida>/render"
```

### 2. Re-renderizar apenas 1 ou mais cômodos alterados (sem refazer toda a casa)
Use `--only` informando o `room_id` ou nome da pasta (separados por vírgula). Adicione `--use-saved-cameras` para manter exatamente a posição gravada no `camera.json` daquele ambiente:
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b "<pasta_saida>/07_3D_modelo_arquitetura.blend" -P ".agents/skills/arquite-render-comodos/scripts/render_blender_views.py" -- "<caminho>/project_spec.json" "<pasta_saida>/render" --only suite_01,banho_suite_01 --use-saved-cameras
```
