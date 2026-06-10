# Estrutura de Arquivos do Projeto

## 📁 Visão Geral da Estrutura

```
PDI_Project_DigitalTwin/
│
├── README.md
├── requirements.txt
├── config.ini
├── .gitignore
│
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── camera_manager.py
│   ├── object_detector.py
│   ├── tcp_client.py
│   └── config_loader.py
│
├── models/
│   ├── yolov3/
│   │   ├── yolov3.weights          (arquivo grande - não commitar)
│   │   ├── yolov3.cfg
│   │   └── coco.names
│   │
│   ├── tflite/
│   │   └── mobilenet_v2.tflite
│   │
│   └── README.md                    (instruções para download dos modelos)
│
├── flexsim/
│   ├── socket_listener.txt          (código para FlexSim)
│   ├── item_creator.txt             (código para criar items)
│   ├── message_parser.txt           (código para parse de mensagens)
│   └── README.md                    (instruções de configuração FlexSim)
│
├── logs/
│   ├── detections.csv               (log de detecções)
│   ├── errors.log                   (log de erros)
│   └── connections.log              (log de conexões TCP)
│
├── tests/
│   ├── __init__.py
│   ├── test_camera.py
│   ├── test_detector.py
│   ├── test_tcp.py
│   └── test_integration.py
│
├── docs/
│   ├── installation.md
│   ├── configuration.md
│   ├── usage.md
│   ├── troubleshooting.md
│   └── images/
│       ├── architecture.png
│       └── flexsim_setup.png
│
└── examples/
    ├── simple_detection.py
    ├── batch_processing.py
    └── custom_objects.py
```

---

## 📄 Descrição dos Arquivos

### Raiz do Projeto

#### `README.md`
```markdown
# Object Detection to FlexSim

Sistema de detecção de objetos em tempo real com câmera
e envio via TCP para FlexSim.

## Instalação Rápida
...

## Uso
...
```

#### `requirements.txt`
```
opencv-python==4.8.0.74
numpy==1.24.3
tensorflow==2.13.0  # opcional
mediapipe==0.10.3   # opcional
```

#### `config.ini`
```ini
[CAMERA]
device_id = 0
width = 640
height = 480
fps = 30

[DETECTION]
model_type = yolo
confidence_threshold = 0.5
capture_interval = 3

[FLEXSIM]
host = localhost
port = 5000
retry_interval = 5
max_retries = 3

[LOGGING]
enabled = true
log_detections = true
log_path = logs/
```

#### `.gitignore`
```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/

# Modelos (arquivos grandes)
models/yolov3/*.weights
models/tflite/*.tflite

# Logs
logs/*.log
logs/*.csv

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db
```

---

### 📂 `src/` - Código Principal

#### `main.py`
```python
"""
Ponto de entrada principal do sistema
"""
from camera_manager import CameraManager
from object_detector import ObjectDetector
from tcp_client import TCPClient
from config_loader import ConfigLoader

def main():
    # Inicializa componentes
    # Loop principal
    pass

if __name__ == "__main__":
    main()
```

#### `camera_manager.py`
```python
"""
Gerencia captura e processamento da câmera
"""
import cv2

class CameraManager:
    def __init__(self, device_id=0):
        pass
    
    def start(self):
        pass
    
    def capture_frame(self):
        pass
    
    def release(self):
        pass
```

#### `object_detector.py`
```python
"""
Detecta objetos usando modelos de IA
"""
import cv2
import numpy as np

class ObjectDetector:
    def __init__(self, model_type='yolo'):
        pass
    
    def load_model(self):
        pass
    
    def detect(self, frame):
        pass
```

#### `tcp_client.py`
```python
"""
Cliente TCP para comunicação com FlexSim
"""
import socket
import time

class TCPClient:
    def __init__(self, host, port):
        pass
    
    def connect(self):
        pass
    
    def send_message(self, message):
        pass
    
    def disconnect(self):
        pass
```

#### `config_loader.py`
```python
"""
Carrega e valida configurações do config.ini
"""
import configparser

class ConfigLoader:
    def __init__(self, config_path='config.ini'):
        pass
    
    def load(self):
        pass
    
    def get(self, section, key):
        pass
```

---

### 📂 `models/` - Modelos de IA

