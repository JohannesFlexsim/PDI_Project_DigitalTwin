---
stepsCompleted: [step-01-init, step-02-context, step-03-starter, step-04-decisions, step-05-patterns, step-06-components, step-07-data, step-08-security, step-09-infra, step-10-complete]
inputDocuments:
  - _bmad-output/planning-artifacts/product-brief-PDI_Project_DigitalTwin-2026-01-27.md
  - _bmad-output/planning-artifacts/prd.md
workflowType: 'architecture'
project_name: 'PDI_Project_DigitalTwin'
user_name: 'JOHANNES'
date: '2026-03-16'
---

# Architecture Decision Document — PDI_Project_DigitalTwin

**Autor:** JOHANNES
**Data:** 2026-03-16
**Status:** PoC (Proof of Concept)

---

## 1. Análise de Contexto

### Requisitos Funcionais
- F1: Captura contínua de frames via webcam (OpenCV VideoCapture)
- F2: Inferência de detecção de objetos com YOLOv8 (pré-treinado)
- F3: Transmissão dos dados de detecção via TCP para o FlexSim
- F4: FlexSim recebe os dados e atualiza o Digital Twin em tempo real
- F5: Sistema iniciado via script CLI, sem interface gráfica

### Requisitos Não-Funcionais
- Latência câmera → FlexSim: < 2 segundos
- Accuracy: > 80% em condições de demo
- Uptime: ≥ 30 minutos contínuos
- Ambiente: máquina única (laptop Windows)

### Constraints
- Câmera: webcam do laptop (`cv2.VideoCapture(0)`)
- Protocolo: TCP socket (string simples)
- FlexSim já instalado como receptor TCP
- Sem banco de dados, sem persistência, sem autenticação

---

## 2. Fundação Técnica

### Stack

| Componente | Tecnologia | Versão |
|---|---|---|
| Linguagem | Python | 3.10+ |
| Detecção IA | ultralytics (YOLOv8) | 8.x |
| Captura de vídeo | opencv-python | 4.x |
| Comunicação TCP | socket (stdlib) | nativo |
| Numérico | numpy | 1.x+ |

```bash
pip install ultralytics opencv-python numpy
```

---

## 3. Decisões Arquiteturais

### Decisão 1 — Formato da Mensagem TCP
**Decisão:** String delimitada simples com newline como terminador.

**Formato:**
```
DETECTED:nome_objeto,timestamp\n
```

**Exemplo:**
```
DETECTED:produto_A,1710600000.123\n
```

**Rationale:** FlexSim usa strings simples (`serverreceive` retorna string). Fácil de parsear com `split(",")` no FlexScript. Sem overhead de JSON parser.

---

### Decisão 2 — Papel TCP (Servidor/Cliente)
**Decisão:** FlexSim = **Servidor TCP** | Python = **Cliente TCP**

**Fluxo de conexão:**
```
FlexSim:  servercreatemain(port) → serveraccept(0) → serverreceive(conn, ...)
Python:   socket.connect(host, port) → socket.send(message)
```

**Rationale:** FlexSim fica escutando passivamente na porta configurada. O script Python conecta uma vez ao iniciar e envia mensagens a cada detecção. Mais simples de operar: inicia o FlexSim primeiro, depois roda o script.

**Porta padrão:** `5005` (configurável via variável no script)

---

### Decisão 3 — Frequência de Inferência
**Decisão:** Inferência a cada **3 frames** (skip de 2 frames entre cada inferência)

**Rationale:** A 30fps da webcam, isso resulta em ~10 inferências/segundo — suficiente para latência < 2s e evita sobrecarga de CPU/GPU no laptop.

**Implementação:** Contador de frames no loop principal; inferência só ocorre quando `frame_count % 3 == 0`.

---

### Decisão 4 — Arquitetura do Loop Principal
**Decisão:** **Multi-thread simples** — thread de captura separada da thread de envio TCP

**Rationale:** Evita que latência de inferência bloqueie o envio TCP e vice-versa. Mantém latência < 2s mesmo quando YOLO demora mais que o esperado.

**Estrutura de threads:**
```
Thread Principal:  captura frames → inferência → coloca resultado em Queue
Thread TCP:        lê Queue → envia mensagem ao FlexSim
```

---

### Decisão 5 — Reconexão TCP
**Decisão:** Reconexão automática com retry simples (3 tentativas, intervalo de 2s)

**Rationale:** Garante uptime de 30min+ mesmo se FlexSim reiniciar ou a conexão cair momentaneamente durante a demo.

---

## 4. Estrutura de Componentes

### Diagrama de Arquitetura

