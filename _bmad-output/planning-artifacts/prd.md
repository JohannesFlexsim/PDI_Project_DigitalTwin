---
stepsCompleted: [step-01-init, step-02-discovery, step-03-success, step-04-journeys, step-05-domain, step-06-features, step-07-requirements, step-08-constraints, step-09-risks, step-10-review, step-11-complete]
inputDocuments:
  - _bmad-output/planning-artifacts/product-brief-PDI_Project_DigitalTwin-2026-01-27.md
workflowType: 'prd'
briefCount: 1
researchCount: 0
brainstormingCount: 0
projectDocsCount: 0
classification:
  projectType: iot_embedded_backend
  domain: scientific_industrial_ai
  complexity: medium
  projectContext: greenfield
---

# Product Requirements Document — PDI_Project_DigitalTwin

**Autor:** JOHANNES
**Data:** 2026-03-16
**Status:** PoC (Proof of Concept)

---

## 1. Visão Geral

O **PDI_Project_DigitalTwin** é uma PoC de sistema de visão computacional que detecta produtos em uma linha de produção via webcam e transmite os dados em tempo real para o FlexSim via TCP, criando um Digital Twin simplificado da linha.

**Problema:** Não existe controle de produção implementado. Supervisores dependem de inspeção visual manual — lenta, imprecisa e custosa.

**Solução:** Webcam + modelo de IA (YOLO/MobileNet) detecta produtos na linha e envia dados via TCP ao FlexSim, que exibe o estado em tempo real.

---

## 2. Usuários

| Usuário | Papel |
|---|---|
| **Carlos** (Supervisor) | Usuário principal — monitora a linha pelo FlexSim |
| **JOHANNES** (Desenvolvedor) | Instala, configura e executa o sistema |
| **Diretoria** | Observa a demo para decisão de adoção |

---

## 3. Jornadas de Usuário

### Carlos — Monitoramento em tempo real (jornada principal)
Carlos abre o FlexSim no PC e vê o status da linha de produção atualizado em tempo real, sem precisar se deslocar fisicamente. Quando um produto é detectado pela câmera, o FlexSim reflete o evento em segundos. Carlos consegue acompanhar o fluxo da linha de forma passiva, sem intervenção manual.

### JOHANNES — Setup e execução
JOHANNES posiciona a webcam apontada para a linha, inicia o script Python, confirma que a conexão TCP com o FlexSim está ativa e que os dados de detecção estão chegando corretamente. Em caso de falha na conexão, reinicia o script.

### Diretoria — Observação da demo
A diretoria assiste à demonstração ao vivo: produto passa pela câmera → sistema detecta → FlexSim atualiza em tempo real. O objetivo é validar a viabilidade técnica e aprovar a continuidade do projeto.

---

## 4. Critérios de Sucesso

### Usuário
- Carlos vê o estado da linha no FlexSim sem precisar ir até ela
- Detecção sem atraso perceptível (latência < 2 segundos)

### Negócio
- PoC funcional demonstrada para a diretoria
- Viabilidade técnica da integração câmera → IA → TCP → FlexSim comprovada

### Técnico
- Detecção de produtos com accuracy > 80% em condições de demo
- Transmissão TCP estável por pelo menos 30 minutos contínuos
- Sistema roda em uma única máquina (laptop do desenvolvedor)

---

## 5. Funcionalidades

### MVP (escopo da PoC)

| # | Funcionalidade | Descrição |
|---|---|---|
| F1 | Captura de vídeo | Leitura de frames via webcam do laptop |
| F2 | Detecção de objetos | Inferência com YOLO ou MobileNet para detectar produtos/peças |
| F3 | Transmissão TCP | Envio dos dados de detecção (ex: tipo, timestamp) ao FlexSim via TCP |
| F4 | Integração FlexSim | FlexSim recebe os dados e atualiza o modelo da linha em tempo real |
| F5 | Execução via script | Sistema iniciado por linha de comando, sem interface gráfica própria |

### Fora do Escopo (PoC)
- Interface gráfica própria
- Histórico / banco de dados
- Múltiplas câmeras ou linhas
- Alertas automáticos
- Treinamento customizado de modelo
- Deploy em hardware dedicado

---

## 6. Requisitos Técnicos

| Categoria | Requisito |
|---|---|
| **Linguagem** | Python |
| **Modelo IA** | YOLOv8 (ultralytics) ou MobileNet via OpenCV — pré-treinado |
| **Câmera** | Webcam integrada do laptop (OpenCV VideoCapture) |
| **Comunicação** | TCP socket (Python `socket` lib) |
| **FlexSim** | Receptor TCP configurado para receber dados da PoC |
| **Latência alvo** | < 2 segundos câmera → FlexSim |
| **Ambiente** | Máquina única (laptop do desenvolvedor) |
| **Sistema Operacional** | Windows (compatível com o ambiente FlexSim) |

---

## 7. Restrições e Premissas

- A câmera utilizada é a **webcam do laptop** — sem hardware adicional
- O protocolo de comunicação é **TCP simples** — já definido pelo FlexSim
- O modelo de IA será **pré-treinado** (COCO dataset) — fine-tuning apenas se necessário para a demo
- O FlexSim já está instalado e configurado no ambiente de uso
- **Não há requisito de segurança, autenticação ou criptografia** na PoC
- **Não há requisito de persistência** — sem banco de dados ou logs obrigatórios

---

## 8. Riscos

| Risco | Probabilidade | Mitigação |
|---|---|---|
| Modelo pré-treinado não detecta os produtos específicos da linha | Média | Testar com amostras antes da demo; fine-tuning leve se necessário |
| Latência > 2s em condições reais | Baixa | Reduzir resolução do frame; otimizar frequência de inferência |
| Instabilidade da conexão TCP com FlexSim | Baixa | Implementar reconexão automática simples no script |
| Iluminação inadequada para a câmera | Média | Testar antecipadamente o ambiente físico da demo |

---

## 9. Escopo Futuro (Pós-PoC)

Caso a PoC seja aprovada, as próximas evoluções naturais seriam:
- Suporte a múltiplas câmeras e linhas
- Dashboard de monitoramento próprio
- Histórico de dados e análises
- Fine-tuning do modelo para produtos específicos
- Deploy em câmeras industriais dedicadas
- Alertas automáticos de gargalos e anomalias
