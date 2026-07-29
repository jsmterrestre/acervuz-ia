# Spec — Calculadora de Execução Penal (acervuz.ia)

**Status:** Draft v1 — aguarda decisão de 3 perguntas no fim do doc.
**Autor:** Lincoln + Dr. Prado (parecer cético) + spec compilado em 2026-05-14.
**Público da spec:** PO/dev (Lincoln) + sócio criminalista do escritório piloto.

---

## TL;DR (pro sócio criminalista, em 60 segundos)

Vamos adicionar ao chat do acervuz.ia uma ferramenta que **calcula progressão de regime e livramento condicional** com **memória de cálculo passo-a-passo**, citação da base legal de cada fração aplicada, e disclaimer de estimativa. Não é IA "adivinhando" — é função matemática que codifica a Lei 13.964/19 + art. 112 LEP + art. 83 CP. O LLM só conversa pra coletar os 8 parâmetros e redige a memória em texto jurídico.

**Quem usa:** o seu associado júnior fazendo o parecer de execução.
**O que muda pra você:** revisa em 2 minutos ao invés de refazer do zero.
**Risco:** zero alucinação no cálculo (lei é código). Risco residual: extração errada de PDF — mitigado por confirmação campo-a-campo.

---

## 1. Contexto Atual

| Componente | Como funciona hoje | Status |
|------------|-------------------|--------|
| Chat backend (`src/backend/app/routes/chat.py:29`) | `POST /api/chat/message` (e `/stream` SSE) — recebe pergunta, faz RAG, devolve texto | OK |
| Pipeline RAG (`src/backend/app/services/rag.py:87`) | embed → hybrid search OpenSearch → format context → LLM → resposta com citações | OK |
| LLM (`src/backend/app/services/llm.py`) | Abstração local (Ollama) / cloud (OpenAI). `temperature=0.1`, `max_tokens=2000` | OK |
| Tool use / function calling | **NÃO existe.** Zero referências no codebase. | PROBLEMA — bloqueia a feature |
| Schema de mensagem (`src/backend/app/schemas/chat.py:17`) | `message + conversation_id + mode + filters`. Sem campo de tool calls, sem anexos | PROBLEMA — precisa estender |
| System prompt (`src/backend/app/services/rag.py:12`) | Hardcoded, instrui anti-alucinação e citação de fontes | OK (mas vai ganhar instruções de tool) |
| Upload de PDF no chat | Ícone existe (`chat-input.tsx:130`), **sem handler**. Rota separada em `documents.py` (não conectada ao chat) | PROBLEMA — placeholder UI sem lógica |
| Render markdown (`message-bubble.tsx:26`) | Suporta bold, listas, code blocks. Remove inline `[Fonte N]` antes de exibir | OK pra texto, **precisa de novo bloco visual** pra memória de cálculo |
| Painel de citações (`sources-panel.tsx`) | Mostra peças citadas no lateral | OK (será reusado pra extração de PDF) |
| State frontend (`use-chat.ts:43`) | Local React state, sem store global | OK |

**Onde mora a lacuna:** o chat sabe responder via RAG, mas não sabe **executar** uma operação determinística e voltar com resultado estruturado. Toda a feature depende de criar infra de tool use que hoje não existe.

---

## 2. Comportamento Desejado

Júnior digita no chat algo como *"calcula a progressão de regime do José da Silva, sentença pra 8 anos por tráfico, primário, preso preventivo desde março"*. O sistema:

1. **Reconhece a intenção** de cálculo de execução penal.
2. **Lista os 8 parâmetros necessários** e identifica o que tem, o que falta, o que está ambíguo.
3. **Conversa pra preencher os faltantes** (uma pergunta de cada vez, didática). Se tiver PDF da sentença anexado/no acervo, oferece extração assistida com **confirmação campo-a-campo**.
4. **Chama a função determinística** `calcular_progressao(params)` quando os 8 parâmetros estão confirmados.
5. **Devolve memória de cálculo** em markdown copiável: parâmetros recebidos → fração aplicada (com art. + redação) → conta passo-a-passo → datas-chave → disclaimer.
6. **Recusa explicitamente** se a hipótese cair fora do escopo v1 (remição, falta grave, concurso, prescrição).

