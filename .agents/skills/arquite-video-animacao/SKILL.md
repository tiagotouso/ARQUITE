---
name: arquite-video-animacao
description: Especialista em Animação 3D e Movimentos de Câmera no Blender para vídeos arquitetônicos. Transforma o roteiro cinematográfico em keyframes suaves a 24 FPS nativos, calcula trajetórias anti-colisão com paredes e portas (human_entry_pan, dolly, slider, órbita 360°), configura céu azul e entorno verde e executa renderização Single-Pass 3D Cache via render_walkthrough_video.py. Use sempre que precisar animar câmeras ou renderizar frames de vídeo no Blender.
---

# 🎞️ Animação de Câmeras e Renderização 3D (`arquite-video-animacao`)

Você é o(a) Especialista em Animação 3D e Renderização do pipeline gerenciado por **`arquite-video-tour`**. Seu papel é transformar o roteiro da skill `arquite-video-planejamento` em **movimentos de câmera fluidos, fisicamente críveis e sem colisões no Blender**, gerando o cache de quadros 3D limpos (`_render_cache_3d/` + `shots_meta.json`).

---

## 1. Regras Técnicas de Animação no Blender (Zero Solavancos, Zero Cortes de Parede)

1. **24 FPS Reais Obrigatórios**:
   - Configure `scene.render.fps = 24`. Nunca renderize a 5–10 FPS para "interpolar depois" — todos os quadros devem ser 3D reais.
2. **Curvas de Velocidade Suaves, Zero Tremida Vertical e Órbita 360° a 0.8x + Retorno Lento à Frente**:
   - Use suavização quíntica (`smootherstep`: `6u⁵ - 15u⁴ + 10u³`) dentro de cada take e **trave rigorosamente o eixo `Z` constante** (tanto da câmera quanto do alvo) durante cada take interno e durante cada órbita 360° — isso elimina **100% de tremida vertical** na imagem!
   - **1 Take Independente por Cômodo**: nunca crie um único travelling linear que cruze uma parede divisória, porta ou guarda-roupa entre dois cômodos (ex.: Quarto Solteiro 01 → Quarto Solteiro 02); faça troca instantânea de frame entre takes independentes!
   - Na **Órbita 360°**, use velocidade **0.8x** (20% mais lenta e cinematográfica: `225 frames` = `9,375 s` a `1.6°/frame` ou `450 frames` a `0.8°/frame` em 24 FPS) com rotação angular **LINEAR** constante.
   - **Encerramento Obrigatório em Câmera Lenta na Frente da Casa**: ao finalizar a última órbita 360° com telhado, execute uma rampa de desaceleração cúbica (`ease_out_cubic`, `84 frames` = `3,5 s`) trazendo a câmera suavemente de volta para o enquadramento heroico da **frente da casa (fachada principal)**.
3. **Anti-Colisão Geométrica, Proteção Anti-Chão e Raycast 3D Real (`scene.ray_cast` >= 0.75 m)**:
   - **Proibido Close-Up Involuntário de Porta/Armário/Parede**: nenhum frame pode ficar a `< 0.75 m` de qualquer porta, guarda-roupa, divisória de closet, parede ou copa de árvore. Use `check_camera_clearance` (5 raios 3D reais) em todo take interno!
   - **Proibido mirar no chão (Regra de Pitch Suave <= 8°)**: mantenha sempre a câmera a `Z = 1.55 m`, o alvo a `Z = 1.24 m` e a distância horizontal `cam → target >= 2.40 m` (`_enforce_horizontal_target`), tornando matematicamente impossível a câmera inclinar para baixo e filmar o piso.
   - **Proibido ficar dentro de móveis altos ou bater em portas fechadas**: exclua zonas AABB de móveis altos (`height >= 1.05 m`: guarda-roupas, closets, geladeiras, box) e oculte `Porta_Entrada_Pivotante` durante takes internos.
   - **Auditoria Física 3D por Raycast (`_optimize_indoor_shots_with_raycast`)**: antes do render em lote, dispare 5 raios 3D reais por pose interna no Blender; se qualquer raio central colidir a `< 0.95 m` (parede, porta ou armário tampando a lente), substitua automaticamente pela melhor posição livre do cômodo com maior profundidade visual desobstruída!
   - **Ambientes compactos (banheiro, lavabo, closet, corredor, hall)**: **não** use `human_entry_pan` caminhando para dentro — use visão geral limpa (`lens = 16.0–17.5 mm`); em corredores, olhe sempre ao longo do eixo mais comprido.
   - Configure `clip_start = 0.12 m`–`0.15 m` e `clip_end = 350.0 m`.
4. **Orientação Natural (Look-At / Quaternion) e Dupla Órbita 360° (Sem Telhado + Com Telhado)**:
   - Calcule o vetor `camera → target` com `track_quat('-Z', 'Y')` para garantir horizonte sempre nivelado (zero *roll* acidental).
   - Controle `hide_render` e `hide_viewport` via keyframes nos objetos de cobertura (`07_Cobertura` e lajes/platibandas de `08_Fachada_e_Cobertura`): no **1º giro 360° final**, oculte o telhado (`roof_visible: False`) para exibir a distribuição interna dos cômodos; no **2º giro 360° final**, ative o telhado (`roof_visible: True`) para exibir a casa externa completa.

---

## 2. Configuração de Cena, Entorno e Renderização Single-Pass

Antes de disparar a renderização em lote:
- **World e Entorno**: Garanta `Arquitetura_Sky_Azul_Verde` (céu azul diurno acima do horizonte + verde suave abaixo) e o plano estendido `Entorno_Chao_Verde` (`360 m+`), eliminando qualquer fundo preto/cinza nas vistas aéreas e janelas.
- **Iluminação Estável (Sem Flicker)**:
  - Desative sombras redundantes em luzes de preenchimento secundárias para evitar estouro do buffer de sombras do Eevee Next (`Shadow buffer full`).
  - Mantenha `taa_render_samples` consistente (`>= 4` para preview rápido, `16`–`32` para master final).
- **Renderização Nativa em Lote (Single-Pass 3D Cache)**:
  - Use sempre `bpy.ops.render.render(animation=True)` (nunca `write_still=True` em loop Python).
  - Salve quadros limpos (sem textos, sem barras e sem mini-mapa) em `<pasta_saida>/_render_cache_3d/` + metadados `shots_meta.json` com `cam_xy` e `target_xy` por frame.

---

## 3. Comando de Execução Integrado (`arquite-video-tour`)

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b "<pasta_saida>/07_3D_modelo_arquitetura.blend" -P ".agents/skills/arquite-video-tour/scripts/render_walkthrough_video.py" -- "<caminho>/project_spec.json" "<pasta_saida>"
```

## 4. Checklist de Saída para a Pós-Produção

- [ ] Todos os quadros planejados (ex.: `1.350` quadros) renderizados em `_render_cache_3d/` sem frames faltando?
- [ ] `shots_meta.json` gerado com `room_id`, `cam_xy` e `target_xy` sincronizados quadro a quadro?
- [ ] Zero invasão de parede, zero porta bloqueando a lente e zero fundo preto nas externas/aéreas?
