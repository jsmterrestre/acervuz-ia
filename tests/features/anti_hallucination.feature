# language: pt
# encoding: utf-8

@anti-hallucination @critical
Feature: Politica Anti-Alucinacao
  Como advogada que assina pecas juridicas
  Quero ter certeza absoluta de que o sistema NUNCA inventa informacoes
  Para que eu possa confiar nas respostas e usa-las com seguranca profissional

  Background:
    Given o sistema Acervus.ai esta em execucao
    And o usuario "camila@escritorio.com" esta autenticado com role "lawyer"

  # --- Recusa quando nao ha contexto ---

  @critical
  Scenario: Sistema recusa responder quando nao ha documentos relevantes
    Given o acervo NAO contem documentos sobre "criptomoedas"
    When o usuario pergunta "Qual a regulamentacao de criptomoedas no Brasil?"
    Then a resposta deve conter "has_sufficient_context" igual a false
    And o campo "response" deve conter "Nao encontrei informacoes suficientes no acervo"
    And a resposta NAO deve conter informacoes sobre regulamentacao de criptomoedas
    And a lista "sources" deve estar vazia

  @critical
  Scenario: Sistema recusa para perguntas de conhecimento geral
    When o usuario pergunta "Quem e o presidente do Brasil?"
    Then a resposta deve conter "has_sufficient_context" igual a false
    And a resposta NAO deve conter o nome de qualquer presidente

  @critical
  Scenario: Sistema recusa para perguntas sobre temas nao cobertos pelo acervo
    When o usuario pergunta "Qual a receita de bolo de chocolate?"
    Then a resposta deve conter "has_sufficient_context" igual a false

  # --- Threshold de relevancia ---

  @critical
  Scenario: Resultados abaixo do threshold de relevancia sao descartados
    Given o threshold de relevancia configurado e 0.3
    And a busca retorna resultados com scores [0.1, 0.15, 0.2]
    When o pipeline RAG processa esses resultados
    Then todos os resultados devem ser descartados (score < 0.3)
    And a resposta deve ser de recusa por contexto insuficiente

  @critical
  Scenario: Minimo de resultados relevantes respeitado
    Given o MIN_RELEVANT_RESULTS e 1
    And a busca retorna 0 resultados acima do threshold
    When o pipeline RAG processa esses resultados
    Then a resposta deve ser de recusa por contexto insuficiente

  # --- Citacoes obrigatorias ---

  @critical
  Scenario: Toda resposta com contexto suficiente inclui citacoes
    Given existem documentos relevantes no acervo sobre "contratos de locacao"
    When o usuario pergunta "Quais sao os prazos dos contratos de locacao?"
    And a resposta contem "has_sufficient_context" igual a true
    Then a lista "sources" NAO deve estar vazia
    And cada source deve ter "document_id" valido
    And cada source deve ter "document_name" nao vazio
    And cada source deve ter "relevance_score" >= 0.3

  @critical
  Scenario: Citacoes referenciam documentos reais do acervo
    Given existem documentos indexados no acervo
    When o usuario faz uma pergunta e recebe resposta com sources
    Then cada "document_id" nos sources deve corresponder a um documento real no banco
    And cada "document_name" deve corresponder ao filename do documento real
    And os "snippet" devem ser trechos reais dos documentos (nao fabricados)

  # --- System Prompt anti-alucinacao ---

  @critical
  Scenario: System prompt instrui LLM a nunca inventar informacoes
    When o pipeline RAG monta o prompt para o LLM
    Then o system prompt deve conter a instrucao "NUNCA invente informacoes"
    And o system prompt deve conter a instrucao "Responda APENAS com base nos trechos fornecidos"
    And o system prompt deve conter a instrucao de citar fontes com formato [Fonte: nome, p. X]
    And o system prompt deve conter instrucao de recusa quando contexto e insuficiente

  # --- Contexto fornecido ao LLM ---

  @critical
  Scenario: LLM recebe apenas documentos do acervo como contexto
    When o pipeline RAG processa uma pergunta
    Then o prompt enviado ao LLM deve conter a secao "CONTEXTO DO ACERVO"
    And o contexto deve conter apenas trechos de documentos reais indexados
    And cada trecho no contexto deve ter referencia [Fonte N: nome_documento]

  Scenario: LLM nao recebe contexto quando nao ha resultados relevantes
    Given a busca nao retorna resultados relevantes
    When o pipeline RAG processa a pergunta
    Then o LLM NAO deve ser chamado
    And a resposta de recusa deve ser retornada diretamente

  # --- Modos de operacao mantendo anti-alucinacao ---

  @high
  Scenario Outline: Anti-alucinacao aplicada em todos os modos
    Given NAO existem documentos relevantes para a pergunta
    When o usuario pergunta "Teste sem contexto" no modo "<modo>"
    Then a resposta deve conter "has_sufficient_context" igual a false
    And a resposta NAO deve conter informacoes inventadas

    Examples:
      | modo      |
      | qa        |
      | summary   |
      | draft     |
      | checklist |

  # --- Fallback mantendo anti-alucinacao ---

  @high
  Scenario: Fallback quando LLM falha nao inventa informacoes
    Given o servico LLM esta indisponivel
    And existem documentos relevantes para a pergunta no acervo
    When o usuario faz uma pergunta
    Then a resposta deve conter apenas trechos reais dos documentos
    And a resposta deve indicar "LLM indisponivel"
    And as citacoes devem ser trechos literais dos documentos indexados

  # --- Filtragem de resultados ---

  @high
  Scenario: Apenas resultados acima do threshold sao usados como contexto
    Given a busca retorna resultados com scores [0.8, 0.5, 0.2, 0.1]
    And o threshold e 0.3
    When o pipeline RAG formata o contexto
    Then apenas os resultados com scores 0.8 e 0.5 devem ser incluidos no contexto
    And os resultados com scores 0.2 e 0.1 devem ser descartados
