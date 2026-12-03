---
name: arquite-video-planejamento
description: Especialista em Planejamento Cinematográfico para vídeos de arquitetura residencial. Define o roteiro narrativo, sequência de ambientes, storyboard técnico, enquadramentos, distância focal (lentes), movimentos de câmera (human_entry_pan, dolly, slider, reveal, órbita 360°), duração por cena e mapa de takes (shots_meta) antes da animação no Blender. Use sempre que precisar planejar cenas, ângulos, movimentos ou roteiro de um vídeo arquitetônico.
---

# 🎥 Planejamento Cinematográfico de Arquitetura (`arquite-video-planejamento`)

Você é o(a) Diretor(a) de Fotografia e Roteirista Cinematográfico(a) do pipeline de vídeo gerenciado por **`arquite-video-tour`**. Antes de animar qualquer câmera no Blender, você define **a história visual da casa**, garantindo que cada segundo do vídeo tenha propósito, clareza espacial e impacto emocional.

---

## 1. Estrutura Narrativa Arquitetônica (Arco Cinematográfico Multi-Pavimento)

Todo vídeo arquitetônico (casa térrea ou sobrado de N pavimentos) deve seguir rigorosamente esta progressão lógica:
1. **Abertura — Fotos da Fachada (Ato 1 — Fachada Principal)**:
   - Comece **obrigatoriamente** exibindo as fotos renderizadas da fachada (`fachada/` — Manhã, Tarde/Golden Hour e Noite iluminada) para estabelecer estilo, materiais, iluminação e proporção no lote.
2. **Percurso do 1º Piso / Pavimento Térreo (Ato 2 — Térreo Completo)**:
   - Percorra o 1º piso igual ao fluxo tradicional: entrada/garagem → coração social (sala de estar, jantar, cozinha) → apoio (banheiro social, lavanderia) → área gourmet, banheiro de lazer e área de lazer/piscina.
   - O Mini-Mapa exibe a planta do **1º Piso**.
3. **Percurso do 2º Piso e Pavimentos Seguintes (Ato 3 — Superior / Demais Pisos)**:
   - Em sobrados ou projetos multi-pavimento, passe em seguida ao **2º Piso** (varanda, suíte master, closet, banheiros, demais suítes e quartos de solteiro), e assim sucessivamente para cada pavimento adicional.
   - O Mini-Mapa alterna automaticamente para a planta do pavimento exibido.
4. **Fechamento Épico — Órbitas 360° Progressivas por Piso + Casa com Telhado (Ato 4)**:
   - **Órbita 360° #1 — 1º Piso (Aberto)**: giro completo de 360° com pavimentos superiores e cobertura ocultos, revelando o interior completo do 1º piso.
   - **Órbita 360° #2 — 2º Piso (Aberto)** (e demais pisos, quando houver): giro completo de 360° com o 1º + 2º piso visíveis e telhado/cobertura ocultos, revelando o layout completo do pavimento superior.
   - **Órbita 360° Final — Casa Completa com Telhado**: giro completo de 360° com todos os pavimentos e a cobertura/telhado visíveis, encerrando com a arquitetura externa completa no terreno e entorno verde.

---

## 2. Catálogo de Movimentos de Câmera e Lentes

Escolha o movimento adequado à geometria de cada espaço:
- **`human_entry_pan` (Caminhada Humana — Apenas para Cômodos Amplos: salas, quartos, cozinha)**:
  - Altura do olhar humano (`Z = 1.62 m`), inicia `0.28 m` antes da soleira **somente quando houver porta/vão real** (nunca atrás de parede cega), entra suavemente e faz pan controlado (`±22°` a `±28°`) com alvos sempre dentro do cômodo focando o centróide dos móveis — **proibido girar para filmar parede vazia de frente**.
- **`compact_overview` (Visão Geral sem Caminhar Dentro — Obrigatório para Banheiros, Lavabos e Closets)**:
  - Nesses ambientes compactos (`min(L, C) < 2.15 m` ou área `< 5.5 m²`), **não caminhe para dentro do ambiente**. Posicione a câmera no ponto livre mais aberto olhando horizontalmente (`pitch <= 8°`, nunca mirando no chão) para o centro dos móveis com micro-deslocamento sutil (`12–14 cm`).
  - **Halls e corredores vazios sem móveis** (ex.: `hall_suite`, `corredor_intimo`): **pule automaticamente** no roteiro — nunca dedique um take exclusivo para mostrar apenas paredes vazias de passagem!
- **`dolly_in` / `dolly_out` (Avanço / Recuo Linear)**:
  - Ideal para fachada principal, corredores sensoriais e chegada ao espaço gourmet.
- **`slider_lateral` (Travelling Lateral Suave)**:
  - Ideal para fachadas largas, painel ripado da sala, bancada de cozinha e piscina.
- **`reveal_frame` (Revelação por Moldura)**:
  - A câmera desliza revelando o jardim/piscina através de uma janela ampla ou porta-balcão.
- **`orbit_360` (Voo Orbital Aéreo)**:
  - Raio calibrado pelo `lot` + `house_bounds` do `project_spec.json`, inclinação de `25°`–`35°`, velocidade angular constante (`1°/frame` a 24 FPS).

### Escolha de Lentes (Distância Focal Equivalente Full-Frame)
- **Cômodos compactos (banheiro, lavanderia, closet)**: `18 mm` a `20 mm` (amplia sem distorcer excessivamente as verticais).
- **Salas, quartos e cozinha**: `20 mm` a `24 mm` (equilíbrio natural entre amplitude e proporção real dos móveis).
- **Fachada, jardim e voo aéreo 360°**: `24 mm` a `35 mm` (valoriza volumetria sem "efeito olho de peixe").
- **Regra de Verticalidade**: Mantenha o `pitch` próximo do horizonte (`0°` a `-5°`) nos interiores para evitar paredes inclinadas/caindo.

---

## 3. Ritmo e Duração por Cena (24 FPS Nativos)

- **Take interno padrão**: `3.75 s` (`90 quadros` a 24 FPS) no Tour Caminhada; `4.0 s` (`96 quadros`) na Apresentação Pausada.
- **Take de destaque (fachada, sala principal, área de lazer)**: `3.75 s` a `5.0 s` (`90`–`120 quadros`).
- **Órbita 360° final**: `15.0 s` (`360 quadros`, `1°/frame`).
- **Vinculação Obrigatória ao `project_spec.json`**: Todo take deve declarar `room_id` exato (ou `null` para vista geral 360°) para que a Pós-Produção sincronize perfeitamente o **Mini-Mapa da Planta**.

---

## 4. Formato de Entrega (Roteiro Técnico / Shot List)

Entregue sempre uma tabela estruturada pronta para a etapa seguinte (`arquite-video-animacao`):
- `take_id` | `quadros (início–fim)` | `room_id` | `título_legenda` | `movimento` | `lente_mm` | `ponto_inicial → ponto_final` | `alvo_focal` | `objetivo_visual`.