---

## 3. Fluxo Proposto

### 3.1 Fluxo do usuário (júnior)

```
[Júnior]: "calcula progressão pro réu João, condenado 8 anos por tráfico, primário, preso desde 10/03/2024"

[Chat reconhece intent: cálculo execução penal]
[Chat]: "Identifiquei 5 dos 8 parâmetros. Faltam:
   • Crime hediondo: tráfico privilegiado (§4º) NÃO é hediondo, tráfico simples é. Qual?
   • Reincidência específica: só primário, ou primário sem antecedente em hediondo?
   • Detração em dias: você quer que eu calcule a partir da data de prisão preventiva (10/03/2024)?
  Tem PDF da sentença pra eu extrair com mais precisão?"

[Júnior]: "tráfico simples, primário sem antecedente, detração calcula sim"

[Chat]: "Confirmando:
   • Pena: 8 anos
   • Início: 10/03/2024 (data da preventiva, usada pra detração)
   • Primário, sem antecedente em hediondo
   • Hediondo: sim, sem resultado morte
   • Detração: dias desde 10/03/2024 até hoje
  Confirma todos os parâmetros pra eu calcular?"

[Júnior]: "confirma"

[Chat invoca calcular_progressao(...) → recebe estrutura → redige memória]

[Chat]: 
   ## Memória de Cálculo — Execução Penal
   
   **Parâmetros**
   - Pena: 8 anos
   - Crime: hediondo sem resultado morte
   - Réu: primário, sem antecedente em crime hediondo
   - Início do cumprimento: 10/03/2024 (preventiva, detrai 432 dias até hoje)
   
   **Progressão fechado → semi-aberto**
   - Fração aplicada: 40% (art. 112, V, LEP, redação Lei 13.964/19)
   - 40% de 8 anos = 3 anos e 2 meses e 12 dias
   - Detração: -432 dias = ajuste pra 1 ano, 11 meses e 12 dias a cumprir
   - **Data prevista: 22/02/2026** ✓ progredível
   
   **Progressão semi → aberto**
   - Fração: mais 25% ... [etc]
   
   **Livramento condicional**
   - Fração: 2/3 (art. 83, V, CP — vedado se reincidente específico em hediondo)
   - 2/3 de 8 anos = 5 anos e 4 meses
   - Detração aplicada: ...
   - **Data prevista: 10/07/2029**
   
   **Término da pena**
   - 8 anos contados de 10/03/2024 = **10/03/2032**
   
   ---
   ⚠️ *Cálculo estimado, sujeito a guia de execução, eventual remição, falta grave, e decisões da VEP. Última atualização legal: Lei 13.964/19. Não cobre: concurso de crimes, remição, falta grave.*
```

### 3.2 Fluxo técnico (backend)

```python
# 1. Rota /api/chat/message recebe mensagem
# 2. LLM chamado com tools=[calcular_progressao_tool_definition]
# 3. LLM decide: invoca a tool com os parâmetros que extraiu da conversa
# 4. Backend intercepta tool_call, executa calcular_progressao(**params)
# 5. Retorno estruturado: {datas, fracoes, base_legal, memoria_passo}
# 6. Segunda chamada LLM com tool_result no histórico
# 7. LLM redige a memória em prosa jurídica em cima do retorno
# 8. SSE stream envia: evento "tool_call" + evento "tool_result" + tokens de prosa
# 9. Frontend renderiza memória de cálculo como bloco destacado (não markdown puro)
```

### 3.3 Função determinística (esqueleto)

