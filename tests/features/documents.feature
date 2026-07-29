# language: pt
# encoding: utf-8

@documents
Feature: Gestao de Documentos
  Como paralegal ou advogada
  Quero gerenciar os documentos do acervo
  Para manter o acervo organizado e facilitar as buscas

  Background:
    Given o sistema Acervus.ai esta em execucao
    And o usuario "ana@escritorio.com" esta autenticado com role "paralegal"
    And os seguintes documentos existem no sistema:
      | id | filename                     | status   | client_name | case_number     | doc_type | size     |
      | 1  | contrato_locacao.pdf         | indexed  | Empresa X   | 0001234-56.2024 | contrato | 1048576  |
      | 2  | peticao_inicial.pdf          | indexed  | Empresa Y   | 0005678-90.2024 | peticao  | 524288   |
      | 3  | documento_escaneado.pdf      | error    | Empresa X   |                 |          | 2097152  |
      | 4  | parecer_tributario.docx      | pending  | Empresa Z   |                 | parecer  | 262144   |
      | 5  | contrato_servico.pdf         | indexed  | Empresa X   | 0001234-56.2024 | contrato | 786432   |

  # --- Listagem com paginacao ---

  @critical @smoke
  Scenario: Listar documentos com paginacao padrao
    When o usuario envia uma requisicao GET para "/api/documents"
    Then o status da resposta deve ser 200
    And a resposta deve conter uma lista de documentos
    And a resposta deve conter os campos de paginacao:
      | campo    |
      | total    |
      | page     |
      | per_page |
    And o "per_page" padrao deve ser 20
    And o "page" padrao deve ser 1

  Scenario: Listagem com paginacao customizada
    When o usuario envia uma requisicao GET para "/api/documents?page=2&per_page=2"
    Then a resposta deve conter no maximo 2 documentos
    And o campo "page" deve ser 2

  Scenario: Paginacao com pagina alem do total retorna lista vazia
    When o usuario envia uma requisicao GET para "/api/documents?page=999"
    Then a lista de documentos deve estar vazia
    And o campo "total" deve refletir a contagem real

  # --- Filtros ---

  @high
  Scenario: Filtrar documentos por status
    When o usuario filtra documentos por status "indexed"
    Then todos os documentos retornados devem ter status "indexed"

  Scenario: Filtrar documentos por cliente
    When o usuario filtra documentos por client_name "Empresa X"
    Then todos os documentos retornados devem ter client_name "Empresa X"
    And o total deve refletir apenas documentos da Empresa X

  Scenario: Filtrar documentos por numero de caso
    When o usuario filtra documentos por case_number "0001234-56.2024"
    Then todos os documentos retornados devem pertencer ao caso especificado

  Scenario: Filtrar documentos por tipo
    When o usuario filtra documentos por doc_type "contrato"
    Then todos os documentos retornados devem ser do tipo "contrato"

  Scenario: Busca por nome de arquivo (query string)
    When o usuario filtra documentos com q "peticao"
    Then os documentos retornados devem ter "peticao" no nome do arquivo

  Scenario: Combinacao de filtros
    When o usuario filtra documentos com:
      | client_name | doc_type |
      | Empresa X   | contrato |
    Then todos os documentos retornados devem atender a ambos os criterios

  Scenario: Filtro sem resultados
    When o usuario filtra documentos por client_name "Cliente Inexistente"
    Then a lista de documentos deve estar vazia
    And o campo "total" deve ser 0

  # --- Detalhes do documento ---

  @high
  Scenario: Visualizar detalhes de um documento
    When o usuario envia uma requisicao GET para "/api/documents/1"
    Then o status da resposta deve ser 200
    And a resposta deve conter todos os campos do documento:
      | campo        |
      | id           |
      | filename     |
      | file_hash    |
      | size         |
      | mime_type    |
      | status       |
      | uploaded_by  |
      | client_name  |
      | case_number  |
      | doc_type     |
      | tags         |
      | chunk_count  |
      | created_at   |
      | indexed_at   |

  Scenario: Visualizar documento inexistente
    When o usuario envia uma requisicao GET para "/api/documents/9999"
    Then o status da resposta deve ser 404
    And a resposta deve conter "Documento nao encontrado"

  # --- Atualizacao de metadados ---

  @high
  Scenario: Atualizar metadados de um documento
    When o usuario envia uma requisicao PATCH para "/api/documents/1/metadata" com:
      """
      {
        "client_name": "Empresa X Ltda",
        "case_number": "0009999-88.2024",
        "doc_type": "parecer",
        "tags": ["novo-tag", "atualizado"]
      }
      """
    Then o status da resposta deve ser 200
    And o documento deve ter os metadados atualizados

  Scenario: Atualizacao parcial de metadados (apenas um campo)
    When o usuario envia uma requisicao PATCH para "/api/documents/1/metadata" com:
      """
      {"client_name": "Novo Cliente"}
      """
    Then o status da resposta deve ser 200
    And apenas o campo "client_name" deve ser alterado
    And os demais campos devem permanecer inalterados

  Scenario: Atualizacao de metadados de documento inexistente
    When o usuario envia uma requisicao PATCH para "/api/documents/9999/metadata" com:
      """
      {"client_name": "Teste"}
      """
    Then o status da resposta deve ser 404

  # --- Ordenacao ---

  Scenario: Documentos ordenados por data de criacao (mais recente primeiro)
    When o usuario lista todos os documentos
    Then os documentos devem estar ordenados por created_at descendente

  # --- Frontend: Modo de visualizacao ---

  @frontend
  Scenario: Alternar entre visualizacao em grade e lista
    Given o usuario esta na pagina de documentos
    When o usuario clica no botao de visualizacao em grade
    Then os documentos devem ser exibidos em cards
    When o usuario clica no botao de visualizacao em lista
    Then os documentos devem ser exibidos em uma tabela com colunas
