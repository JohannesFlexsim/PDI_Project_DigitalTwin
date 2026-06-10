---
stepsCompleted: [1, 2, 3]
inputDocuments:
  - project_structure.md
date: 2026-01-27
author: JOHANNES
---

# Product Brief: PDI_Project_DigitalTwin

## Executive Summary

O PDI_Project_DigitalTwin é um sistema de visão computacional que detecta produtos acabados e peças em linhas de produção, transmitindo dados em tempo real para o FlexSim via TCP. O objetivo é criar um Digital Twin que permita supervisores visualizarem o status da linha, preverem gargalos e tomarem decisões mais rápidas — eliminando a perda de dinheiro causada pela falta de visibilidade operacional.

---

## Core Vision

### Problem Statement

Atualmente não existe controle de produção implementado na operação. A falta de informação em tempo real causa demora na identificação de problemas e lentidão na tomada de decisões.

### Problem Impact

A ausência de visibilidade sobre o status da linha de produção resulta diretamente em perda de dinheiro — seja por gargalos não identificados, decisões atrasadas ou ineficiências operacionais não detectadas.

### Why Existing Solutions Fall Short

Sensores tradicionais são rígidos e limitados em flexibilidade. Soluções de Digital Twin prontas no mercado não são conhecidas ou não oferecem integração nativa com FlexSim, que já é utilizado na operação.

### Proposed Solution

Um sistema baseado em câmera e inteligência artificial (YOLO/MobileNet) que:
- Detecta produtos acabados e peças em tempo real
- Transmite dados via TCP para o FlexSim
- Cria um Digital Twin da linha de produção
- Permite que supervisores monitorem o status e prevejam gargalos

### Key Differentiators

| Diferencial | Descrição |
|-------------|-----------|
| Integração FlexSim | Conexão direta e nativa com o software de simulação já utilizado |
| Flexibilidade | Câmera + IA adapta-se facilmente a diferentes layouts e produtos |
| Aprendizado estratégico | Oportunidade de desenvolver competência em um novo core business |

---

## Target Users

### Primary Users

**Persona: Carlos - Supervisor de Produção**

| Aspecto | Descrição |
|---------|-----------|
| **Cargo** | Supervisor de Produção |
| **Rotina** | Anda pela fábrica monitorando a linha e acompanha informações pelo PC |
| **Frustração atual** | Precisa analisar visualmente cada objeto/peça de forma manual — processo lento e sujeito a erros |
| **Necessidade** | Visibilidade em tempo real do status da linha sem depender de inspeção visual constante |
| **Momento "aha!"** | Quando conseguir ver no FlexSim exatamente o que está acontecendo na linha, sem precisar ir até lá |

**Como o PDI_Project_DigitalTwin ajuda Carlos:**
- Elimina a necessidade de análise visual manual
- Fornece dados em tempo real no PC enquanto ele circula pela fábrica
- Permite identificar gargalos antes que virem problemas críticos

---

### Secondary Users

| Usuário | Papel no Sistema |
|---------|------------------|
| **Engenheiros** | Analisam dados históricos para otimizar processos e layout |
| **Manutenção** | Recebem alertas quando algo indica falha ou anomalia na linha |
| **Diretoria** | Tomam decisão de adoção; acompanham KPIs de alto nível |

---

### User Journey

| Etapa | Descrição |
|-------|-----------|
| **Descoberta** | Diretoria aprova projeto; Supervisores são apresentados ao sistema |
| **Onboarding** | Câmera instalada na linha; FlexSim configurado para receber dados |
| **Uso diário** | Carlos monitora o Digital Twin no PC enquanto circula pela fábrica |
| **Momento de valor** | Carlos identifica um gargalo no FlexSim e age antes do problema escalar |
| **Longo prazo** | Sistema torna-se ferramenta essencial para decisões de produção |
