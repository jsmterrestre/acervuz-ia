# language: pt
# encoding: utf-8

@ingestion
Feature: Ingestao de Documentos
  Como paralegal do escritorio
  Quero fazer upload de documentos e ve-los processados corretamente
  Para que os advogados possam consultar o acervo via chat

  Background:
    Given o sistema Acervus.ai esta em execucao
    And o usuario "ana@escritorio.com" esta autenticado com role "paralegal"
    And o servico OpenSearch esta disponivel

  # --- Upload de formatos suportados ---

  @critical @smoke
  Scenario Outline: Upload de documento em formato suportado
    Given existe um arquivo de teste "<arquivo>" com formato "<formato>"
    When o usuario faz upload do arquivo "<arquivo>" com metadados:
      | client_name | case_number   | doc_type  | tags            |
      | Cliente X   | 1234567-89.01 | contrato  | civil, contrato |
    Then o status da resposta deve ser 201
    And o documento deve ser criado com status "pending"
    And o campo "filename" deve ser "<arquivo>"
    And o campo "file_hash" deve ser um hash SHA-256 valido

    Examples:
      | arquivo                      | formato |
      | contrato_locacao.pdf         | pdf     |
      | peticao_inicial.docx         | docx    |
      | notas_reuniao.txt            | txt     |
      | jurisprudencia_stj.html      | html    |

  # --- Upload de formato nao suportado ---

  @critical
  Scenario Outline: Rejeicao de formato nao suportado
    Given existe um arquivo de teste "documento.<ext>"
    When o usuario faz upload do arquivo "documento.<ext>"
    Then o status da resposta deve ser 400
    And a resposta deve conter a mensagem "Formato nao suportado: .<ext>"

    Examples:
      | ext  |
      | exe  |
      | zip  |
      | jpg  |
      | xlsx |
      | pptx |

  # --- Limite de tamanho ---

  @critical
  Scenario: Rejeicao de arquivo que excede limite de tamanho
    Given existe um arquivo PDF de teste com 150MB
    And o limite de tamanho configurado e 100MB
    When o usuario faz upload do arquivo
    Then o status da resposta deve ser 400
    And a resposta deve conter a mensagem "Arquivo excede o limite de 100MB"

  Scenario: Upload de arquivo no limite exato de tamanho
    Given existe um arquivo PDF de teste com exatamente 100MB
    And o limite de tamanho configurado e 100MB
    When o usuario faz upload do arquivo
    Then o status da resposta deve ser 201

  # --- Deduplicacao por hash ---

  @critical
  Scenario: Rejeicao de documento duplicado (mesmo hash SHA-256)
    Given o documento "contrato_v1.pdf" ja foi indexado no acervo
    When o usuario faz upload do mesmo arquivo "contrato_v1.pdf"
    Then o status da resposta deve ser 409
    And a resposta deve conter a mensagem "Documento ja existe no acervo"

  Scenario: Aceitar documentos com mesmo nome mas conteudo diferente
    Given o documento "contrato.pdf" (versao 1) ja foi indexado no acervo
    When o usuario faz upload de "contrato.pdf" (versao 2, conteudo diferente)
    Then o status da resposta deve ser 201
    And um novo documento deve ser criado com hash diferente

  # --- Pipeline de processamento ---

  @critical
  Scenario: Pipeline completo de indexacao - documento com texto extraivel
    Given o usuario fez upload do documento "peticao_completa.pdf" com 5 paginas de texto
    When o pipeline de processamento e executado
    Then o status do documento deve mudar para "processing"
    And o texto deve ser extraido de todas as paginas
    And o texto deve ser dividido em chunks de ~512 tokens com overlap de 64
    And embeddings devem ser gerados para cada chunk
    And cada chunk deve ser indexado no OpenSearch com metadados
    And o status do documento deve mudar para "indexed"
    And o campo "chunk_count" deve ser maior que 0
    And o campo "indexed_at" deve conter um timestamp valido

  Scenario: Status do documento durante processamento
    Given o usuario fez upload de um documento PDF
    Then o status deve seguir a sequencia:
      | status     |
      | pending    |
      | processing |
      | indexed    |

  # --- OCR Fallback ---

  @high
  Scenario: OCR fallback para PDF escaneado (sem texto extraivel)
    Given o OCR esta habilitado na configuracao
    And existe um PDF escaneado "contrato_antigo_scan.pdf" sem texto embutido
    When o usuario faz upload do documento
    And o pipeline de processamento e executado
    Then o sistema deve detectar que a extracao retornou texto vazio
    And o OCR Tesseract deve ser acionado com idioma "por"
    And o texto extraido via OCR deve ser chunked e indexado normalmente
    And o status do documento deve ser "indexed"

  Scenario: OCR desabilitado - documento sem texto retorna erro
    Given o OCR esta desabilitado na configuracao
    And existe um PDF escaneado sem texto embutido
    When o usuario faz upload do documento
    And o pipeline de processamento e executado
    Then o status do documento deve ser "error"
    And a mensagem de erro deve ser "Nao foi possivel extrair texto do documento"

  # --- Metadados do documento ---

  Scenario: Upload com todos os metadados preenchidos
    When o usuario faz upload do arquivo "contrato_locacao.pdf" com metadados:
      | client_name  | case_number      | doc_type  | tags                    |
      | Empresa XPTO | 0001234-56.2024  | contrato  | locacao, comercial, SP  |
    Then o documento deve ser criado com:
      | client_name  | Empresa XPTO        |
      | case_number  | 0001234-56.2024     |
      | doc_type     | contrato            |
      | tags         | locacao, comercial, SP |

  Scenario: Upload sem metadados (campos opcionais)
    When o usuario faz upload do arquivo "documento.pdf" sem metadados
    Then o status da resposta deve ser 201
    And os campos client_name, case_number, doc_type devem ser null
    And o campo tags deve ser uma lista vazia

  # --- Tratamento de erros na indexacao ---

  Scenario: Erro na geracao de embeddings
    Given o servico de embeddings esta indisponivel
    When o pipeline de processamento e executado para um documento
    Then o status do documento deve ser "error"
    And a mensagem de erro deve descrever a falha

  Scenario: Erro na indexacao do OpenSearch
    Given o servico OpenSearch esta indisponivel
    When o pipeline de processamento e executado para um documento
    Then o status do documento deve ser "error"
    And a mensagem de erro deve descrever a falha

  # --- Extracao de texto por formato ---

  Scenario: Extracao de texto de arquivo TXT
    Given existe um arquivo "notas.txt" com conteudo "Reuniao sobre contrato"
    When o pipeline de processamento e executado
    Then o texto extraido deve conter "Reuniao sobre contrato"
    And o numero da pagina deve ser 1

  Scenario: Extracao de texto de arquivo HTML
    Given existe um arquivo "decisao.html" com tag <p>Decisao judicial</p>
    When o pipeline de processamento e executado
    Then o texto extraido deve conter "Decisao judicial"
    And tags HTML devem ser removidas

  Scenario: Extracao de texto de DOCX com multiplos paragrafos
    Given existe um arquivo "parecer.docx" com 10 paragrafos
    When o pipeline de processamento e executado
    Then o texto de todos os paragrafos deve ser extraido
    And paragrafos vazios devem ser ignorados

  # --- Chunking ---

  Scenario: Texto curto gera um unico chunk
    Given existe um documento com apenas 100 palavras
    When o pipeline de processamento e executado
    Then deve ser gerado exatamente 1 chunk
    And o chunk deve conter todo o texto do documento

  Scenario: Texto longo gera multiplos chunks com overlap
    Given existe um documento com 2000 palavras
    And chunk_size e 512 e chunk_overlap e 64
    When o pipeline de processamento e executado
    Then devem ser gerados multiplos chunks
    And cada chunk (exceto o ultimo) deve ter aproximadamente 512 palavras
    And chunks consecutivos devem compartilhar ~64 palavras (overlap)