```
┌─────────────────────────────────────────────────────┐
│                   main.py (entrypoint)               │
│  - Inicializa configurações                          │
│  - Cria instâncias de Capture, Detector, TCPClient   │
│  - Gerencia threads e ciclo de vida                  │
└──────────┬──────────────────────────┬────────────────┘
           │                          │
           ▼                          ▼
┌──────────────────┐       ┌──────────────────────┐
│   capture.py     │       │    tcp_client.py      │
│                  │       │                       │
│ - cv2.VideoCapture│      │ - socket.connect()    │
│ - Lê frames      │       │ - socket.send()       │
│ - Frame skip (÷3)│       │ - Reconexão automática│
└──────────┬───────┘       └──────────▲────────────┘
           │                          │
           ▼                          │
┌──────────────────┐       ┌──────────────────────┐
│   detector.py    │──────▶│    Queue (thread-safe)│
│                  │       │                       │
│ - YOLO.predict() │       │ DetectionResult:      │
│ - Filtra por     │       │  {object, timestamp}  │
│   confiança>0.5  │       └──────────────────────┘
└──────────────────┘
```

### Responsabilidades por Módulo

| Módulo | Responsabilidade |
|---|---|
| `main.py` | Entrypoint CLI, inicialização, gerenciamento de threads, shutdown gracioso |
| `capture.py` | Captura de frames via OpenCV, frame skip, entrega frame ao detector |
| `detector.py` | Carrega modelo YOLO, executa inferência, filtra detecções por confiança |
| `tcp_client.py` | Conexão TCP ao FlexSim, envio de mensagens, reconexão automática |

---

## 5. Modelo de Dados

### DetectionResult (dict interno entre módulos)
```python
{
    "object": str,        # nome da classe detectada (ex: "produto_A")
    "confidence": float,  # confiança da detecção (0.0 - 1.0)
    "timestamp": float,   # time.time() no momento da detecção
}
```

### Mensagem TCP (string enviada ao FlexSim)
```
DETECTED:nome_objeto,timestamp\n
```

### Configuração (variáveis no topo de main.py)
```python
CAMERA_INDEX = 0          # índice da webcam
FRAME_SKIP = 3            # inferência a cada N frames
CONFIDENCE_THRESHOLD = 0.5
FLEXSIM_HOST = "localhost"
FLEXSIM_PORT = 5005
RECONNECT_ATTEMPTS = 3
RECONNECT_DELAY = 2       # segundos
```

---

## 6. Padrões de Implementação

### Padrão de Threading
```python
# Thread principal: captura + inferência
# Thread secundária: envio TCP
# Comunicação via queue.Queue() (thread-safe, sem locks manuais)

import queue
detection_queue = queue.Queue(maxsize=10)  # buffer limitado para evitar acúmulo
```

### Padrão de Reconexão TCP
```python
# Tentar conectar até RECONNECT_ATTEMPTS vezes
# Se falhar todas, logar erro e encerrar graciosamente
# Se perder conexão durante execução, tentar reconectar antes de descartar detecção
```

### Padrão de Shutdown
```python
# Capturar KeyboardInterrupt (Ctrl+C) no main
# Sinalizar threads para parar via threading.Event()
# Fechar socket TCP e câmera antes de encerrar
```

---

## 7. Configuração do FlexSim

Para conectar ao sistema Python, o modelo FlexSim precisa:

```flexscript
// Na inicialização do modelo (On Reset ou On Run Start):
socketinit();
servercreatemain(5005);
int conn = serveraccept(0);  // bloqueia até Python conectar

// Para receber dados (em um loop ou trigger):
string data = serverreceive(conn, NULL, 256, 1);  // non-blocking
// Parsear: split por "," para obter objeto e timestamp
```

---

## 8. Infraestrutura e Deploy

### Ambiente de Execução
- Máquina única: laptop Windows com FlexSim instalado
- Python 3.10+ com `venv` recomendado
- Sem Docker, sem CI/CD, sem cloud — PoC local

### Inicialização do Sistema (ordem)
1. Abrir FlexSim e carregar modelo configurado com receptor TCP
2. Rodar script Python: `python src/main.py`
3. Python conecta ao FlexSim via TCP
4. Sistema operacional — monitorar detecções no FlexSim

### Dependências
```
# requirements.txt
ultralytics>=8.0.0
opencv-python>=4.8.0
numpy>=1.24.0
```

---

## 9. Riscos Técnicos e Mitigações

| Risco | Mitigação Arquitetural |
|---|---|
| Modelo YOLO não detecta objetos específicos | Testar com amostras reais antes da demo; ajustar `CONFIDENCE_THRESHOLD` |
| Latência > 2s | Reduzir resolução do frame em `capture.py`; aumentar `FRAME_SKIP` |
| Conexão TCP instável | Reconexão automática em `tcp_client.py` |
| Thread de captura e TCP desincronizadas | `queue.Queue(maxsize=10)` — descarta detecções antigas se fila cheia |
| Iluminação inadequada | Validar ambiente físico antes da demo; ajustar parâmetros de captura |

---

## 10. Fora do Escopo (PoC)

- Interface gráfica própria
- Banco de dados ou logging persistente
- Múltiplas câmeras ou linhas
- Fine-tuning do modelo YOLO
- Deploy em hardware dedicado
- Autenticação ou criptografia na comunicação TCP
- Testes automatizados formais