```python
# src/backend/app/services/execucao_penal/calculator.py

from datetime import date
from typing import Literal
from pydantic import BaseModel

class ResultadoExecucao(BaseModel):
    versao_regra: str  # ex: "art_112_LEP_redacao_lei_13964_19"
    parametros_recebidos: dict
    progressao_fechado_semi: dict  # {data, fracao_aplicada, base_legal, calculo_texto}
    progressao_semi_aberto: dict
    livramento_condicional: dict
    termino_pena: date
    memoria_passo_a_passo: list[str]
    disclaimer: str
    fora_de_escopo: list[str]  # ex: ["remição não considerada"]

def calcular_progressao(
    pena_anos: int, pena_meses: int, pena_dias: int,
    data_inicio: date,
    primario: bool,
    reincidente_especifico_hediondo: bool,
    hediondo: Literal["nao", "sim_sem_morte", "sim_com_morte"],
    detracao_dias: int,
) -> ResultadoExecucao:
    # Aplica art. 112 LEP (Lei 13.964/19):
    #   Comum primário: 16%; reincidente genérico: 20%; reincidente específico: 30%
    #   Hediondo sem morte primário: 40%; reincidente: 60%
    #   Hediondo com morte primário: 50%; reincidente: 70%
    #   Cmd. organização crim/milícia: 60%
    # Aplica art. 83 CP (livramento):
    #   Primário: 1/3; reincidente genérico: 1/2; hediondo: 2/3
    #   Reincidente específico em hediondo: NÃO TEM livramento
    # Aplica art. 42 CP (detração)
    ...
```

---

## 4. User Stories Priorizadas

| ID | Como | Quero | Pra | Prioridade |
|----|------|-------|-----|------------|
| US-1 | Júnior | digitar caso direto no chat e receber memória de cálculo de progressão + livramento + término | poupar 30-60min de pesquisa em planilha/livro e errar menos | **P0** |
| US-2 | Júnior | que o chat me pergunte parâmetros faltantes em vez de chutar | aprender a coletar os dados certos pra próxima vez | **P0** |
| US-3 | Júnior | copiar a memória de cálculo em markdown pro parecer | não retrabalhar formatação | **P0** |
| US-4 | Sócio | revisar a memória conferindo cada fração + base legal | aprovar em 2min ao invés de refazer | **P0** |
| US-5 | Júnior | anexar PDF da sentença e ver o chat extrair parâmetros com confirmação campo-a-campo | acelerar coleta sem perder controle | **P1** |
| US-6 | Júnior | que o chat recuse cálculo se a hipótese for fora do escopo v1, com explicação clara | saber o que ainda preciso fazer no manual | **P0** |
| US-7 | Sócio | ver o histórico de cálculos do caso (versão da regra + parâmetros) | auditar e voltar ao raciocínio meses depois | **P1** |
| US-8 | Sócio | confiar que cálculos antigos não mudam se a lei mudar | manter integridade do parecer arquivado | **P1** |

### Critérios de aceite mensuráveis

| US | Critério | Métrica |
|----|----------|---------|
| US-1 | Memória entregue em ≤30s desde último parâmetro confirmado | tempo médio mensurado em 20 cálculos |
| US-1 | Suite de 30 casos validados por criminalista passa 100% | testes automatizados (CI) |
| US-2 | Sistema nunca chuta parâmetro faltante (pergunta 100% das vezes) | revisão manual de 20 conversas |
| US-3 | Memória renderiza em markdown válido, copy-paste no Word/Google Docs preserva estrutura | teste manual |
| US-4 | Sócio consegue validar 90% dos cálculos sem refazer | survey com 1 sócio piloto pós-20 cálculos |
| US-6 | Recusa fora-de-escopo nunca produz número, apenas explicação | 100% nos testes de hipóteses fora |

---

## 5. Mudanças Necessárias (técnico)

### Backend

