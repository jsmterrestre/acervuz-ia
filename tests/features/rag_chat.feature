# language: pt
# encoding: utf-8

@rag @chat
Feature: Chat RAG - Perguntas e Respostas com Citacoes
  Como advogada do escritorio
  Quero fazer perguntas sobre o acervo documental em linguagem natural
  Para receber respostas precisas com citacoes verificaveis

  Background:
    Given o sistema Acervus.ai esta em execucao
    And o usuario "camila@escritorio.com" esta autenticado com role "lawyer"
    And os seguintes documentos estao indexados no acervo:
      | filename                        | client_name  | case_number     | doc_type  | pages |
      | contrato_locacao_empresaX.pdf   | Empresa X    | 0001234-56.2024 | contrato  | 15    |
      | peticao_revisao_empresaX.pdf    | Empresa X    | 0001234-56.2024 | peticao   | 8     |
      | parecer_reajuste_2024.pdf       | Empresa Y    | 0005678-90.2024 | parecer   | 5     |
      | sentenca_contrato_2023.pdf      | Empresa Z    |                 | sentenca  | 12    |

  # --- Pergunta com contexto suficiente ---

  @critical @smoke
  Scenario: Pergunta com contexto suficiente retorna resposta com citacoes
    When o usuario envia a mensagem "Qual a clausula de reajuste no contrato da Empresa X?"
    Then o status da resposta deve ser 200
    And a resposta deve conter o campo "response" nao vazio
    And a resposta deve conter "has_sufficient_context" igual a true
    And a resposta deve conter ao menos 1 source em "sources"
    And cada source deve conter os campos:
      | campo           |
      | document_id     |
      | document_name   |
      | snippet         |
      | relevance_score |
    And o "relevance_score" de cada source deve ser >= 0.3
    And a resposta deve conter "conversation_id" nao nulo
    And a resposta deve conter "message_id" nao nulo

  # --- Pergunta sem contexto (anti-alucinacao) ---

  @critical
  Scenario: Pergunta sem contexto no acervo retorna recusa
    When o usuario envia a mensagem "Qual a cotacao do dolar hoje?"
    Then a resposta deve conter "has_sufficient_context" igual a false
    And o campo "response" deve conter "Nao encontrei informacoes suficientes no acervo"
    And a lista "sources" deve estar vazia

  # --- Modos de resposta ---

  @critical
  Scenario: Modo Q&A - resposta direta com citacoes
    When o usuario envia a mensagem "Qual o prazo do contrato da Empresa X?" com mode "qa"
    Then a resposta deve conter o campo "mode" igual a "qa"
    And a resposta deve incluir citacoes inline no formato [Fonte: documento, p. X]

  Scenario: Modo Summary - resumo de documentos relevantes
    When o usuario envia a mensagem "Resuma o contrato da Empresa X" com mode "summary"
    Then a resposta deve conter o campo "mode" igual a "summary"
    And a resposta deve ser um resumo estruturado com citacoes de cada ponto

  Scenario: Modo Draft - minuta baseada nos documentos
    When o usuario envia a mensagem "Elabore uma minuta de peticao de revisao contratual" com mode "draft"
    Then a resposta deve conter o campo "mode" igual a "draft"
    And a resposta deve seguir o padrao de documentos similares do acervo

  Scenario: Modo Checklist - lista de verificacao
    When o usuario envia a mensagem "Checklist para diligencia de compra de imovel" com mode "checklist"
    Then a resposta deve conter o campo "mode" igual a "checklist"
    And a resposta deve ser uma lista de itens com citacao de fonte para cada um

  # --- Filtros por metadados ---

  @high
  Scenario: Filtro por cliente restringe o escopo da busca
    When o usuario envia a mensagem "Quais contratos existem?" com filtros:
      | client_name |
      | Empresa X   |
    Then todos os sources retornados devem ter metadata.client_name igual a "Empresa X"
    And nenhum source deve referenciar documentos de "Empresa Y" ou "Empresa Z"

  Scenario: Filtro por tipo de documento
    When o usuario envia a mensagem "Quais peticoes existem?" com filtros:
      | doc_type |
      | peticao  |
    Then todos os sources retornados devem referenciar documentos do tipo "peticao"

  Scenario: Filtro por numero de processo
    When o usuario envia a mensagem "O que temos sobre este caso?" com filtros:
      | case_number     |
      | 0001234-56.2024 |
    Then todos os sources retornados devem ser do caso "0001234-56.2024"

  # --- Streaming (SSE) ---

  @critical
  Scenario: Resposta via streaming SSE
    When o usuario envia a mensagem "Qual a clausula de reajuste?" via endpoint "/api/chat/message/stream"
    Then a resposta deve ser do tipo "text/event-stream"
    And o primeiro evento deve ser do tipo "sources" contendo lista de citacoes
    And os eventos seguintes devem ser do tipo "content" com chunks de texto
    And o ultimo evento deve ser do tipo "done" contendo "conversation_id"
    And o evento final deve ser "data: [DONE]"

  Scenario: Streaming sem contexto suficiente
    When o usuario envia a mensagem "Cotacao do dolar" via endpoint de streaming
    Then o evento "sources" deve conter uma lista vazia
    And o evento "content" deve conter a mensagem de recusa anti-alucinacao

  # --- Conversas ---

  @critical
  Scenario: Nova conversa e criada automaticamente
    When o usuario envia a mensagem "Qual o prazo do contrato?" sem conversation_id
    Then uma nova conversa deve ser criada
    And o titulo da conversa deve ser derivado da pergunta
    And a resposta deve conter "conversation_id" da nova conversa

  Scenario: Mensagem adicionada a conversa existente
    Given existe uma conversa com id 1 pertencente ao usuario
    When o usuario envia a mensagem "E o valor do aluguel?" com conversation_id 1
    Then a mensagem deve ser adicionada a conversa 1
    And a conversa deve conter a mensagem do usuario e a resposta do assistente

  Scenario: Listar conversas do usuario
    Given o usuario possui 3 conversas anteriores
    When o usuario envia uma requisicao GET para "/api/chat/conversations"
    Then a resposta deve conter uma lista com 3 conversas
    And as conversas devem estar ordenadas pela mais recente primeiro
    And cada conversa deve conter "id", "title", "created_at", "updated_at"

  Scenario: Carregar historico de uma conversa
    Given existe uma conversa com id 1 contendo 4 mensagens
    When o usuario envia uma requisicao GET para "/api/chat/conversations/1"
    Then a resposta deve conter 4 mensagens ordenadas cronologicamente
    And mensagens do assistente devem conter o campo "sources" quando aplicavel

  Scenario: Acessar conversa de outro usuario retorna 404
    Given existe uma conversa com id 5 pertencente a outro usuario
    When o usuario envia uma requisicao GET para "/api/chat/conversations/5"
    Then o status da resposta deve ser 404
    And a resposta deve conter "Conversa nao encontrada"

  Scenario: Acessar conversa inexistente retorna 404
    When o usuario envia uma requisicao GET para "/api/chat/conversations/9999"
    Then o status da resposta deve ser 404

  # --- Fallback quando LLM esta indisponivel ---

  @high
  Scenario: LLM indisponivel - fallback com trechos relevantes
    Given o servico LLM (Ollama/OpenAI) esta indisponivel
    And existem documentos relevantes para a pergunta no acervo
    When o usuario envia a mensagem "Qual a clausula de reajuste?"
    Then a resposta deve conter os trechos relevantes do acervo diretamente
    And a resposta deve indicar que o LLM esta indisponivel
    And a lista "sources" deve conter as citacoes normalmente

  # --- Mensagem vazia ---

  Scenario: Mensagem vazia e rejeitada
    When o usuario envia uma mensagem com corpo vazio
    Then o status da resposta deve ser 422
