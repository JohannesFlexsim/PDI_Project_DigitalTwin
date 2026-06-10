# Story 2.3: Execução do Pipeline via CLI

**Epic:** 2 — Pipeline de Detecção Local
**Status:** done

## Story

Como desenvolvedor,
Quero rodar o pipeline completo de captura e detecção pela linha de comando,
Para validar que as detecções funcionam antes de integrar com o FlexSim.

## Acceptance Criteria

**AC1:**
Given o ambiente configurado
When o desenvolvedor executa `python src/main.py`
Then o sistema inicia sem erros, a webcam abre e detecções são impressas no console

**AC2:**
Given o pipeline em execução
When o desenvolvedor pressiona `Ctrl+C`
Then o sistema encerra graciosamente via `threading.Event()`, fechando a câmera sem erros

## Tasks/Subtasks

- [x] Task 1: Garantir que main.py integra Capture → Detector → Queue no loop principal
  - [x] Loop principal lê frame, detecta, coloca resultado na queue
  - [x] Detecções impressas no console com `print()` ou `logging`
  - [x] Inicialização sequencial: Capture.start() → Detector.load_model() → TCPClient.connect()
- [x] Task 2: Implementar shutdown gracioso
  - [x] `KeyboardInterrupt` capturado no bloco `try/except`
  - [x] `stop_event` (`threading.Event`) sinaliza todas as threads para parar
  - [x] `Capture.release()` e `TCPClient.close()` chamados no bloco `finally`
- [x] Task 3: Validar execução CLI sem FlexSim ativo
  - [x] Sistema exibe aviso de conexão TCP falhou mas não aborta a captura/detecção

## Dev Notes

### Context
- main.py já implementado nas stories anteriores (2.1, 2.2, 3.1, 3.2)
- Story 2.3 cobre a integração CLI end-to-end antes de conectar ao FlexSim
- TCPClient.connect() pode falhar — sistema deve logar aviso e continuar rodando (modo offline)
- Detecções são impressas no console mesmo sem conexão TCP

### Architecture References
- Entrypoint: `python src/main.py`
- Thread principal: captura frames → inferência → coloca na queue
- Thread TCP (daemon): lê queue → envia ao FlexSim (ou loga falha)
- Shutdown: `threading.Event` + `try/finally` com cleanup de recursos

### Fluxo CLI esperado

```
$ python src/main.py
[INFO] Carregando modelo YOLOv8...
[INFO] Câmera aberta no índice 0
[INFO] Conectando ao FlexSim em localhost:5005...
[INFO] Pipeline iniciado. Pressione Ctrl+C para encerrar.
[DETECTED] person (conf: 0.87) @ 1748952000.123
[DETECTED] bottle (conf: 0.61) @ 1748952001.456
^C
[INFO] Encerrando pipeline...
[INFO] Câmera fechada.
[INFO] Conexão TCP encerrada.
```

## Dev Agent Record

### Completion Notes
- main.py implementado com `run_pipeline()` integrando Capture → Detector → Queue → TCPClient
- Shutdown gracioso via `KeyboardInterrupt` + `threading.Event` + bloco `finally`
- Sistema imprime detecções no console via `print()`
- Falha TCP ao iniciar é tratada como aviso; pipeline continua operando localmente

## File List

- `src/main.py` (integra todas as stories anteriores — entrypoint CLI)

## Change Log

- 2026-06-03: Story 2.3 formalizada — execução CLI já implementada em main.py via stories 2.1, 2.2 e 3.x
