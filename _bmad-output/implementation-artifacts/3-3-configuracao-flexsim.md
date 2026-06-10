# Story 3.3: Configuração do FlexSim como Servidor TCP

**Epic:** 3 — Integração com FlexSim — Digital Twin ao Vivo
**Status:** done

## Story

Como desenvolvedor (JOHANNES),
Quero configurar o modelo FlexSim para atuar como servidor TCP na porta 5005,
Para que o sistema Python consiga conectar e o Digital Twin receba as detecções em tempo real.

## Acceptance Criteria

**AC1:**
Given o modelo FlexSim aberto
When o evento "On Reset" ou "On Run Start" é executado
Then o FlexSim inicializa o socket TCP com `socketinit()` e `servercreatemain(5005)`, ficando na escuta

**AC2:**
Given o servidor TCP ativo no FlexSim
When o script Python executa `python src/main.py`
Then a conexão TCP é aceita via `serveraccept(1)` e o FlexSim começa a receber mensagens

**AC3:**
Given uma mensagem recebida no formato `DETECTED:nome_objeto,timestamp\n`
When o FlexSim faz o parse via `split()` no FlexScript
Then o objeto `nome_objeto` e o timestamp são identificados e armazenados nos labels do processFlow

## Tasks/Subtasks

- [x] Task 1: Configurar Custom Code: Init TCP no Process Flow
  - [x] `socketinit()` + `serverclosemain()` + `servercreatemain(5005)`
  - [x] Labels `int_aux_TcpConn` e `int_aux_TcpServidorAtivo` inicializados no processFlow
  - [x] Log via `mpt()` confirmando criação do servidor

- [x] Task 2: Configurar Custom Code: Accept TCP no loop do Process Flow
  - [x] Guard `if(int_aux_TcpConn == 0)` — só aceita se ainda não conectado
  - [x] `serveraccept(1)` com timeout não-bloqueante
  - [x] Armazena conn ID em `processFlow.labels["int_aux_TcpConn"]`

- [x] Task 3: Configurar Custom Code: Receive TCP no loop do Process Flow
  - [x] `serverreceive()` com `NonBlocking=1` — não trava simulação
  - [x] Parse em camadas: `\n` → `:` → `,`
  - [x] Armazena `str_input_UltimoObjeto` e `str_input_UltimoTimestamp` nos labels
  - [x] Log via `mpt()` para cada detecção recebida

- [x] Task 4: Estrutura do Process Flow com loop
  - [x] Source → Init TCP → (Accept TCP + Receive TCP + Delay 5s) → loop

## Dev Notes

### Estrutura do Process Flow

```
Source
  └─► Custom Code: Init TCP
        └─► [loop]
              ├─ Custom Code: Accept TCP
              ├─ Custom Code: Receive TCP
              └─ Delay: 5 segundos ──► (volta para Accept)
```

### Custom Code: Init TCP

```flexscript
Object current = param(1);
treenode activity = param(2);
Token token = param(3);
treenode processFlow = ownerobject(activity);

int int_cfg_PortaTcp = 5005;
int int_aux_InitOk = 0;

int_aux_InitOk = socketinit();
serverclosemain();  // fecha servidor anterior (seguro para Reset)
servercreatemain(int_cfg_PortaTcp);

processFlow.labels.assert("int_aux_TcpConn").value = 0;
processFlow.labels.assert("int_aux_TcpServidorAtivo").value = 1;

applicationcommand("systemconsole");
mpt("TCP Server criado na porta " + string.fromNum(int_cfg_PortaTcp));
```

### Custom Code: Accept TCP

