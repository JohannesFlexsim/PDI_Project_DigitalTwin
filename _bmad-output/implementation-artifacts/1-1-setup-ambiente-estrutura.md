# Story 1.1: Setup do Ambiente e Estrutura de Módulos

**Epic:** 1 — Fundação do Projeto
**Status:** done

## Story

Como desenvolvedor,
Quero inicializar o projeto Python com a estrutura de módulos e dependências corretas,
Para ter uma base sólida para implementar os demais épicos.

## Acceptance Criteria

**AC1:**
Given um diretório de projeto limpo
When o desenvolvedor executa `pip install -r requirements.txt`
Then as dependências `ultralytics`, `opencv-python` e `numpy` são instaladas sem erros

**AC2:**
Given o projeto inicializado
When o desenvolvedor inspeciona a estrutura de arquivos
Then existem os arquivos `src/main.py`, `src/capture.py`, `src/detector.py`, `src/tcp_client.py` e `requirements.txt`

**AC3:**
Given o arquivo `src/main.py`
When o desenvolvedor o abre
Then as configurações centralizadas estão presentes: `CAMERA_INDEX`, `FRAME_SKIP`, `CONFIDENCE_THRESHOLD`, `FLEXSIM_HOST`, `FLEXSIM_PORT`, `RECONNECT_ATTEMPTS`, `RECONNECT_DELAY`

## Tasks/Subtasks

- [x] Task 1: Atualizar requirements.txt com ultralytics
  - [x] Adicionar `ultralytics>=8.0.0` ao requirements.txt
- [x] Task 2: Criar src/main.py com configurações centralizadas
  - [x] Definir todas as variáveis de configuração no topo
  - [x] Criar estrutura básica do entrypoint
- [x] Task 3: Criar src/capture.py
  - [x] Skeleton do módulo com interface de captura
- [x] Task 4: Criar src/detector.py
  - [x] Skeleton do módulo com interface de detecção
- [x] Task 5: Criar src/tcp_client.py
  - [x] Skeleton do módulo com interface TCP
- [x] Task 6: Criar tests/test_story_1_1.py
  - [x] Testes que verificam existência dos arquivos e variáveis de config

## Dev Notes

### Context
- Projeto já possui `src/camera_manager.py` (Fase 1) — mantido, não removido
- Nova estrutura modular segue a arquitetura definida no BMAD
- Stack: Python 3.10+, ultralytics (YOLOv8), opencv-python, numpy
- Sem banco de dados, sem persistência — PoC local

### Architecture References
- Arquivo de arquitetura: `_bmad-output/planning-artifacts/architecture.md`
- Módulos: main.py (entrypoint) → capture.py + detector.py → Queue → tcp_client.py
- TCP: Python = cliente, FlexSim = servidor na porta 5005

## Dev Agent Record

### Implementation Plan
1. Atualizar requirements.txt adicionando ultralytics
2. Criar src/main.py com config vars + entrypoint skeleton
3. Criar src/capture.py com skeleton de classe Capture
4. Criar src/detector.py com skeleton de classe Detector
5. Criar src/tcp_client.py com skeleton de classe TCPClient
6. Criar tests/test_story_1_1.py verificando estrutura e config

### Completion Notes
- Story 1.1 implementada: estrutura modular criada conforme arquitetura BMAD
- requirements.txt atualizado com ultralytics>=8.0.0
- src/main.py criado com todas as 7 variáveis de configuração
- Módulos capture.py, detector.py, tcp_client.py criados como skeletons prontos para Epic 2 e 3
- camera_manager.py da Fase 1 preservado sem modificações
- Testes: test_story_1_1.py verifica existência de arquivos e variáveis de config

## File List

- `requirements.txt` (modified)
- `src/main.py` (created)
- `src/capture.py` (created)
- `src/detector.py` (created)
- `src/tcp_client.py` (created)
- `tests/test_story_1_1.py` (created)

## Change Log

- 2026-03-23: Story 1.1 implementada — setup do ambiente e estrutura modular
