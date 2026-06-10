---
stepsCompleted: [step-01-validate-prerequisites, step-02-design-epics, step-03-create-stories, step-04-final-validation]
inputDocuments:
  - _bmad-output/planning-artifacts/prd.md
  - _bmad-output/planning-artifacts/architecture.md
---

# PDI_Project_DigitalTwin - Epic Breakdown

## Overview

Este documento fornece o breakdown completo de épicos e histórias para o PDI_Project_DigitalTwin, decompondo os requisitos do PRD e da Arquitetura em histórias implementáveis.

---

## Requirements Inventory

### Functional Requirements

- FR1: O sistema deve capturar frames contínuos via webcam do laptop usando OpenCV VideoCapture
- FR2: O sistema deve executar inferência de detecção de objetos usando YOLOv8 pré-treinado
- FR3: O sistema deve transmitir dados de detecção ao FlexSim via TCP socket com formato `DETECTED:nome_objeto,timestamp\n`
- FR4: O FlexSim deve receber os dados e refletir o estado da linha em tempo real
- FR5: O sistema deve ser iniciado via script CLI, sem interface gráfica própria

### NonFunctional Requirements

- NFR1: Latência câmera → FlexSim menor que 2 segundos
- NFR2: Accuracy de detecção maior que 80% em condições de demonstração
- NFR3: Sistema estável por pelo menos 30 minutos contínuos durante a demo
- NFR4: Sistema roda em máquina única (laptop Windows do desenvolvedor)
- NFR5: Compatível com Windows OS onde o FlexSim está instalado

### Additional Requirements

- AR1: Projeto Python 3.10+ com ambiente virtual e requirements.txt (ultralytics, opencv-python, numpy)
- AR2: Estrutura modular: main.py (entrypoint), capture.py, detector.py, tcp_client.py
- AR3: FlexSim atua como servidor TCP; Python atua como cliente TCP
- AR4: Inferência a cada 3 frames (frame_count % 3 == 0)
- AR5: Multi-threading: thread principal (captura+inferência) + thread TCP via queue.Queue(maxsize=10)
- AR6: Reconexão TCP automática com 3 tentativas e intervalo de 2 segundos
- AR7: Shutdown gracioso via KeyboardInterrupt + threading.Event()
- AR8: Configurações centralizadas no topo de main.py

### FR Coverage Map

- FR1 → Epic 2 — captura de frames via webcam
- FR2 → Epic 2 — inferência de detecção com YOLOv8
- FR3 → Epic 3 — transmissão TCP ao FlexSim
- FR4 → Epic 3 — FlexSim reflete estado da linha em tempo real
- FR5 → Epic 2 — execução via CLI

---

## Epic List

### Epic 1: Fundação do Projeto
Desenvolvedor consegue inicializar o projeto com toda a estrutura modular, ambiente Python e dependências prontos para desenvolvimento.
**Requisitos cobertos:** AR1, AR2, AR8

### Epic 2: Pipeline de Detecção Local
Desenvolvedor consegue rodar o sistema localmente, com a webcam capturando frames e o YOLO detectando produtos em tempo real.
**FRs cobertos:** FR1, FR2, FR5 | **ARs cobertos:** AR4, AR5, AR7

### Epic 3: Integração com FlexSim — Digital Twin ao Vivo
Carlos (Supervisor) consegue abrir o FlexSim e ver o estado da linha sendo atualizado em tempo real conforme produtos são detectados pela câmera.
**FRs cobertos:** FR3, FR4 | **NFRs cobertos:** NFR1, NFR2, NFR3 | **ARs cobertos:** AR3, AR6

---

## Epic 1: Fundação do Projeto

Desenvolvedor consegue inicializar o projeto com toda a estrutura modular, ambiente Python e dependências prontos para desenvolvimento.

### Story 1.1: Setup do Ambiente e Estrutura de Módulos

Como desenvolvedor,
Quero inicializar o projeto Python com a estrutura de módulos e dependências corretas,
Para ter uma base sólida para implementar os demais épicos.

**Acceptance Criteria:**

**Given** um diretório de projeto limpo
**When** o desenvolvedor executa `pip install -r requirements.txt`
**Then** as dependências `ultralytics`, `opencv-python` e `numpy` são instaladas sem erros

**Given** o projeto inicializado
**When** o desenvolvedor inspeciona a estrutura de arquivos
**Then** existem os arquivos `src/main.py`, `src/capture.py`, `src/detector.py`, `src/tcp_client.py` e `requirements.txt`

**Given** o arquivo `src/main.py`
**When** o desenvolvedor o abre
**Then** as configurações centralizadas estão presentes: `CAMERA_INDEX`, `FRAME_SKIP`, `CONFIDENCE_THRESHOLD`, `FLEXSIM_HOST`, `FLEXSIM_PORT`, `RECONNECT_ATTEMPTS`, `RECONNECT_DELAY`

---

## Epic 2: Pipeline de Detecção Local

Desenvolvedor consegue rodar o sistema localmente, com a webcam capturando frames e o YOLO detectando produtos em tempo real.

### Story 2.1: Captura de Frames via Webcam

