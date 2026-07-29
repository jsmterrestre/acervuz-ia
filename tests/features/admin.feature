# language: pt
# encoding: utf-8

@admin
Feature: Painel Administrativo
  Como administrador do sistema
  Quero gerenciar usuarios, visualizar logs de auditoria e monitorar o status
  Para manter o sistema operacional e seguro

  Background:
    Given o sistema Acervus.ai esta em execucao
    And o usuario "admin@acervus.local" esta autenticado com role "admin"

  # --- Gestao de usuarios ---

  @critical @smoke
  Scenario: Listar todos os usuarios
    Given existem 5 usuarios cadastrados no sistema
    When o administrador envia uma requisicao GET para "/api/admin/users"
    Then o status da resposta deve ser 200
    And a resposta deve conter "users" como lista
    And a resposta deve conter "total" igual a 5
    And cada usuario deve conter os campos:
      | campo |
      | id    |
      | name  |
      | email |
      | role  |
    And nenhum usuario deve expor o campo "password_hash"

  Scenario: Listar usuarios com paginacao
    Given existem 25 usuarios cadastrados no sistema
    When o administrador envia uma requisicao GET para "/api/admin/users?page=2&per_page=10"
    Then a resposta deve conter no maximo 10 usuarios
    And o campo "total" deve ser 25

  # --- Controle de acesso ao admin ---

  @critical
  Scenario: Advogado nao acessa lista de usuarios
    Given o usuario "camila@escritorio.com" esta autenticado com role "lawyer"
    When o usuario envia uma requisicao GET para "/api/admin/users"
    Then o status da resposta deve ser 403
    And a resposta deve conter "Acesso restrito a administradores"

  @critical
  Scenario: Paralegal nao acessa logs de auditoria
    Given o usuario "ana@escritorio.com" esta autenticado com role "paralegal"
    When o usuario envia uma requisicao GET para "/api/admin/audit"
    Then o status da resposta deve ser 403

  Scenario: Paralegal nao acessa status do sistema
    Given o usuario "ana@escritorio.com" esta autenticado com role "paralegal"
    When o usuario envia uma requisicao GET para "/api/admin/status"
    Then o status da resposta deve ser 403

  # --- Logs de auditoria ---

  @high
  Scenario: Listar logs de auditoria
    Given existem registros de auditoria no sistema
    When o administrador envia uma requisicao GET para "/api/admin/audit"
    Then o status da resposta deve ser 200
    And a resposta deve conter "logs" como lista
    And cada log deve conter os campos:
      | campo      |
      | id         |
      | user_id    |
      | action     |
      | details    |
      | created_at |
    And os logs devem estar ordenados do mais recente para o mais antigo

  Scenario: Filtrar logs por usuario
    Given existem logs de auditoria de multiplos usuarios
    When o administrador filtra logs por user_id 2
    Then todos os logs retornados devem ser do user_id 2

  Scenario: Filtrar logs por tipo de acao
    When o administrador filtra logs por action "document_upload"
    Then todos os logs retornados devem ter action "document_upload"

  Scenario: Logs de auditoria com paginacao
    Given existem 100 registros de auditoria
    When o administrador envia uma requisicao GET para "/api/admin/audit?page=1&per_page=50"
    Then a resposta deve conter no maximo 50 logs
    And o campo "total" deve ser 100

  # --- Status do sistema ---

  @critical
  Scenario: Visualizar status do sistema
    When o administrador envia uma requisicao GET para "/api/admin/status"
    Then o status da resposta deve ser 200
    And a resposta deve conter os campos:
      | campo                |
      | status               |
      | opensearch_connected |
      | llm_available        |
      | total_documents      |
      | indexed_documents    |
      | pending_documents    |
      | storage_used_mb      |
      | last_indexing_at     |

  Scenario: Status saudavel quando todos os servicos estao ativos
    Given o OpenSearch esta conectado
    And o LLM esta disponivel
    When o administrador verifica o status do sistema
    Then o campo "status" deve ser "healthy"
    And "opensearch_connected" deve ser true
    And "llm_available" deve ser true

  Scenario: Status degradado quando LLM esta indisponivel
    Given o OpenSearch esta conectado
    And o LLM esta indisponivel
    When o administrador verifica o status do sistema
    Then o campo "status" deve ser "degraded"
    And "opensearch_connected" deve ser true
    And "llm_available" deve ser false

  Scenario: Status degradado quando OpenSearch esta indisponivel
    Given o OpenSearch esta desconectado
    And o LLM esta disponivel
    When o administrador verifica o status do sistema
    Then o campo "status" deve ser "degraded"
    And "opensearch_connected" deve ser false

  # --- Health check publico ---

  Scenario: Health check nao requer autenticacao
    Given o usuario nao esta autenticado
    When o usuario envia uma requisicao GET para "/api/health"
    Then o status da resposta deve ser 200
    And a resposta deve conter "status" igual a "healthy"
    And a resposta deve conter "service" igual a "acervus-api"