| Arquivo | Mudança |
|---------|---------|
| `src/backend/app/services/execucao_penal/__init__.py` | **NOVO**. Pacote do módulo. |
| `src/backend/app/services/execucao_penal/calculator.py` | **NOVO**. Função pura `calcular_progressao(...)` + classes pydantic de resultado. Toda a lógica de Lei 13.964/19, art. 112 LEP, art. 83 CP, art. 42 CP. Versionada (`versao_regra: str`). |
| `src/backend/app/services/execucao_penal/rules.py` | **NOVO**. Tabela de frações como dados (`{"hediondo_sem_morte_primario": "40%", "artigo": "art. 112, V, LEP", "redacao": "Lei 13.964/19"}`). Facilita mudar quando lei mudar. |
| `src/backend/app/services/execucao_penal/tests/test_calculator.py` | **NOVO**. Suite de 30+ casos com gabarito de criminalista. Cobre: hediondo sim/não/com-morte, reincidência primário/genérico/específico, com/sem detração, e casos fora de escopo (recusa). |
| `src/backend/app/services/llm.py` | **EDITAR**. Adicionar suporte a `tools` na chamada OpenAI (e Ollama com função emulada, ou marcar Ollama como "não suporta tool — feature requer modo cloud"). Adicionar loop tool-call → execute → tool-result → finalize. |
| `src/backend/app/services/rag.py:12` (SYSTEM_PROMPT) | **EDITAR**. Adicionar instrução: "Quando o usuário pedir cálculo de progressão de regime, livramento condicional, ou término de pena, USE a tool `calcular_progressao_pena`. Não tente calcular manualmente. Antes de chamar, confirme os 8 parâmetros com o usuário." |
| `src/backend/app/services/rag.py:87` (`process_query`) | **EDITAR**. Detectar tool_call no retorno do LLM, executar `calcular_progressao`, reentrar no LLM com resultado. |
| `src/backend/app/services/rag.py:173` (`process_query_stream`) | **EDITAR**. Mesmo, mas com streaming: SSE precisa de novos eventos `tool_call_started`, `tool_call_finished`, `tool_result` (estrutura, não só texto). |
| `src/backend/app/schemas/chat.py:32` (`ChatMessageResponse`) | **EDITAR**. Adicionar campo opcional `tool_results: list[ToolResult] | None`. Schema `ToolResult` novo: `tool_name`, `payload: dict` (a memória de cálculo estruturada). |
| `src/backend/app/models/database.py:104` (`Message`) | **EDITAR**. Adicionar coluna `tool_results: JSON | None`. Migração SQLite (Alembic ou migration manual). |
| `src/backend/app/routes/chat.py` | **MENOR**. Garantir que `tool_results` é serializado no response do `/api/chat/message`. |

### Frontend

| Arquivo | Mudança |
|---------|---------|
| `src/frontend/src/components/chat/calculo-pena-block.tsx` | **NOVO**. Componente que recebe a estrutura `ResultadoExecucao` e renderiza memória de cálculo como bloco visual destacado: header "Memória de Cálculo", parâmetros num card, cada etapa (progressão, livramento, término) num accordion, base legal em badges, disclaimer em rodapé visualmente diferenciado. Botão "Copiar como markdown". |
| `src/frontend/src/components/chat/message-bubble.tsx:26` | **EDITAR**. Detectar `tool_results` na mensagem do assistant. Se houver, renderizar `<CalculoPenaBlock />` ANTES do conteúdo markdown. |
| `src/frontend/src/hooks/use-chat.ts:111` (`sendMessage`) | **EDITAR**. Estender consumer SSE pra lidar com novos eventos: `tool_call_started` (mostra "Calculando..."), `tool_result` (recebe estrutura, guarda no estado da msg). |
| `src/frontend/src/hooks/use-event-source.ts` | **EDITAR**. Adicionar suporte aos novos tipos de evento. |
| `src/frontend/src/components/chat/chat-input.tsx:130` | **EDITAR** (US-5, P1). Conectar botão de upload, integrar com `/api/documents/upload` + passar `document_id` no `ChatMessageRequest`. |

### Infraestrutura

| Arquivo | Mudança |
|---------|---------|
| `.env.example` / `.env.production` | Documentar que tool use requer `LLM_MODE=cloud` (Ollama precisa de modelo com function calling — `qwen2.5-coder` suporta, mas v1 fica em OpenAI). |
| `docs/architecture/execucao-penal-calculator.md` | **NOVO**. Doc técnico do módulo: regras codificadas, links pra base legal, processo de atualização quando lei mudar. |

---

## 6. Edge Cases

