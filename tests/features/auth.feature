# language: pt
# encoding: utf-8

@auth
Feature: Autenticacao e Controle de Acesso
  Como usuario do Acervus.ai
  Quero fazer login de forma segura
  Para acessar o acervo documental do escritorio

  Background:
    Given o sistema Acervus.ai esta em execucao
    And os seguintes usuarios existem no sistema:
      | name           | email                  | password   | role      |
      | Administrador  | admin@acervus.local    | Admin123!  | admin     |
      | Dra. Camila    | camila@escritorio.com  | Camila123! | lawyer    |
      | Ana            | ana@escritorio.com     | Ana12345!  | paralegal |

  # --- Login com credenciais validas ---

  @critical @smoke
  Scenario: Login com credenciais validas - advogado
    When o usuario envia uma requisicao POST para "/api/auth/login" com:
      | username              | password   |
      | camila@escritorio.com | Camila123! |
    Then o status da resposta deve ser 200
    And a resposta deve conter um campo "access_token" nao vazio
    And a resposta deve conter "token_type" igual a "bearer"
    And o token JWT deve conter os claims:
      | claim | value                 |
      | role  | lawyer                |
      | email | camila@escritorio.com |

  @critical @smoke
  Scenario: Login com credenciais validas - administrador
    When o usuario envia uma requisicao POST para "/api/auth/login" com:
      | username            | password  |
      | admin@acervus.local | Admin123! |
    Then o status da resposta deve ser 200
    And o token JWT deve conter o claim "role" igual a "admin"

  # --- Login com credenciais invalidas ---

  @critical
  Scenario: Login com senha incorreta
    When o usuario envia uma requisicao POST para "/api/auth/login" com:
      | username              | password      |
      | camila@escritorio.com | SenhaErrada!  |
    Then o status da resposta deve ser 401
    And a resposta deve conter a mensagem "Email ou senha incorretos"

  @critical
  Scenario: Login com email inexistente
    When o usuario envia uma requisicao POST para "/api/auth/login" com:
      | username                 | password  |
      | naoexiste@escritorio.com | Qualquer1 |
    Then o status da resposta deve ser 401
    And a resposta deve conter a mensagem "Email ou senha incorretos"

  Scenario: Login com campos vazios
    When o usuario envia uma requisicao POST para "/api/auth/login" com corpo vazio
    Then o status da resposta deve ser 422

  # --- Token JWT ---

  @critical
  Scenario: Acesso a endpoint protegido com token valido
    Given o usuario "camila@escritorio.com" esta autenticado
    When o usuario envia uma requisicao GET para "/api/chat/conversations"
    Then o status da resposta deve ser 200

  @critical
  Scenario: Acesso a endpoint protegido sem token
    When o usuario envia uma requisicao GET para "/api/chat/conversations" sem header Authorization
    Then o status da resposta deve ser 401
    And a resposta deve conter a mensagem "Credenciais invalidas"

  Scenario: Acesso com token expirado
    Given o usuario possui um token JWT expirado
    When o usuario envia uma requisicao GET para "/api/chat/conversations"
    Then o status da resposta deve ser 401

  Scenario: Acesso com token malformado
    Given o header Authorization contem "Bearer token_invalido_abc123"
    When o usuario envia uma requisicao GET para "/api/chat/conversations"
    Then o status da resposta deve ser 401

  Scenario: Acesso com token de usuario que foi removido do sistema
    Given o usuario "camila@escritorio.com" esta autenticado
    And o usuario "camila@escritorio.com" foi removido do banco de dados
    When o usuario envia uma requisicao GET para "/api/chat/conversations"
    Then o status da resposta deve ser 401

  # --- Controle de acesso por role (RBAC) ---

  @critical
  Scenario: Administrador acessa painel admin
    Given o usuario "admin@acervus.local" esta autenticado com role "admin"
    When o usuario envia uma requisicao GET para "/api/admin/users"
    Then o status da resposta deve ser 200

  @critical
  Scenario: Advogado nao acessa painel admin
    Given o usuario "camila@escritorio.com" esta autenticado com role "lawyer"
    When o usuario envia uma requisicao GET para "/api/admin/users"
    Then o status da resposta deve ser 403
    And a resposta deve conter a mensagem "Acesso restrito a administradores"

  Scenario: Paralegal nao acessa painel admin
    Given o usuario "ana@escritorio.com" esta autenticado com role "paralegal"
    When o usuario envia uma requisicao GET para "/api/admin/audit"
    Then o status da resposta deve ser 403

  # --- Registro de usuario ---

  Scenario: Registro de novo usuario com dados validos
    When o usuario envia uma requisicao POST para "/api/auth/register" com:
      | name        | email                 | password   | role   |
      | Dr. Pedro   | pedro@escritorio.com  | Pedro123!  | lawyer |
    Then o status da resposta deve ser 201
    And a resposta deve conter "email" igual a "pedro@escritorio.com"
    And a resposta deve conter "role" igual a "lawyer"
    And a resposta NAO deve conter o campo "password_hash"

  Scenario: Registro com email duplicado
    When o usuario envia uma requisicao POST para "/api/auth/register" com:
      | name     | email                 | password   | role   |
      | Camila 2 | camila@escritorio.com | Outra123!  | lawyer |
    Then o status da resposta deve ser 400
    And a resposta deve conter a mensagem "Email ja cadastrado"

  Scenario: Registro com email invalido
    When o usuario envia uma requisicao POST para "/api/auth/register" com:
      | name  | email          | password  | role   |
      | Teste | nao-eh-email   | Teste123! | lawyer |
    Then o status da resposta deve ser 422

  # --- Logout e limpeza de sessao (Frontend) ---

  @frontend
  Scenario: Logout limpa token e redireciona para login
    Given o usuario esta logado na interface web
    When o usuario clica em "Sair"
    Then o token deve ser removido do localStorage
    And o cookie "acervus_token" deve ser removido
    And o usuario deve ser redirecionado para "/login"

  @frontend
  Scenario: Token expirado no frontend redireciona para login
    Given o usuario possui um token JWT expirado armazenado no localStorage
    When o usuario acessa a pagina "/chat"
    Then o token deve ser removido do localStorage
    And o usuario deve permanecer na pagina de login
