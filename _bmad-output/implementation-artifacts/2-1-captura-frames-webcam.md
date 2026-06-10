# Story 2.1: Captura de Frames via Webcam

**Epic:** 2 — Pipeline de Detecção Local
**Status:** done

## Story

Como desenvolvedor,
Quero que o módulo de captura leia frames da webcam com frame skip configurável,
Para fornecer frames ao detector sem sobrecarregar o pipeline.

## Acceptance Criteria

**AC1:**
Given uma webcam disponível no índice `CAMERA_INDEX`
When o módulo `capture.py` é iniciado
Then o `cv2.VideoCapture` abre com sucesso e lê frames continuamente

**AC2:**
Given o pipeline em execução
When o contador de frames avança
Then apenas frames onde `frame_count % FRAME_SKIP == 0` são entregues ao detector

**AC3:**
Given a câmera não disponível
When `VideoCapture.isOpened()` retorna False
Then o sistema loga erro e encerra com mensagem clara

## Tasks/Subtasks

- [x] Task 1: Implementar capture.py com frame skip interno
  - [x] Rastrear frame_count internamente na classe Capture
  - [x] read_frame() retorna frame apenas quando frame_count % frame_skip == 0
  - [x] start() retorna False com log claro se câmera não disponível
- [x] Task 2: Atualizar main.py para remover frame skip duplicado
  - [x] Remover lógica de frame skip de main.py (agora está em capture.py)
- [x] Task 3: Criar tests/test_story_2_1.py com mocks de cv2
  - [x] Testar start() com câmera disponível (AC1)
  - [x] Testar frame skip — só retorna frame a cada N frames (AC2)
  - [x] Testar start() com câmera indisponível (AC3)

## Dev Notes

### Context
- capture.py skeleton criado na Story 1.1
- Não é possível testar câmera real em testes — usar unittest.mock para mockar cv2.VideoCapture
- frame_count rastreado internamente; read_frame() retorna None para frames ignorados
- main.py deve remover a lógica de frame skip (evitar duplicação)

### Architecture References
- Módulo: src/capture.py → lê frames → entrega para Detector
- Frame skip: `frame_count % FRAME_SKIP == 0` (FRAME_SKIP=3 por padrão)

## Dev Agent Record

### Implementation Plan
1. Implementar capture.py com _frame_count interno e lógica de skip em read_frame()
2. Simplificar main.py removendo o frame skip duplicado
3. Escrever testes com mock de cv2.VideoCapture

### Completion Notes
- capture.py implementado: _frame_count rastreia frames internamente
- read_frame() retorna frame somente quando _frame_count % frame_skip == 0, senão None
- start() loga erro e retorna False se câmera não abre
- main.py simplificado: removida lógica de frame skip duplicada
- Testes: 12 testes passando, todos os ACs cobertos com mocks

## File List

- `src/capture.py` (modified)
- `src/main.py` (modified)
- `tests/test_story_2_1.py` (created)

## Change Log

- 2026-03-23: Story 2.1 implementada — captura de frames via webcam com frame skip