| Caso | Tratamento |
|------|-----------|
| Júnior pede cálculo sem informar nenhum parâmetro | Chat lista os 8 parâmetros necessários, pede um por vez na ordem (pena → início → primário → hediondo → ...). Não pula etapas. |
| Júnior pula reincidência específica num caso hediondo | Chat força pergunta: "Em crime hediondo, reincidência específica veda livramento condicional (art. 83, V, CP). Você confirma que é primário, ou tem reincidência?" Não chuta. |
| PDF da sentença extraído tem pena ambígua (ex: sentença diz 8 anos, mas acórdão reduziu pra 6) | Chat mostra ambas extrações com peça-fonte: "Identifiquei 8 anos na sentença (fl. 12) e 6 anos no acórdão (fl. 45). Qual usar?" Júnior decide. |
| Parâmetro confirmado fica claramente errado (ex: pena de 50 anos pra furto simples) | Sistema não bloqueia, mas calcula com aviso: "Pena de 50 anos é incomum pra art. 155. Confirma?" Apenas alerta, não impede. |
| Caso de concurso de crimes (pena unificada) | Chat detecta menção ("crime continuado", "concurso material") e responde: "v1 não cobre concurso de crimes. Calcule a pena unificada primeiro e me informe o valor final." Não tenta. |
| Caso pedindo remição | Chat responde: "v1 não cobre remição. Calcule o cálculo base sem remição e ajuste manualmente." |
| Caso pedindo cálculo de falta grave (interrupção) | Mesma resposta: fora de escopo, recusa explícita. |
| Lei muda (ex: nova lei altera fração de hediondo) | Função antiga continua existindo com versão de regra antiga. Nova versão da função entra como v2. Cálculos passados não mudam. Alerta na UI: "Última atualização legal: [data]." |
| LLM tenta calcular sem chamar a tool (alucinação) | System prompt instrui explicitamente. Se acontecer, monitora via teste E2E com prompts de cálculo: validação automática confere se `tool_results` foi populado. |
| Modo Ollama selecionado e modelo não suporta tools | Backend detecta no startup e marca feature como indisponível no modo local. Frontend mostra: "Cálculo de execução penal requer modo cloud na configuração atual." |
| Detração maior que pena total | Função retorna erro estruturado: "Detração ({X} dias) excede pena total ({Y} dias). Réu já cumpriu/está pra soltura." Chat traduz isso pra prosa. |
| Júnior pede cálculo de progressão pra crime não-hediondo de pena baixa (ex: 3 meses) | Calcula normalmente, mas memória inclui nota: "Pena ≤ 4 anos: cumprimento inicial em regime aberto (art. 33, §2º, 'c', CP). Progressão pode não se aplicar." |

---

## 7. MVP vs v2

### MVP (release inicial)

- Função determinística cobre: progressão fechado→semi→aberto + livramento + término + detração simples.
- Entrada via diálogo no chat (caminho **manual**, US-1, US-2).
- Memória de cálculo renderizada como bloco destacado, copiável.
- Recusa explícita fora-de-escopo (US-6).
- Suite de 30+ casos validados.
- Versionamento da regra (US-8 implícito — cálculo guarda versão usada).
- Apenas modo cloud (OpenAI tool use).

### v2 (próximas iterações, em ordem de prioridade)

1. **Extração assistida de PDF** (US-5). Upload no chat → extração com confirmação campo-a-campo → cita peça-fonte e página. Reaproveita rota de upload existente.
2. **Histórico de cálculos do caso** (US-7). Persistência estruturada por `conversation_id`, query "mostra cálculos passados desse réu", incluindo versão de regra aplicada.
3. **Cobertura ampliada**: remição (trabalho/estudo), falta grave (Súm. 534 vs 535 STJ).
4. **Concurso de crimes**: material, formal, continuidade — pena unificada calculada pelo sistema.
5. **Modo local (Ollama)**: avaliar modelo com function calling decente (Qwen 2.5, Llama 3.1).

### Out v3+ (não comprometido)
- Classificação automática hediondo/equiparado a partir do artigo. Risco alto, valor incremental baixo se confirmação manual já funciona.
- Consulta a PJe/eproc/esaj. Integração caso-a-caso, fora do core do produto.
- Cálculo de prescrição. Outro domínio inteiro.

---

## 8. Plano de Validação

### Precisão da função (técnica, contínua)

- Suite de testes automatizados com **30-50 casos** validados por criminalista (ideal: sócio do escritório piloto + 1 advogado externo de confiança).
- CI roda em cada commit. Falha em 1 caso = bloqueia merge.
- Casos cobrem: cada nível de hediondo × cada nível de reincidência × com/sem detração × pena baixa/média/alta. Mínimo ~24 combinações + casos extremos (detração total, pena 1 dia, etc).

### Tempo do júnior (produto, manual)

