# Story 3.1: Cliente TCP que Conecta ao FlexSim

**Epic:** 3 — Integração com FlexSim — Digital Twin ao Vivo
**Status:** done

## Story

Como desenvolvedor,
Quero que o módulo TCP conecte ao servidor FlexSim e transmita detecções no formato correto,
Para que os dados da linha cheguem ao Digital Twin.

## Acceptance Criteria

**AC1:**
Given o FlexSim com `servercreatemain(FLEXSIM_PORT)` ativo
When o `tcp_client.py` é iniciado
Then a conexão TCP é estabelecida com sucesso

**AC2:**
Given uma detecção disponível
When o cliente envia a mensagem
Then o formato é exatamente `DETECTED:nome_objeto,timestamp\n`

**AC3:**
Given a conexão TCP perdida
When o cliente detecta a falha
Then tenta reconectar até `RECONNECT_ATTEMPTS` vezes com intervalo de `RECONNECT_DELAY` segundos, logando cada tentativa

## Tasks/Subtasks

- [x] Task 1: Implementar tcp_client.py com connect(), send(), close()
  - [x] connect() tenta até RECONNECT_ATTEMPTS vezes com RECONNECT_DELAY entre tentativas
  - [x] send() formata mensagem como `DETECTED:objeto,timestamp\n`
  - [x] send() tenta reconectar automaticamente se conexão perdida
  - [x] close() encerra socket limpo
- [x] Task 2: Criar tests/test_story_3_1.py com mocks de socket
  - [x] Testar connect() bem-sucedido (AC1)
  - [x] Testar formato da mensagem enviada (AC2)
  - [x] Testar retry de reconexão com log (AC3)

## Dev Notes

### Context
- tcp_client.py skeleton criado na Story 1.1
- Usar unittest.mock para mockar socket.socket
- Formato exato: `DETECTED:nome_objeto,timestamp\n` codificado em UTF-8
- send() deve tentar reconectar automaticamente se _sock é None (conexão perdida)

### Architecture References
- Python = cliente TCP, FlexSim = servidor
- Porta padrão: 5005
- Reconexão: 3 tentativas, 2s de intervalo

## Dev Agent Record

### Completion Notes
- tcp_client.py implementado com connect(), send() com reconexão automática, close()
- send() formata `DETECTED:objeto,timestamp\n` e tenta reconectar se socket perdido
- 12 testes cobrindo todos os ACs com mocks de socket

## File List

- `src/tcp_client.py` (modified)
- `tests/test_story_3_1.py` (created)

## Change Log

- 2026-03-23: Story 3.1 implementada — cliente TCP com reconexão automática
