# language: pt
# encoding: utf-8

@search
Feature: Busca Hibrida de Documentos
  Como advogada do escritorio
  Quero buscar documentos por palavras-chave e por significado semantico
  Para encontrar documentos relevantes mesmo sem lembrar as palavras exatas

  Background:
    Given o sistema Acervus.ai esta em execucao
    And o usuario "camila@escritorio.com" esta autenticado com role "lawyer"
    And os seguintes documentos estao indexados no acervo:
      | filename                          | client_name  | case_number     | doc_type  | tags                 |
      | contrato_locacao_2024.pdf         | Empresa X    | 0001234-56.2024 | contrato  | locacao, comercial   |
      | contrato_prestacao_servico.pdf    | Empresa Y    | 0005678-90.2024 | contrato  | servico, consultoria |
      | peticao_revisao_contratual.pdf    | Empresa X    | 0001234-56.2024 | peticao   | revisao              |
      | parecer_tributario.pdf            | Empresa Z    |                 | parecer   | tributario, ICMS     |

  # --- Busca hibrida (BM25 + kNN) ---

  @critical @smoke
  Scenario: Busca por termo exato retorna match direto (BM25)
    When o usuario busca por "0001234-56.2024"
    Then a resposta deve conter resultados
    And os resultados devem incluir documentos do caso "0001234-56.2024"
    And cada resultado deve conter os campos:
      | campo          |
      | document_id    |
      | document_name  |
      | chunk_content  |
      | score          |

  @critical
  Scenario: Busca semantica retorna documentos por significado (kNN)
    When o usuario busca por "clausula de rescisao antecipada"
    Then a resposta deve conter resultados semanticamente relevantes
    And os resultados devem estar ordenados por score decrescente
    And o campo "total" deve indicar a quantidade total de matches

  # --- Filtros por metadados na busca ---

  @high
  Scenario: Busca com filtro por cliente
    When o usuario busca por "contrato" com filtro:
      | client_name |
      | Empresa X   |
    Then todos os resultados devem ter metadata.client_name igual a "Empresa X"

  Scenario: Busca com filtro por tipo de documento
    When o usuario busca por "clausula" com filtro:
      | doc_type |
      | contrato |
    Then todos os resultados devem referenciar documentos do tipo "contrato"

  Scenario: Busca com filtro por numero de processo
    When o usuario busca por "revisao" com filtro:
      | case_number     |
      | 0001234-56.2024 |
    Then todos os resultados devem ser do caso "0001234-56.2024"

  Scenario: Busca com filtro por tags
    When o usuario busca por "imposto" com filtro:
      | tags       |
      | tributario |
    Then os resultados devem incluir documentos com a tag "tributario"

  Scenario: Busca com multiplos filtros combinados
    When o usuario busca por "contrato" com filtros:
      | client_name | doc_type |
      | Empresa X   | contrato |
    Then todos os resultados devem atender a ambos os filtros

  # --- Resultados vazios ---

  @high
  Scenario: Busca sem resultados retorna lista vazia
    When o usuario busca por "xyzzy_termo_inexistente_abc"
    Then a resposta deve conter uma lista vazia de resultados
    And o campo "total" deve ser 0

  # --- Parametro top_k ---

  Scenario: Busca com top_k customizado
    When o usuario busca por "contrato" com top_k 3
    Then a resposta deve conter no maximo 3 resultados

  Scenario: Busca com top_k padrao
    When o usuario busca por "contrato" sem especificar top_k
    Then o padrao de 10 resultados deve ser aplicado

  # --- Score de relevancia ---

  Scenario: Resultados incluem score de relevancia
    When o usuario busca por "clausula de reajuste"
    Then cada resultado deve conter um campo "score" numerico
    And os scores devem estar ordenados do maior para o menor
    And nenhum score deve ser negativo

  # --- Autenticacao na busca ---

  Scenario: Busca sem autenticacao e rejeitada
    Given o usuario nao esta autenticado
    When o usuario envia uma requisicao POST para "/api/search" com body:
      """
      {"query": "contrato"}
      """
    Then o status da resposta deve ser 401