- Métrica: minutos do "pedi cálculo" até "tenho memória pronta pra revisão do sócio".
- Baseline: cronometrar 5 cálculos hoje, antes da feature, com júnior real do piloto (planilha + livro).
- Pós-feature: cronometrar 10 cálculos. Meta: **redução ≥50%** no tempo médio.

### Tempo de revisão do sócio (produto, manual)

- Métrica: minutos que o sócio leva pra aprovar ou rejeitar a memória.
- Baseline: cronometrar 5 revisões hoje (sócio refazendo do zero).
- Pós-feature: cronometrar 10. Meta: **revisão ≤3min em 80% dos casos**.

### Aprendizado do júnior (produto, qualitativo)

- Não vai dar pra medir hard. Proxy: sócio responde survey curto pós-20 cálculos:
  - "O júnior tá errando menos os mesmos pontos?" (sim/parcial/não)
  - "O júnior tá conferindo a base legal antes de aprovar?" (sim/parcial/não)
- Se resposta for "não" pra ambos, a memória didática falhou e vira tabela seca — feature precisa redesign.

### Risco de uso indevido

- Logar todos os cálculos: parâmetros + versão da regra + timestamp + user. Auditoria depois.
- Disclaimer aparece em 100% das respostas. Validar com teste E2E.

---

## 9. Riscos de Produto + Mitigação

| Risco | Probabilidade | Impacto | Mitigação |
|-------|--------------|---------|-----------|
| Função retorna número errado em hipótese coberta | Baixa (se suite passa) | Alto — cliente toma decisão errada, escritório responde | Suite de testes com gabarito criminalista; versionamento da regra |
| LLM alucina fração ignorando a tool | Baixa-média | Alto | System prompt explícito; teste E2E que valida `tool_results` populado |
| Extração de PDF entrega parâmetro errado e júnior confirma sem ler | Média | Alto | Confirmação campo-a-campo + peça-fonte com número de página + força clicar "confirmo" em cada campo, não em bloco |
| Júnior vira copiador, sócio continua revisando do zero | Média | Médio — feature vira gadget | Survey trimestral com sócio piloto; memória redesign se aprendizado for zero |
| Lei muda e ninguém atualiza | Alta no horizonte de 3 anos | Alto | Versionamento + alerta visível "última atualização legal: [data]" + check trimestral nos changelogs do CP/LEP |
| Sócio piloto desconfia e não usa | Média | Alto pra adoção | Sócio piloto é coautor da suite de testes (gabarito vem dele); ele é o validador, não o cliente |
| Escopo v1 é restrito demais (remição/concurso são comuns) | Alta | Médio — limita uso | v1 entrega disclaimer claro do que faz/não faz; pipeline pra v2 já tem remição e concurso priorizados |
| Sistema modo cloud only afasta clientes on-premise puristas | Baixa pra v1 (piloto é OpenAI) | Médio futuro | v2 inclui suporte Ollama com modelo de function calling decente |

---

## 10. Fora de Escopo (intencionalmente)

- ❌ Remição de pena (trabalho/estudo) — v2
- ❌ Falta grave reiniciando progressão (Súm. 534 STJ) — v2
- ❌ Concurso de crimes (material/formal/continuidade) — v2
- ❌ Prescrição da pretensão executória — possivelmente v3
- ❌ Classificação automática hediondo/equiparado a partir do artigo — alto risco, baixo valor incremental
- ❌ Integração com tribunais externos (PJe, eproc, esaj, DataJud) — possivelmente nunca
- ❌ Cálculo de pena cumprida em outro processo (unificação) — v2
- ❌ Pedido de informações em massa (batch de N cálculos via API) — fora do escopo conversacional
- ❌ Geração automática de petição de progressão — outra feature

---

## 11. Decisões Tomadas (2026-05-14)

### D1. Validador da suite de gabarito = sócio real do piloto

Lincoln libera acesso ao acervuz.ia em **2026-05-15** pra um sócio criminalista parceiro. Ele será o coautor da suite de 30+ casos. Sem isso, função fica em prototipagem; com isso, vira releaseable.

**Implicação:** suite de gabarito é montada **em paralelo** ao dev. Não pode bloquear código, mas trava o release.

