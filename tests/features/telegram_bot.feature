# language: pt
# encoding: utf-8

@telegram @bot
Feature: Bot Telegram
  Como advogado em trânsito
  Quero consultar o acervo via Telegram pelo celular
  Para fazer pesquisas rapidas sem precisar abrir o computador

  Background:
    Given o bot Telegram do Acervus.ai esta em execucao
    And a API do Acervus.ai esta acessivel pelo bot

  # --- Comando /start ---

  @critical @smoke
  Scenario: Comando /start exibe mensagem de boas-vindas
    When o usuario envia o comando "/start"
    Then o bot deve responder com a mensagem de boas-vindas
    And a mensagem deve conter instrucoes de uso
    And a mensagem deve listar os comandos disponiveis:
      | comando  |
      | /login   |
      | /resumo  |
      | /help    |

  # --- Comando /help ---

  Scenario: Comando /help exibe ajuda completa
    When o usuario envia o comando "/help"
    Then o bot deve responder com instrucoes de como usar o sistema
    And a mensagem deve incluir os comandos /login, /resumo, /status

  # --- Autenticacao via /login ---

  @critical
  Scenario: Login com credenciais validas
    When o usuario envia "/login camila@escritorio.com Camila123!"
    Then o bot deve responder "Login realizado com sucesso!"
    And a mensagem com credenciais deve ser deletada por seguranca
    And o token de sessao deve ser armazenado para o usuario do Telegram

  @critical
  Scenario: Login com credenciais invalidas
    When o usuario envia "/login camila@escritorio.com SenhaErrada"
    Then o bot deve responder "Email ou senha incorretos."

  Scenario: Login sem argumentos suficientes
    When o usuario envia "/login"
    Then o bot deve responder "Uso: /login <email> <senha>"

  Scenario: Login com apenas email (sem senha)
    When o usuario envia "/login camila@escritorio.com"
    Then o bot deve responder "Uso: /login <email> <senha>"

  # --- Usuario nao autorizado ---

  @critical
  Scenario: Usuario nao autorizado tenta login (ALLOWED_USERS configurado)
    Given a variavel TELEGRAM_ALLOWED_USERS esta configurada com ids especificos
    And o usuario Telegram nao esta na lista de permitidos
    When o usuario envia "/login camila@escritorio.com Camila123!"
    Then o bot deve responder "Acesso nao autorizado."

  # --- Perguntas ao acervo ---

  @critical
  Scenario: Pergunta ao acervo apos login
    Given o usuario esta autenticado no bot
    When o usuario envia "Qual a clausula de reajuste no contrato da Empresa X?"
    Then o bot deve mostrar indicador de "digitando"
    And o bot deve responder com a resposta da API
    And a resposta deve incluir fontes formatadas:
      """
      Fontes:
        - contrato_locacao_empresaX.pdf, p. 12
      """

  Scenario: Pergunta sem login
    Given o usuario NAO esta autenticado no bot
    When o usuario envia "Qual o prazo do contrato?"
    Then o bot deve responder "Faca login primeiro: /login <email> <senha>"

  Scenario: Sessao expirada durante pergunta
    Given o usuario esta autenticado no bot com token expirado
    When o usuario envia uma pergunta
    Then o bot deve responder "Sessao expirada. Faca /login novamente."
    And a sessao expirada deve ser removida

  @high
  Scenario: Resposta longa truncada no limite do Telegram
    Given o usuario esta autenticado no bot
    And a resposta da API contem mais de 4000 caracteres
    When o usuario envia uma pergunta
    Then a resposta deve ser truncada em 4000 caracteres
    And a resposta deve terminar com "..."

  # --- Comando /resumo ---

  @high
  Scenario: Resumo de documento especifico
    Given o usuario esta autenticado no bot
    When o usuario envia "/resumo 42"
    Then o bot deve enviar uma requisicao com mode "summary"
    And a mensagem deve referenciar o documento ID 42
    And o bot deve responder com o resumo gerado

  Scenario: Comando /resumo sem ID
    Given o usuario esta autenticado no bot
    When o usuario envia "/resumo"
    Then o bot deve responder "Uso: /resumo <id_do_documento>"

  Scenario: Comando /resumo sem login
    Given o usuario NAO esta autenticado no bot
    When o usuario envia "/resumo 42"
    Then o bot deve responder "Faca login primeiro: /login <email> <senha>"

  # --- Comando /status ---

  @high
  Scenario: Status do sistema
    When o usuario envia "/status"
    Then o bot deve responder com o status do sistema incluindo:
      | campo  |
      | Status |
      | Versao |

  Scenario: Status quando API esta indisponivel
    Given a API do Acervus.ai esta indisponivel
    When o usuario envia "/status"
    Then o bot deve responder "Servidor indisponivel."

  # --- Erros de rede ---

  Scenario: Erro de conexao com a API durante pergunta
    Given o usuario esta autenticado no bot
    And a API do Acervus.ai esta indisponivel
    When o usuario envia uma pergunta
    Then o bot deve responder "Erro ao processar sua pergunta. Tente novamente."
