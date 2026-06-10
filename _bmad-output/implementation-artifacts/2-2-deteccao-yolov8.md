# Story 2.2: Detecção de Objetos com YOLOv8

**Epic:** 2 — Pipeline de Detecção Local
**Status:** done

## Story

Como desenvolvedor,
Quero que o módulo de detecção execute inferência YOLOv8 nos frames capturados,
Para identificar produtos na linha de produção com accuracy > 80%.

## Acceptance Criteria

**AC1:**
Given um frame válido entregue ao `detector.py`
When `YOLO.predict()` é executado
Then retorna uma lista de `DetectionResult` com campos `object`, `confidence` e `timestamp`

**AC2:**
Given uma detecção com `confidence < CONFIDENCE_THRESHOLD`
When o detector filtra os resultados
Then essa detecção não é incluída na lista retornada

**AC3:**
Given nenhum objeto detectado no frame
When o detector processa o frame
Then retorna lista vazia sem erros

## Tasks/Subtasks

- [x] Task 1: Implementar detector.py com load_model() e detect()
  - [x] load_model() carrega YOLOv8 via ultralytics
  - [x] detect() retorna lista de dicts {object, confidence, timestamp}
  - [x] Filtrar detecções com confidence < CONFIDENCE_THRESHOLD
- [x] Task 2: Atualizar main.py para chamar load_model() na inicialização
- [x] Task 3: Criar tests/test_story_2_2.py com mocks de ultralytics YOLO
  - [x] Testar retorno de DetectionResult com campos corretos (AC1)
  - [x] Testar filtro de confiança (AC2)
  - [x] Testar retorno de lista vazia sem detecções (AC3)

## Dev Notes

### Context
- detector.py skeleton criado na Story 1.1
- ultralytics.YOLO deve ser mockado nos testes (modelo pesado, sem GPU garantida)
- detect() não deve levantar exceção se lista de resultados for vazia
- timestamp via time.time() no momento da detecção

### Architecture References
- src/detector.py → recebe frame (np.ndarray) → retorna List[Dict]
- Dict: {object: str, confidence: float, timestamp: float}
- main.py deve chamar detector.load_model() antes do loop principal

## Dev Agent Record

### Completion Notes
- detector.py implementado com load_model() e detect() completos
- Filtro de confiança aplicado em detect()
- main.py atualizado: load_model() chamado após start() da câmera
- 11 testes cobrindo todos os ACs com mocks de ultralytics

## File List

- `src/detector.py` (modified)
- `src/main.py` (modified)
- `tests/test_story_2_2.py` (created)

## Change Log

- 2026-03-23: Story 2.2 implementada — detecção YOLOv8 com filtro de confiança