### D2. Upload de PDF na hora — FORA do MVP

Razão (do usuário): "o sócio vai estar falando de processos que **já estão na plataforma**." Acervo já indexado, RAG já busca peças.

**Implicação importante:** isso **promove o caminho (a) — extração assistida via RAG do acervo — pra dentro do MVP**, porque é o que o sócio vai usar. Não é mais "v2 opcional", é caminho principal do piloto. O caminho (c) manual continua como fallback. (b) upload na hora é o único que fica fora.

### D3. Provider = OpenAI (cloud, tool use nativo)

Lincoln confirmou: GPT atual (gpt-4o-mini, modo cloud) é o LLM da feature. Ollama fica fora do MVP. Comunicação clara na config: "função de cálculo requer modo cloud."

---

## 12. Ajustes no Escopo após decisões

A seção 7 (MVP vs v2) muda assim:

### MVP (release inicial) — atualizado
- Função determinística cobre: progressão fechado→semi→aberto + livramento + término + detração simples.
- **Caminho (a): extração assistida via RAG no acervo já indexado** (NOVO no MVP — antes era v2). LLM busca peças do caso no acervo, extrai parâmetros, **confirma campo-a-campo com peça-fonte e página**. Reaproveita pipeline RAG existente.
- **Caminho (c): manual** — fallback universal.
- Memória de cálculo renderizada como bloco destacado, copiável.
- Recusa explícita fora-de-escopo.
- Suite de 30+ casos validados pelo sócio piloto (mandatório pra release).
- Versionamento da regra.
- Apenas modo cloud (OpenAI tool use).

### v2 (próximas iterações)
1. **Upload de PDF na hora** (saiu do MVP). Pra casos que ainda não estão no acervo.
2. Histórico de cálculos por caso.
3. Cobertura ampliada: remição, falta grave, concurso de crimes.
4. Modo local (Ollama).

---

## 13. Pergunta NOVA que essas decisões criaram

### Q1 (nova). Como o sócio vai "referenciar o caso" no chat?

Se o caminho principal do MVP é extrair parâmetros do acervo, o sócio precisa **identificar o caso** pro sistema. Três jeitos:

- **(a) Por nome de pessoa**: "calcula progressão do José da Silva". Chat busca peças cujo réu é José da Silva. Risco: nomes ambíguos (vários Josés), depende de o nome estar bem extraído na ingestão.
- **(b) Por número de processo**: "calcula progressão do processo 0001234-56.2024.8.26.0506". Determinístico, mas exige o sócio decorar/copiar número. Risco: nem todos os PDFs têm o número padronizado.
- **(c) Por seleção explícita**: sócio escolhe o caso de uma lista (UI: dropdown ou autocomplete) antes de pedir o cálculo. Mais clique, mas zero ambiguidade.

**Recomendação:** **(a) + (b) suportados, com (c) como fallback se ambíguo.** O LLM lida com isso naturalmente — recebe a mensagem, busca, e se achar múltiplos casos, pergunta "encontrei 3 processos com José da Silva: [lista]. Qual?". Determinístico onde dá pra ser, conversacional onde precisa.

Mas isso depende de **como o seu acervo de demo (Almeida & Prado) está hoje** — peças têm metadado de réu/processo? Se não, a busca por nome/número vai falhar e só sobra (c) ou caminho manual.

**Preciso checar**: como está o acervo seedado hoje (memória aponta `project_demo_acervo`), e se as peças têm metadado de réu + processo + tipo. Se não tiver, **isso vira pré-requisito de ingestão** antes da feature funcionar.

---

**Próximos passos atualizados:**
1. Lincoln libera acesso pro sócio amanhã (2026-05-15), pede pra começar a juntar os 30 casos validados (parâmetros de entrada + saída esperada).
2. Lincoln (eu) checo como o acervo Almeida & Prado está metadados (resposta à Q1 nova).
3. Implementação em paralelo: função pura + testes (semana 1), tool use no LLM (semana 2), extração via RAG + UI (semana 3), polish + integração com suite (semana 4). **3-4 semanas pra MVP.**
4. Sócio piloto valida (a) precisão dos cálculos e (b) UX da extração assistida em ciclo de feedback contínuo.