#### `models/README.md`
```markdown
# Modelos de Detecção

## Download dos Modelos

### YOLOv3
bash
wget https://pjreddie.com/media/files/yolov3.weights
mv yolov3.weights yolov3/


### MobileNet (TensorFlow Lite)
bash
wget https://storage.googleapis.com/...
mv mobilenet_v2.tflite tflite/

```

---

### 📂 `flexsim/` - Scripts FlexSim

#### `flexsim/README.md`
```markdown
# Configuração FlexSim

## Passo 1: Criar SocketListener
...

## Passo 2: Adicionar Scripts
...
```

#### `socket_listener.txt`
```cpp
// Código para OnReset do modelo
Object listener = Model.find("SocketListener");
listener.port = 5000;
listener.listenForConnections();
```

#### `message_parser.txt`
```cpp
// Código para OnMessage do SocketListener
string msg = param(1);
// Parse da mensagem
```

---

### 📂 `logs/` - Arquivos de Log

#### `detections.csv`
```csv
timestamp,object_name,confidence,image_path
2024-12-10 14:30:15,garrafa,0.95,captures/img_001.jpg
2024-12-10 14:30:18,caixa,0.87,captures/img_002.jpg
```

#### `errors.log`
```
2024-12-10 14:25:10 - ERROR - Camera connection failed
2024-12-10 14:25:15 - WARNING - Low confidence detection (0.42)
```

---

### 📂 `tests/` - Testes Unitários

#### `test_camera.py`
```python
"""
Testes para CameraManager
"""
import unittest
from src.camera_manager import CameraManager

class TestCameraManager(unittest.TestCase):
    def test_camera_init(self):
        pass
```

---

### 📂 `docs/` - Documentação

#### `docs/installation.md`
```markdown
# Guia de Instalação

## Requisitos
...

## Instalação Passo a Passo
...
```

#### `docs/usage.md`
```markdown
# Como Usar

## Execução Básica
python src/main.py


## Configurações Avançadas
...
```

---

### 📂 `examples/` - Exemplos

#### `simple_detection.py`
```python
"""
Exemplo simples de detecção sem FlexSim
"""
from src.camera_manager import CameraManager
from src.object_detector import ObjectDetector

# Código exemplo
```

---

## 🚀 Ordem de Criação Recomendada

1. **Criar estrutura de pastas**
   ```bash
   mkdir -p src models/yolov3 flexsim logs tests docs examples
   ```

2. **Criar arquivos de configuração**
   - `requirements.txt`
   - `config.ini`
   - `.gitignore`

3. **Implementar módulos core** (em ordem)
   - `config_loader.py`
   - `camera_manager.py`
   - `object_detector.py`
   - `tcp_client.py`
   - `main.py`

4. **Adicionar scripts FlexSim**
   - `socket_listener.txt`
   - `message_parser.txt`

5. **Criar documentação**
   - `README.md`
   - `docs/installation.md`

6. **Adicionar testes**
   - `test_camera.py`
   - `test_tcp.py`

---

## 📊 Tamanho Aproximado dos Arquivos

| Arquivo/Pasta | Tamanho |
|---------------|---------|
| `yolov3.weights` | ~240 MB |
| `mobilenet_v2.tflite` | ~3.4 MB |
| Scripts Python | ~50 KB total |
| Scripts FlexSim | ~10 KB total |
| Logs (por dia) | ~1-10 MB |
| Documentação | ~100 KB |

---

## 🔧 Comandos Úteis

### Inicializar projeto
```bash
# Criar estrutura
mkdir -p src models/yolov3 flexsim logs tests docs examples

# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Instalar dependências
pip install -r requirements.txt
```

### Executar
```bash
# Modo normal
python src/main.py

# Modo debug
python src/main.py --debug

# Modo simulação (sem FlexSim)
python src/main.py --simulate
```

### Testes
```bash
# Todos os testes
python -m pytest tests/

# Teste específico
python -m pytest tests/test_camera.py
```

---

## 📝 Notas Importantes

- **Modelos grandes**: Não versionar arquivos `.weights` no Git
- **Logs**: Limpar periodicamente a pasta `logs/`
- **Configurações**: Usar variáveis de ambiente para produção
- **FlexSim**: Manter scripts separados para fácil manutenção
- **Testes**: Adicionar testes antes de modificações grandes