Como desenvolvedor,
Quero que o módulo de captura leia frames da webcam com frame skip configurável,
Para fornecer frames ao detector sem sobrecarregar o pipeline.

**Acceptance Criteria:**

**Given** uma webcam disponível no índice `CAMERA_INDEX`
**When** o módulo `capture.py` é iniciado
**Then** o `cv2.VideoCapture` abre com sucesso e lê frames continuamente

**Given** o pipeline em execução
**When** o contador de frames avança
**Then** apenas frames onde `frame_count % FRAME_SKIP == 0` são entregues ao detector

**Given** a câmera não disponível
**When** `VideoCapture.isOpened()` retorna False
**Then** o sistema loga erro e encerra com mensagem clara

---

### Story 2.2: Detecção de Objetos com YOLOv8

Como desenvolvedor,
Quero que o módulo de detecção execute inferência YOLOv8 nos frames capturados,
Para identificar produtos na linha de produção com accuracy > 80%.

**Acceptance Criteria:**

**Given** um frame válido entregue ao `detector.py`
**When** `YOLO.predict()` é executado
**Then** retorna uma lista de `DetectionResult` com campos `object`, `confidence` e `timestamp`

**Given** uma detecção com `confidence < CONFIDENCE_THRESHOLD`
**When** o detector filtra os resultados
**Then** essa detecção não é incluída na lista retornada

**Given** nenhum objeto detectado no frame
**When** o detector processa o frame
**Then** retorna lista vazia sem erros

---

### Story 2.3: Execução do Pipeline via CLI

Como desenvolvedor,
Quero rodar o pipeline completo de captura e detecção pela linha de comando,
Para validar que as detecções funcionam antes de integrar com o FlexSim.

**Acceptance Criteria:**

**Given** o ambiente configurado
**When** o desenvolvedor executa `python src/main.py`
**Then** o sistema inicia sem erros, a webcam abre e detecções são impressas no console

**Given** o pipeline em execução
**When** o desenvolvedor pressiona `Ctrl+C`
**Then** o sistema encerra graciosamente via `threading.Event()`, fechando a câmera sem erros

---

## Epic 3: Integração com FlexSim — Digital Twin ao Vivo

Carlos (Supervisor) consegue abrir o FlexSim e ver o estado da linha sendo atualizado em tempo real conforme produtos são detectados pela câmera.

### Story 3.1: Cliente TCP que Conecta ao FlexSim

Como desenvolvedor,
Quero que o módulo TCP conecte ao servidor FlexSim e transmita detecções no formato correto,
Para que os dados da linha cheguem ao Digital Twin.

**Acceptance Criteria:**

**Given** o FlexSim com `servercreatemain(FLEXSIM_PORT)` ativo
**When** o `tcp_client.py` é iniciado
**Then** a conexão TCP é estabelecida com sucesso

**Given** uma detecção disponível
**When** o cliente envia a mensagem
**Then** o formato é exatamente `DETECTED:nome_objeto,timestamp\n`

**Given** a conexão TCP perdida
**When** o cliente detecta a falha
**Then** tenta reconectar até `RECONNECT_ATTEMPTS` vezes com intervalo de `RECONNECT_DELAY` segundos, logando cada tentativa

---

### Story 3.3: Configuração do FlexSim como Servidor TCP

Como desenvolvedor (JOHANNES),
Quero configurar o modelo FlexSim para atuar como servidor TCP na porta 5005,
Para que o sistema Python consiga conectar e o Digital Twin receba as detecções em tempo real.

**Acceptance Criteria:**

**Given** o modelo FlexSim aberto
**When** o evento "On Reset" ou "On Run Start" é executado
**Then** o FlexSim inicializa o socket TCP com `socketinit()` e `servercreatemain(5005)`, ficando na escuta

**Given** o servidor TCP ativo no FlexSim
**When** o script Python executa `python src/main.py`
**Then** a conexão TCP é aceita via `serveraccept(0)` e o FlexSim começa a receber mensagens

**Given** uma mensagem recebida no formato `DETECTED:nome_objeto,timestamp\n`
**When** o FlexSim faz o parse via `split(",")` no FlexScript
**Then** o objeto `nome_objeto` é identificado e o estado do Digital Twin é atualizado

---

### Story 3.2: Pipeline Completo com Digital Twin ao Vivo

Como Carlos (Supervisor de Produção),
Quero ver o estado da linha sendo atualizado no FlexSim em tempo real conforme produtos são detectados,
Para monitorar a linha sem precisar ir até ela fisicamente.

**Acceptance Criteria:**

**Given** FlexSim ativo como servidor TCP e script Python iniciado
**When** um produto passa na frente da câmera e é detectado
**Then** o FlexSim recebe o evento em menos de 2 segundos

**Given** o pipeline completo em execução
**When** detecções ocorrem continuamente
**Then** a `queue.Queue(maxsize=10)` gerencia a comunicação entre thread de captura e thread TCP sem bloqueio

**Given** o sistema rodando por 30 minutos
**When** nenhuma interrupção manual ocorre
**Then** o sistema permanece estável, com conexão TCP ativa e detecções sendo transmitidas