```flexscript
Object current = param(1);
treenode activity = param(2);
Token token = param(3);
treenode processFlow = ownerobject(activity);

int int_aux_Conn = 0;
int int_aux_ConnAtual = processFlow.labels["int_aux_TcpConn"].value;

if(int_aux_ConnAtual == 0)  // só aceita se ainda não conectado
{
    int_aux_Conn = serveraccept(1);  // timeout 1s, não-bloqueante

    if(int_aux_Conn > 0)
    {
        processFlow.labels.assert("int_aux_TcpConn").value = int_aux_Conn;

        applicationcommand("systemconsole");
        mpt("TCP Server FlexSim conectado. Conn=" + string.fromNum(int_aux_Conn));
    }
}
```

### Custom Code: Receive TCP

```flexscript
Object current = param(1);
treenode activity = param(2);
Token token = param(3);
treenode processFlow = ownerobject(activity);

int int_cfg_BufferSize = 1024;
int int_cfg_NonBlocking = 1;

int int_aux_Conn = 0;
string str_aux_Buffer = "";
string str_input_Data = "";

Array arr_aux_Linhas = [];
Array arr_aux_Msg = [];
Array arr_aux_Payload = [];

string str_aux_Prefixo = "";
string str_input_Objeto = "";
string str_input_Timestamp = "";

int_aux_Conn = processFlow.labels["int_aux_TcpConn"].value;

if(int_aux_Conn > 0)
{
    str_input_Data = serverreceive(int_aux_Conn, str_aux_Buffer, int_cfg_BufferSize, int_cfg_NonBlocking);

    if(str_input_Data.length > 0)
    {
        arr_aux_Linhas = str_input_Data.split("\n");

        for(int int_i = 1; int_i <= arr_aux_Linhas.length; int_i++)
        {
            if(arr_aux_Linhas[int_i].length > 0)
            {
                arr_aux_Msg = arr_aux_Linhas[int_i].split(":");

                if(arr_aux_Msg.length >= 2)
                {
                    str_aux_Prefixo = arr_aux_Msg[1];

                    if(str_aux_Prefixo == "DETECTED")
                    {
                        arr_aux_Payload = arr_aux_Msg[2].split(",");

                        if(arr_aux_Payload.length >= 2)
                        {
                            str_input_Objeto    = arr_aux_Payload[1];
                            str_input_Timestamp = arr_aux_Payload[2];

                            processFlow.labels.assert("str_input_UltimoObjeto").value    = str_input_Objeto;
                            processFlow.labels.assert("str_input_UltimoTimestamp").value = str_input_Timestamp;

                            applicationcommand("systemconsole");
                            mpt("Recebido: objeto=" + str_input_Objeto + " timestamp=" + str_input_Timestamp);
                        }
                    }
                }
            }
        }
    }
}
```

### Labels disponíveis no processFlow após execução

| Label | Tipo | Descrição |
|---|---|---|
| `int_aux_TcpConn` | int | ID da conexão TCP aceita (0 = sem conexão) |
| `int_aux_TcpServidorAtivo` | int | Flag de servidor iniciado (1 = ativo) |
| `str_input_UltimoObjeto` | string | Nome do último objeto detectado |
| `str_input_UltimoTimestamp` | string | Timestamp da última detecção |

### Ponto de atenção — Latência

O `Delay: 5 segundos` no loop resulta em latência máxima de ~5s entre detecção e atualização do Digital Twin.
O PRD exige latência < 2s (NFR1). Para cumprir o KPI, reduzir o delay para **0.5s ou 1s**.

### Ordem de Inicialização

```
1. Abrir FlexSim → carregar modelo → clicar Reset (inicia servidor TCP na porta 5005)
2. Aguardar log "TCP Server criado na porta 5005" no System Console
3. Rodar: python src/main.py
4. Aguardar log "TCP Server FlexSim conectado" no System Console
5. Sistema operacional — detecções chegam ao Digital Twin a cada ciclo do loop
```

## File List

- Modelo FlexSim (`.fsm`) — Process Flow com 3 Custom Codes + Delay configurados

## Change Log

- 2026-06-03: Story 3.3 implementada — FlexScript validado e documentado com código real
