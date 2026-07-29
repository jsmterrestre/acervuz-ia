# Acervus.ai — Especificacao Completa do Produto

> **Versao:** 1.0  
> **Data:** 12 de abril de 2026  
> **Autor:** Product Management  
> **Status:** Draft para validacao

---

## Sumario

1. [Visao do Produto & Proposta de Valor](#1-visao-do-produto--proposta-de-valor)
2. [Personas](#2-personas)
3. [Escopo Funcional](#3-escopo-funcional)
4. [Requisitos Nao-Funcionais](#4-requisitos-nao-funcionais)
5. [Backlog de Epicos com User Stories & Criterios de Aceite](#5-backlog-de-epicos-com-user-stories--criterios-de-aceite)
6. [Roadmap MVP (6 semanas)](#6-roadmap-mvp-6-semanas)
7. [Riscos & Mitigacoes](#7-riscos--mitigacoes)
8. [Estrategia de Go-to-Market (Interior SP)](#8-estrategia-de-go-to-market-interior-sp)
9. [Metricas de Sucesso](#9-metricas-de-sucesso)
10. [Politica Anti-Alucinacao](#10-politica-anti-alucinacao)

---

## 1. Visao do Produto & Proposta de Valor

### O Problema

Advogados em escritorios de pequeno e medio porte gastam entre **30% e 40% do seu tempo** em atividades de pesquisa e busca de documentos. Esse tempo e consumido navegando pastas desorganizadas, buscando precedentes em sistemas arcaicos, relendo contratos inteiros para encontrar clausulas especificas e montando pecas a partir de modelos antigos.

Em escritorios do interior de Sao Paulo, o cenario e ainda mais critico: acervos documentais acumulados ao longo de decadas, muitas vezes digitalizados parcialmente (PDFs escaneados), sem indexacao adequada. O conhecimento institucional fica preso em gavetas, HDs externos e na memoria dos socios mais antigos.

### A Solucao

**Acervus.ai** e um sistema de busca inteligente com IA que permite advogados e paralegais consultarem o acervo documental do proprio escritorio por meio de um chat simples e intuitivo. Cada resposta vem acompanhada de **citacoes com referencia ao documento e pagina de origem**, eliminando a necessidade de busca manual.

O sistema funciona como um **assistente de pesquisa** que conhece todos os documentos do escritorio — contratos, peticoes, pareceres, documentos internos e jurisprudencia — e responde perguntas com evidencias verificaveis.

### Diferencial Competitivo

| Diferencial | Descricao |
|---|---|
| **ON-PREMISE** | Os dados **nunca saem do escritorio**. O sistema roda em um servidor local (mini-PC), sem dependencia de nuvem. Isso e decisivo para escritorios conservadores do interior paulista. |
| **Respostas com citacoes** | Toda resposta inclui referencia ao documento-fonte, pagina e trecho relevante. O advogado sempre pode verificar a origem da informacao. |
| **UX simples** | Interface de chat — nao exige treinamento. Se o usuario sabe usar WhatsApp, sabe usar o Acervus. |
| **Complementar ao fluxo atual** | Nao substitui o advogado. Acelera a pesquisa e a elaboracao de pecas. Funciona como um estagiario digital com memoria perfeita. |

### Mercado-Alvo

- **Geografia:** Interior de Sao Paulo (Ribeirao Preto, Campinas, Sorocaba, Sao Jose do Rio Preto, Bauru, Piracicaba e demais comarcas)
- **Segmento:** Escritorios de advocacia com 2 a 30 advogados
- **Estimativa:** 500+ escritorios nesse perfil apenas no interior paulista
- **Perfil:** Conservadores em relacao a dados, preocupados com sigilo profissional (OAB Art. 7), acostumados com processos manuais, porem sentindo pressao competitiva de escritorios maiores que ja adotaram tecnologia.

---

## 2. Personas

### Dr. Ricardo — Socio Senior

| Campo | Detalhe |
|---|---|
| **Idade** | 55 anos |
| **Cargo** | Socio fundador |
| **Experiencia** | 30 anos de advocacia, especialista em direito civil |
| **Relacao com tecnologia** | Cetico. Usa o basico: e-mail, WhatsApp, PJe por obrigacao. |
| **Dor principal** | Passa horas procurando precedentes e modelos que ele *sabe* que existem em algum lugar no servidor do escritorio. |
| **Motivacao** | Ver ROI claro — economia de tempo que se traduz em mais honorarios ou menos horas-extras. |
| **Preocupacao** | Seguranca dos dados. "Se os dados dos meus clientes vazarem, acabo com minha reputacao." |
| **Frase tipica** | "Nao vou colocar os dados dos meus clientes na nuvem de jeito nenhum." |

### Dra. Camila — Advogada Associada

| Campo | Detalhe |
|---|---|
| **Idade** | 32 anos |
| **Cargo** | Advogada associada plena |
| **Experiencia** | 8 anos, responsavel pela maior parte das pesquisas do escritorio |
| **Relacao com tecnologia** | Entusiasta. Ja usa ChatGPT pessoalmente, mas nao confia para trabalho por falta de fontes. |
| **Dor principal** | Gasta 3-4 horas por dia pesquisando documentos e montando pecas. Sente que poderia atender mais clientes. |
| **Motivacao** | Velocidade e qualidade — quer encontrar o precedente certo em minutos, nao em horas. |
| **Preocupacao** | Precisao das respostas. "Se a IA inventar uma jurisprudencia, quem assina a peca sou eu." |
| **Frase tipica** | "Se tiver a fonte do documento, eu confio e uso. Sem fonte, nao serve." |

### Ana — Paralegal / Assistente Juridica

| Campo | Detalhe |
|---|---|
| **Idade** | 28 anos |
| **Cargo** | Paralegal |
| **Experiencia** | 5 anos no escritorio, responsavel pela organizacao documental |
| **Relacao com tecnologia** | Confortavel com sistemas basicos, sem conhecimento tecnico profundo. |
| **Dor principal** | Organizar e catalogar documentos e um trabalho repetitivo e demorado. Muitas vezes sobe o mesmo documento duas vezes sem perceber. |
| **Motivacao** | Interface simples para upload e organizacao. Quer saber se o documento foi processado corretamente. |
| **Preocupacao** | "Vou ter que aprender um sistema complicado?" |
| **Frase tipica** | "So quero arrastar o arquivo e ver que deu certo." |

### Marcos — Administrador de TI (meio-periodo)

| Campo | Detalhe |
|---|---|
| **Idade** | 40 anos |
| **Cargo** | Tecnico de TI terceirizado / meio-periodo |
| **Experiencia** | Cuida da rede, impressoras e backup de 3-4 escritorios na cidade. |
| **Relacao com tecnologia** | Competente em infra basica (Windows Server, rede), mas sem experiencia com Docker ou IA. |
| **Dor principal** | Sistemas complexos que exigem manutencao constante. Ele nao pode estar la todo dia. |
| **Motivacao** | Deploy simples, monitoramento facil, poucos chamados. |
| **Preocupacao** | "Se isso parar no meio da semana, vou ter que largar tudo e ir la resolver?" |
| **Frase tipica** | "Me da um comando so pra instalar e um painel pra ver se ta rodando." |

---

## 3. Escopo Funcional

### 3.1 Ingestao de Documentos

#### Upload via Interface Web

- Upload por drag-and-drop ou selecao de arquivos
- Formatos suportados: **PDF, DOCX, TXT, HTML**
- Upload individual ou em lote (ate 50 arquivos simultaneos)
- Barra de progresso individual por arquivo
- Feedback de status: *"Enviado"* → *"Processando"* → *"Indexado"* / *"Erro"*

#### Watch Folder (Pasta Monitorada)

- Pasta configuravel no servidor local (ex: `\\servidor\acervus\inbox`)
- Novos arquivos depositados nessa pasta sao automaticamente ingeridos
- Compativel com fluxo existente de digitalizacao (scanner → pasta → Acervus)
- Polling a cada 60 segundos (configuravel)

#### Pipeline de Processamento

```
Upload/Watch Folder
       ↓
  Extracao de Texto
  (PDF → pdfplumber / DOCX → python-docx / HTML → BeautifulSoup)
       ↓
  Fallback OCR (Tesseract)
  (ativado quando extracao retorna < 50 caracteres por pagina)
       ↓
  Normalizacao
  (encoding UTF-8, remocao de headers/footers repetidos, limpeza)
       ↓
  Chunking
  (blocos de ~512 tokens com overlap de 64 tokens, respeitando paragrafos)
       ↓
  Geracao de Embeddings
  (modelo local: all-MiniLM-L6-v2 ou similar via Ollama)
       ↓
  Indexacao no OpenSearch
  (texto + embedding + metadados)
```

#### Metadados

Cada documento deve ter os seguintes metadados (preenchidos manual ou automaticamente):

| Metadado | Tipo | Obrigatorio | Preenchimento |
|---|---|---|---|
| `client_name` | string | Nao | Manual |
| `case_number` | string | Nao | Manual / Regex automatico |
| `doc_type` | enum | Sim | Manual (com sugestao automatica) |
| `date` | date | Sim | Automatico (data do arquivo) / Manual |
| `author` | string | Nao | Manual |
| `tags` | string[] | Nao | Manual |
| `area` | enum | Nao | Manual (civil, trabalhista, tributario, etc.) |

Tipos de documento (`doc_type`): `contrato`, `peticao`, `parecer`, `procuracao`, `sentenca`, `acordao`, `oficio`, `documento_interno`, `outro`.

#### Deduplicacao e Versionamento

- **Deduplicacao por hash SHA-256** do arquivo original
- Se hash identico: rejeita upload com aviso *"Documento ja existe no acervo"*
- Se conteudo similar (>90% de similaridade textual): aviso *"Documento similar encontrado"* com link para o existente
- **Versionamento simples:** ao subir versao atualizada do mesmo documento, manter versao anterior acessivel com marcacao de data

#### OCR Fallback

- Tesseract OCR para documentos escaneados
- Idioma padrao: Portugues (por)
- Ativado automaticamente quando a extracao de texto retorna menos de 50 caracteres por pagina
- Indicador visual no documento: icone *"OCR"* para documentos processados via OCR
- Qualidade minima: rejeirar com aviso se confianca do OCR < 60%

---

### 3.2 Busca / RAG (Retrieval-Augmented Generation)

#### Busca Hibrida

O sistema combina duas estrategias de busca para maximizar a relevancia:

1. **Busca por palavras-chave (BM25):** Eficiente para termos exatos — numeros de processo, nomes de partes, artigos de lei.
2. **Busca vetorial (kNN):** Eficiente para buscas semanticas — "quais contratos tem clausula de rescisao antecipada?"

**Combinacao:** Score final = `alpha * score_vetorial + (1 - alpha) * score_bm25`, com `alpha = 0.6` (configuravel).

#### Filtros por Metadados

O usuario pode restringir a busca por:
- Tipo de documento
- Area do direito
- Cliente
- Periodo (data de / data ate)
- Tags

Exemplo: *"Quais clausulas de reajuste existem nos contratos do cliente X nos ultimos 2 anos?"*

#### Respostas com Citacoes

Toda resposta gerada pelo LLM **deve** incluir:

- Titulo do documento-fonte
- Pagina / secao de origem
- Trecho relevante (snippet de 1-3 paragrafos)
- Link clicavel para abrir o documento no contexto

Formato de citacao na resposta:
```
[Resposta do sistema]

📄 Fontes:
1. Contrato_ClienteX_2024.pdf — p. 12
   "O reajuste sera calculado com base no IGPM acumulado..."
2. Parecer_Reajuste_2023.docx — p. 3
   "Conforme entendimento do STJ no REsp 1.234.567..."
```

#### Politica Anti-Alucinacao

- Se a busca nao retornar documentos com score acima do threshold de confianca (ver secao 10), o sistema **deve recusar** responder e informar: *"Nao encontrei documentos suficientes no acervo para responder com seguranca. Tente reformular a pergunta ou verifique se os documentos relevantes ja foram indexados."*
- O LLM nunca deve gerar informacao que nao esteja nos documentos recuperados.
- O system prompt deve instruir explicitamente o modelo a citar fontes e recusar quando nao ha evidencia.

#### Prompt Templates

Templates pre-configurados para tarefas comuns:

| Template | Descricao | Exemplo de uso |
|---|---|---|
| **Resumo** | Gera um resumo estruturado do(s) documento(s) encontrado(s) | "Resuma o contrato do cliente X" |
| **Minutar** | Gera rascunho de peca com base em modelos similares do acervo | "Minuta uma peticao de revisao contratual baseada nos modelos anteriores" |
| **Pergunta & Resposta** | Responde pergunta direta com citacoes | "Qual o prazo de prescricao aplicavel neste caso?" |
| **Checklist** | Gera checklist de verificacao baseado em documentos do acervo | "Checklist para diligencia de compra e venda de imovel" |

---

### 3.3 Interface Web (4 Telas)

#### Tela 1: Login

- Login com usuario e senha
- Opcao "Lembrar-me neste dispositivo" (token JWT, 7 dias)
- Recuperacao de senha via e-mail (se configurado) ou reset por admin
- Branding: logo do escritorio configuravel
- Sem cadastro publico — apenas admin cria usuarios

#### Tela 2: Chat (Tela Principal)

Layout em 3 paineis:

```
┌──────────────┬────────────────────────┬──────────────────┐
│              │                        │                  │
│  Conversas   │      Chat Central      │  Fontes/Citacoes │
│  (sidebar)   │                        │    (sidebar)     │
│              │                        │                  │
│ - Historico  │  - Input de pergunta   │ - Docs citados   │
│ - Nova conv. │  - Respostas com IA    │ - Snippets       │
│ - Busca conv.│  - Indicador "pensando"│ - Link p/ doc    │
│              │  - Templates rapidos   │ - Score confianca│
│              │                        │                  │
└──────────────┴────────────────────────┴──────────────────┘
```

**Funcionalidades do Chat:**
- Historico de conversas persistente (por usuario)
- Indicador de "processando" com estimativa de tempo
- Feedback do usuario por resposta (polegar cima/baixo)
- Botoes de template rapido acima do input
- Filtros de busca acessiveis via icone de funil

**Painel de Fontes/Citacoes:**
- Lista de documentos citados na resposta com score de relevancia
- Trecho exato (snippet) destacado
- Clique para abrir documento completo com trecho destacado
- Botao "Copiar com citacao" (formata para peticao)

#### Tela 3: Documentos

- Lista de documentos indexados com status
- Upload de novos documentos (drag-and-drop)
- Edicao de metadados (individual e em lote)
- Filtros: tipo, area, cliente, status, data
- Status: `pendente`, `processando`, `indexado`, `erro`, `ocr`
- Acoes: visualizar, editar metadados, reprocessar, excluir
- Indicador de progresso para documentos em processamento

#### Tela 4: Admin

- **Usuarios:** CRUD, atribuicao de perfis (admin, advogado, paralegal, leitura)
- **Permissoes:** Controle de acesso por area do direito ou cliente (ex: "Dra. Camila so ve documentos de direito civil")
- **Audit Log:** Registro de todas as acoes — quem consultou, quando, qual documento, qual pergunta
- **Configuracoes:** URL do LLM, modelo ativo, watch folder, parametros de busca
- **Monitoramento:** Status dos servicos (OpenSearch, Ollama, Langflow), uso de disco, docs indexados

---

### 3.4 Bot Telegram (MVP)

Canal complementar para consultas rapidas via celular.

**Comandos:**

| Comando | Descricao |
|---|---|
| `/start` | Boas-vindas + instrucoes de uso |
| `/help` | Lista de comandos disponiveis |
| Mensagem livre | Pergunta ao acervo (ex: "Qual o prazo do contrato do cliente X?") |
| `/resumo <doc_id>` | Gera resumo do documento especificado |
| `/status` | Mostra status do sistema (docs indexados, servicos ativos) |

**Regras:**
- Autenticacao por token unico (gerado na interface web, vinculado ao usuario)
- Mesma politica anti-alucinacao do chat web
- Respostas limitadas a 4096 caracteres (limite do Telegram)
- Citacoes simplificadas (titulo + pagina, sem snippet completo)

---

### 3.5 Exportacao

#### Exportar para PDF

- Gera PDF formatado com a resposta do chat + citacoes completas
- Cabecalho com logo do escritorio (configuravel)
- Rodape com data/hora da consulta e usuario
- Marca d'agua: "Gerado por Acervus.ai — Verificar fontes originais"

#### Exportar para DOCX

- Mesmo conteudo do PDF, em formato editavel
- Formatacao compativel com modelos de peticao padrao (fonte Times New Roman 12pt, margens ABNT)
- Citacoes formatadas como notas de rodape

#### Copiar com Citacoes

- Botao dedicado no painel de citacoes
- Copia para a area de transferencia o trecho selecionado + referencia ao documento-fonte
- Formato: `"[trecho]" (Fonte: [titulo_documento], p. [pagina])`
- Otimizado para colar diretamente em peticoes no Word/PJe

---

## 4. Requisitos Nao-Funcionais

### 4.1 Infraestrutura e Deploy

| Requisito | Especificacao |
|---|---|
| **Deploy** | Docker Compose, comando unico: `docker compose up -d` |
| **Ambiente** | On-premise, servidor local ou mini-PC (ex: Intel NUC, Beelink) |
| **SO** | Ubuntu Server 22.04+ ou Windows 11 Pro com WSL2 |
| **Conectividade** | Funciona 100% offline (com LLM local). Internet opcional para LLM cloud. |
| **Hardware minimo** | 16 GB RAM, 4 cores, 256 GB SSD, GPU opcional (melhora performance de embeddings) |
| **Hardware recomendado** | 32 GB RAM, 8 cores, 512 GB SSD, GPU NVIDIA RTX 3060+ (para LLM local performante) |

### 4.2 Performance

| Metrica | Alvo |
|---|---|
| **Tempo de resposta (primeira resposta)** | < 8 segundos em hardware minimo com LLM local |
| **Tempo de ingestao** | < 30 segundos por documento de 10 paginas |
| **Tempo de indexacao (lote)** | < 1 hora para 1.000 documentos |
| **Busca (sem geracao)** | < 2 segundos |

### 4.3 Escalabilidade

| Fase | Volume |
|---|---|
| **MVP** | 1.000 a 5.000 documentos |
| **Futuro** | Ate 50.000 documentos |
| **Usuarios simultaneos** | Ate 10 (MVP), ate 30 (futuro) |

### 4.4 Seguranca e Privacidade

| Requisito | Implementacao |
|---|---|
| **Dados on-prem** | Nenhum dado do acervo trafega para servidores externos (no modo LLM local) |
| **PII Redaction** | Se LLM cloud for utilizado, aplicar redacao de PII (nomes, CPF, enderecos) antes de enviar o prompt para a API. Substituir por placeholders e re-hidratar na resposta. |
| **LGPD** | Consentimento para processamento de dados pessoais encontrados nos documentos. Registro de finalidade. Direito de exclusao implementado (delete de documento + embeddings). |
| **Autenticacao** | JWT com expiracao configuravel. Senhas com bcrypt. |
| **Autorizacao** | RBAC: admin, advogado, paralegal, leitura. Filtro por area/cliente. |
| **Audit Log** | Registro imutavel de todas as consultas e acessos. Retencao minima: 5 anos (exigencia OAB). |
| **Criptografia** | HTTPS (TLS) para acesso web. Dados em repouso: criptografia de disco (responsabilidade do infra). |

### 4.5 Manutencao e Operacao

| Requisito | Especificacao |
|---|---|
| **Backup** | Script automatizado para backup de volumes Docker (OpenSearch + configs). Instrucoes no guia de deploy. |
| **Atualizacao** | `docker compose pull && docker compose up -d`. Sem downtime prolongado. |
| **Monitoramento** | Health check endpoint (`/api/health`) retornando status de cada servico. Dashboard no painel admin. |
| **Logs** | Centralizados via Docker logs. Rotacao automatica (max 500 MB). |

---

## 5. Backlog de Epicos com User Stories & Criterios de Aceite

### Epico 1: Infraestrutura & Deploy

> *Como Marcos (IT Admin), quero que o sistema seja instalado com um unico comando para que eu nao precise de conhecimento especializado.*

**US 1.1 — Deploy com Docker Compose**
- **Como** Marcos, **quero** executar um unico comando para subir todo o sistema **para que** a instalacao seja rapida e sem complicacoes.
- **Criterios de Aceite:**
  - [ ] `docker compose up -d` inicia todos os servicos (OpenSearch, Langflow, Ollama, Web App, Telegram Bot)
  - [ ] Todos os servicos ficam saudaveis em ate 5 minutos
  - [ ] Health check endpoint (`/api/health`) retorna status 200 com status de cada servico
  - [ ] Guia de instalacao em PDF com passo-a-passo para Windows (WSL2) e Ubuntu

**US 1.2 — Configuracao inicial via wizard**
- **Como** Marcos, **quero** um wizard de configuracao inicial **para que** eu consiga definir o basico (senha admin, pasta monitorada, modelo LLM) sem editar arquivos de configuracao.
- **Criterios de Aceite:**
  - [ ] Wizard acessivel no primeiro acesso via navegador
  - [ ] Permite definir: senha do admin, caminho da watch folder, escolha do modelo LLM (local/cloud)
  - [ ] Grava configuracoes e reinicia servicos automaticamente
  - [ ] Nao exibe wizard apos configuracao inicial (apenas via reset)

**US 1.3 — Monitoramento de servicos**
- **Como** Marcos, **quero** ver o status de cada servico no painel admin **para que** eu saiba rapidamente se algo parou de funcionar.
- **Criterios de Aceite:**
  - [ ] Painel admin mostra status (verde/vermelho) de: OpenSearch, Ollama/LLM, Langflow, API Backend
  - [ ] Mostra uso de disco e quantidade de documentos indexados
  - [ ] Alerta visual quando algum servico esta fora do ar

---

### Epico 2: Ingestao de Documentos

> *Como Ana (Paralegal), quero subir documentos facilmente e ver que foram processados corretamente.*

**US 2.1 — Upload via interface web**
- **Como** Ana, **quero** arrastar arquivos para a interface **para que** eu possa subir documentos sem complicacao.
- **Criterios de Aceite:**
  - [ ] Drag-and-drop funciona para PDF, DOCX, TXT e HTML
  - [ ] Upload de ate 50 arquivos simultaneos
  - [ ] Barra de progresso individual por arquivo
  - [ ] Feedback de status: Enviado → Processando → Indexado / Erro

**US 2.2 — Preenchimento de metadados**
- **Como** Ana, **quero** preencher cliente, tipo de documento e area do direito **para que** os advogados possam filtrar nas buscas.
- **Criterios de Aceite:**
  - [ ] Formulario de metadados exibido apos upload (ou acessivel na lista de documentos)
  - [ ] Campos: cliente, numero do processo, tipo de documento (dropdown), data, autor, tags, area
  - [ ] Edicao em lote para multiplos documentos selecionados
  - [ ] Sugestao automatica de tipo de documento com base no conteudo

**US 2.3 — Watch Folder**
- **Como** Ana, **quero** colocar arquivos em uma pasta do servidor e eles serem processados automaticamente **para que** eu possa usar o scanner como sempre fiz.
- **Criterios de Aceite:**
  - [ ] Pasta configuravel via painel admin
  - [ ] Novos arquivos sao detectados em ate 60 segundos
  - [ ] Arquivo processado e movido para subpasta `/processados`
  - [ ] Arquivo com erro e movido para subpasta `/erros` com log

**US 2.4 — OCR para documentos escaneados**
- **Como** Dra. Camila, **quero** que documentos escaneados tambem sejam pesquisaveis **para que** eu nao perca acesso a documentos antigos digitalizados.
- **Criterios de Aceite:**
  - [ ] OCR (Tesseract) ativado automaticamente quando extracao de texto retorna < 50 chars/pagina
  - [ ] Indicador visual "OCR" no documento na lista
  - [ ] Documentos com confianca OCR < 60% sao sinalizados com aviso de qualidade
  - [ ] Idioma padrao: Portugues

**US 2.5 — Deduplicacao**
- **Como** Ana, **quero** ser avisada se estou subindo um documento que ja existe **para que** eu nao polua o acervo com duplicatas.
- **Criterios de Aceite:**
  - [ ] Hash SHA-256 comparado no upload — documento identico e rejeitado com mensagem clara
  - [ ] Documentos com >90% de similaridade textual geram aviso (nao bloqueiam)
  - [ ] Link para o documento existente e exibido no aviso

---

### Epico 3: Motor de Busca / RAG

> *Como Dra. Camila (Advogada), quero fazer perguntas em linguagem natural e receber respostas com citacoes dos documentos do escritorio.*

**US 3.1 — Busca hibrida**
- **Como** Dra. Camila, **quero** buscar tanto por termos exatos quanto por significado **para que** eu encontre documentos relevantes mesmo sem lembrar as palavras exatas.
- **Criterios de Aceite:**
  - [ ] Busca combina BM25 (keyword) e kNN (vetorial)
  - [ ] Resultados rankeados por score combinado (alpha configuravel)
  - [ ] Termos exatos (ex: numero de processo) retornam match direto
  - [ ] Buscas semanticas (ex: "clausula de rescisao") retornam resultados relevantes

**US 3.2 — Respostas com citacoes**
- **Como** Dra. Camila, **quero** que toda resposta venha com referencia ao documento e pagina de origem **para que** eu possa verificar a informacao antes de usar.
- **Criterios de Aceite:**
  - [ ] Toda resposta inclui: titulo do documento, pagina/secao, snippet do trecho relevante
  - [ ] Citacoes sao clicaveis e abrem o documento no ponto citado
  - [ ] Minimo 1 e maximo 5 fontes por resposta
  - [ ] Score de confianca visivel no painel de fontes

**US 3.3 — Filtros por metadados**
- **Como** Dra. Camila, **quero** filtrar minha busca por tipo de documento, cliente ou periodo **para que** os resultados sejam mais precisos.
- **Criterios de Aceite:**
  - [ ] Filtros acessiveis via icone de funil no chat
  - [ ] Filtros disponiveis: tipo de documento, area do direito, cliente, periodo (de/ate), tags
  - [ ] Filtros persistem durante a conversa (ate serem limpos)
  - [ ] Mensagem do sistema indica quais filtros estao ativos

**US 3.4 — Prompt Templates**
- **Como** Dra. Camila, **quero** usar templates prontos (resumo, minuta, Q&A, checklist) **para que** eu tenha respostas estruturadas para tarefas comuns.
- **Criterios de Aceite:**
  - [ ] 4 templates disponiveis: Resumo, Minutar, Pergunta & Resposta, Checklist
  - [ ] Botoes de template acima do campo de input
  - [ ] Template ajusta o prompt de sistema e o formato da resposta
  - [ ] Cada template tem instrucao clara de uso em tooltip

**US 3.5 — Recusa quando nao ha evidencia**
- **Como** Dr. Ricardo, **quero** que o sistema se recuse a responder se nao tiver certeza **para que** ninguem use informacao inventada.
- **Criterios de Aceite:**
  - [ ] Se nenhum documento retornado tiver score acima do threshold, sistema recusa com mensagem padrao
  - [ ] Mensagem de recusa sugere reformular a pergunta ou verificar se documentos relevantes foram indexados
  - [ ] O sistema nunca gera informacao que nao esteja nos documentos recuperados
  - [ ] Log de recusas para analise posterior

---

### Epico 4: Interface Web

> *Como usuario do sistema, quero uma interface simples e intuitiva que me permita consultar, gerenciar documentos e administrar o sistema.*

**US 4.1 — Tela de Login**
- **Como** usuario, **quero** fazer login com usuario e senha **para que** apenas pessoas autorizadas acessem o sistema.
- **Criterios de Aceite:**
  - [ ] Login com usuario e senha
  - [ ] Opcao "Lembrar-me" (JWT 7 dias)
  - [ ] Mensagem de erro clara para credenciais invalidas
  - [ ] Apenas admin cria usuarios (sem auto-cadastro)

**US 4.2 — Tela de Chat**
- **Como** Dra. Camila, **quero** uma tela de chat com minhas conversas, a area de perguntas e as fontes citadas **para que** eu tenha tudo que preciso em uma unica tela.
- **Criterios de Aceite:**
  - [ ] Layout em 3 paineis: conversas (esquerda), chat (centro), fontes (direita)
  - [ ] Historico de conversas persistente por usuario
  - [ ] Indicador "processando" com tempo estimado
  - [ ] Feedback por resposta (polegar cima/baixo)
  - [ ] Responsivo para tablet (paineis colapsam)

**US 4.3 — Tela de Documentos**
- **Como** Ana, **quero** ver todos os documentos do acervo, seus status e poder gerencia-los **para que** eu mantenha o acervo organizado.
- **Criterios de Aceite:**
  - [ ] Lista paginada com busca e filtros (tipo, area, cliente, status, data)
  - [ ] Status visivel: pendente, processando, indexado, erro, ocr
  - [ ] Acoes: visualizar, editar metadados, reprocessar, excluir
  - [ ] Upload integrado na mesma tela

**US 4.4 — Tela de Admin**
- **Como** Dr. Ricardo, **quero** controlar quem acessa o sistema e ver o que foi consultado **para que** eu mantenha a governanca do escritorio.
- **Criterios de Aceite:**
  - [ ] CRUD de usuarios com atribuicao de perfil (admin, advogado, paralegal, leitura)
  - [ ] Controle de acesso por area do direito ou cliente
  - [ ] Audit log: quem perguntou o que, quando, quais documentos foram acessados
  - [ ] Configuracoes do sistema acessiveis apenas para admin

---

### Epico 5: Bot Telegram

> *Como Dra. Camila, quero consultar o acervo pelo celular quando estou em audiencia ou fora do escritorio.*

**US 5.1 — Autenticacao do bot**
- **Como** Dra. Camila, **quero** vincular meu Telegram ao meu usuario do Acervus **para que** minhas consultas sejam seguras e rastreavies.
- **Criterios de Aceite:**
  - [ ] Comando `/start` solicita token de autenticacao
  - [ ] Token gerado na interface web, vinculado ao usuario
  - [ ] Sessao ativa por 30 dias (renovavel)
  - [ ] Consultas via Telegram aparecem no audit log

**US 5.2 — Consulta via Telegram**
- **Como** Dra. Camila, **quero** enviar perguntas por mensagem e receber respostas com citacoes **para que** eu possa pesquisar de qualquer lugar.
- **Criterios de Aceite:**
  - [ ] Mensagem de texto livre e processada como pergunta ao RAG
  - [ ] Resposta inclui citacoes simplificadas (titulo + pagina)
  - [ ] Resposta limitada a 4096 caracteres
  - [ ] Mesma politica anti-alucinacao do chat web

**US 5.3 — Resumo de documento**
- **Como** Dra. Camila, **quero** pedir resumo de um documento especifico pelo Telegram **para que** eu possa revisar rapidamente antes de uma audiencia.
- **Criterios de Aceite:**
  - [ ] `/resumo <doc_id>` gera resumo do documento especificado
  - [ ] Se doc_id invalido, retorna mensagem de erro clara
  - [ ] Resumo segue mesmo formato do template "Resumo" da interface web

---

### Epico 6: Exportacao

> *Como Dra. Camila, quero exportar as respostas do Acervus para usar nas minhas pecas processuais.*

**US 6.1 — Exportar para PDF**
- **Como** Dra. Camila, **quero** exportar a resposta do chat em PDF **para que** eu possa anexar como referencia de pesquisa.
- **Criterios de Aceite:**
  - [ ] Botao "Exportar PDF" disponivel em cada resposta do chat
  - [ ] PDF inclui: resposta + citacoes completas + cabecalho com logo
  - [ ] Rodape: data/hora, usuario, marca d'agua "Verificar fontes originais"

**US 6.2 — Exportar para DOCX**
- **Como** Dra. Camila, **quero** exportar em DOCX editavel **para que** eu possa usar como base para peticoes.
- **Criterios de Aceite:**
  - [ ] Formato: Times New Roman 12pt, margens ABNT
  - [ ] Citacoes como notas de rodape
  - [ ] Editavel no Word/LibreOffice

**US 6.3 — Copiar com citacoes**
- **Como** Dra. Camila, **quero** copiar um trecho com a citacao formatada **para que** eu possa colar diretamente na peticao.
- **Criterios de Aceite:**
  - [ ] Botao "Copiar com citacao" no painel de fontes
  - [ ] Formato: `"[trecho]" (Fonte: [titulo], p. [pagina])`
  - [ ] Funciona com Ctrl+V no Word e no PJe

---

### Epico 7: Seguranca & LGPD

> *Como Dr. Ricardo, quero garantir que os dados dos clientes estejam protegidos e o escritorio esteja em conformidade com a LGPD.*

**US 7.1 — Controle de acesso (RBAC)**
- **Como** Dr. Ricardo, **quero** definir quem pode ver quais documentos **para que** informacoes confidenciais fiquem restritas.
- **Criterios de Aceite:**
  - [ ] 4 perfis: admin, advogado, paralegal, leitura
  - [ ] Filtro por area do direito e/ou cliente
  - [ ] Advogado so ve resultados de busca dos documentos que tem permissao
  - [ ] Admin ve tudo

**US 7.2 — Redacao de PII para LLM cloud**
- **Como** Dr. Ricardo, **quero** que dados pessoais sejam removidos antes de enviar para a nuvem **para que** informacoes sensiveis nao sejam expostas.
- **Criterios de Aceite:**
  - [ ] PII (nomes, CPF, RG, enderecos, telefones) detectados e substituidos por placeholders antes do envio ao LLM cloud
  - [ ] Resposta re-hidratada com os dados originais antes de exibir ao usuario
  - [ ] Funcionalidade ativa apenas quando LLM cloud esta configurado
  - [ ] Log de redacoes realizadas (sem os dados originais)

**US 7.3 — Audit Log**
- **Como** Dr. Ricardo, **quero** um registro completo de quem acessou o que **para que** eu possa demonstrar conformidade em caso de auditoria.
- **Criterios de Aceite:**
  - [ ] Toda consulta registra: usuario, timestamp, pergunta, documentos acessados
  - [ ] Todo upload/exclusao registra: usuario, timestamp, documento, acao
  - [ ] Log imutavel (append-only)
  - [ ] Retencao minima: 5 anos
  - [ ] Exportavel em CSV

**US 7.4 — Exclusao de dados (direito ao esquecimento)**
- **Como** admin, **quero** excluir completamente um documento e seus dados derivados **para que** o escritorio atenda a solicitacoes de exclusao da LGPD.
- **Criterios de Aceite:**
  - [ ] Exclusao remove: arquivo original, chunks, embeddings, referencias no indice
  - [ ] Confirmacao em duas etapas antes da exclusao
  - [ ] Registro no audit log (sem conteudo do documento)

---

### Epico 8: Operacao & Manutencao

> *Como Marcos (IT Admin), quero que o sistema seja facil de manter, atualizar e recuperar em caso de problemas.*

**US 8.1 — Backup automatizado**
- **Como** Marcos, **quero** que o sistema faca backup automatico **para que** eu possa restaurar em caso de falha.
- **Criterios de Aceite:**
  - [ ] Script de backup inclui: volumes Docker (OpenSearch data, configs, documentos originais)
  - [ ] Agendavel via cron (padrao: diario as 2h)
  - [ ] Rotacao automatica (manter ultimos 7 backups)
  - [ ] Instrucoes de restore documentadas

**US 8.2 — Atualizacao simplificada**
- **Como** Marcos, **quero** atualizar o sistema com um unico comando **para que** eu nao precise de suporte tecnico especializado.
- **Criterios de Aceite:**
  - [ ] `docker compose pull && docker compose up -d` atualiza todos os servicos
  - [ ] Dados persistidos nao sao perdidos na atualizacao
  - [ ] Release notes acessiveis no painel admin

**US 8.3 — Health check e alertas**
- **Como** Marcos, **quero** saber rapidamente se algum servico parou **para que** eu possa agir antes dos usuarios reclamarem.
- **Criterios de Aceite:**
  - [ ] Endpoint `/api/health` retorna JSON com status de cada servico
  - [ ] Painel admin mostra dashboard de saude
  - [ ] Opcao de notificacao por Telegram quando servico cai

---

## 6. Roadmap MVP (6 Semanas)

### Semana 1-2: Infraestrutura + Pipeline de Ingestao

| Item | Detalhamento | Entregavel |
|---|---|---|
| Docker Compose | Montar stack completa: OpenSearch, Langflow, Ollama, Backend API, Frontend | `docker-compose.yml` funcional |
| Health Check | Endpoint `/api/health` | Endpoint retornando status de todos os servicos |
| Pipeline de ingestao | Extracao (PDF/DOCX/TXT/HTML) → Normalizacao → Chunking → Embeddings → Indexacao | Script testavel com documentos de exemplo |
| Watch Folder | Monitoramento de pasta + processamento automatico | Pasta monitorada funcional |
| OCR | Tesseract integrado como fallback | PDFs escaneados processaveis |
| Metadados basicos | Schema de metadados no OpenSearch | Indices configurados |

**Marco:** Ingerir 100 documentos de teste e confirmar indexacao correta.

### Semana 3-4: Motor RAG + Chat UI

| Item | Detalhamento | Entregavel |
|---|---|---|
| Busca hibrida | BM25 + kNN no OpenSearch | Busca retornando resultados relevantes |
| RAG pipeline | Langflow flow: query → busca → prompt → LLM → resposta com citacoes | Flow testavel |
| Politica anti-alucinacao | System prompt + threshold de confianca + recusa | Comportamento validado com 20 perguntas de teste |
| Chat UI | Tela de chat com 3 paineis (conversas, chat, fontes) | Interface funcional |
| Login | Tela de login + JWT | Autenticacao basica |
| Filtros | Filtros por metadados na busca | Filtros funcionais no chat |

**Marco:** Demo funcional — perguntar sobre os 100 documentos e receber respostas com citacoes.

### Semana 5: Telegram Bot + Exportacao + Admin

| Item | Detalhamento | Entregavel |
|---|---|---|
| Telegram Bot | `/start`, `/help`, perguntas livres, `/resumo` | Bot funcional |
| Exportacao PDF/DOCX | Geracao de PDF e DOCX com citacoes | Botoes de exportacao no chat |
| Copiar com citacoes | Clipboard com formatacao | Botao funcional |
| Tela de Documentos | Lista, upload, metadados, status | Tela funcional |
| Tela de Admin | Usuarios, permissoes basicas, audit log | Painel admin basico |
| Templates | 4 prompt templates (Resumo, Minutar, Q&A, Checklist) | Templates acessiveis no chat |

**Marco:** Produto completo (MVP) rodando end-to-end.

### Semana 6: Polish, Seguranca, Testes & Guia de Deploy

| Item | Detalhamento | Entregavel |
|---|---|---|
| RBAC | Perfis de acesso + filtro por area/cliente | Permissoes funcionais |
| PII Redaction | Redacao de dados sensiveis antes de enviar para LLM cloud | Redacao testada |
| Testes | Testes de integracao: ingestao, busca, RAG, permissoes | Suite de testes passando |
| Performance | Otimizar para < 8s de resposta em hardware minimo | Benchmark documentado |
| Guia de Deploy | PDF passo-a-passo para Windows (WSL2) e Ubuntu | Documento completo |
| Backup script | Script de backup + instrucoes de restore | Script funcional |
| Wizard de setup | Configuracao inicial via navegador | Wizard funcional |

**Marco:** MVP pronto para piloto no primeiro escritorio.

---

## 7. Riscos & Mitigacoes

| # | Risco | Probabilidade | Impacto | Mitigacao |
|---|---|---|---|---|
| 1 | **Hardware fraco no cliente** — Mini-PC com 16GB RAM pode nao rodar LLM local com qualidade aceitavel | Alta | Alto | Oferecer dois modos: LLM local (Ollama com modelo menor, ex: Phi-3 / Mistral 7B quantizado) para hardware limitado e LLM cloud (Azure OpenAI com PII redaction) para melhor qualidade. Benchmark de hardware antes da instalacao. |
| 2 | **Documentos escaneados com baixa qualidade** — OCR falha em documentos antigos, amassados ou com carimbo | Alta | Medio | Tesseract com pre-processamento de imagem (binarizacao, deskew). Sinalizar documentos com OCR de baixa confianca. Oferecer opcao de reprocessamento manual. |
| 3 | **Latencia acima do aceitavel** — Tempo de resposta > 8s frustra usuarios | Media | Alto | Cache de embeddings de queries frequentes. Streaming de resposta (mostrar chunks conforme gerados). Modelo menor para hardware limitado. Pre-computar embeddings de documentos em horario ocioso. |
| 4 | **Alucinacao do LLM** — Sistema gera informacao que nao existe nos documentos | Media | Critico | Politica anti-alucinacao rigida (secao 10). Threshold de confianca. Recusa explicita quando nao ha evidencia. Feedback do usuario (polegar baixo) para identificar falhas. Review humano obrigatorio. |
| 5 | **Permissoes mal configuradas** — Advogado acessa documentos de cliente que nao deveria | Baixa | Critico | RBAC com filtro por area/cliente aplicado na camada de busca (nao apenas na UI). Testes de penetracao de permissoes. Audit log para rastreabilidade. |
| 6 | **Nao-conformidade com LGPD** — Tratamento inadequado de dados pessoais nos documentos | Media | Alto | PII redaction antes de enviar para LLM cloud. Funcionalidade de exclusao completa (documento + embeddings + chunks). Registro de finalidade de processamento. Consultoria juridica para validar compliance. |
| 7 | **Termos de servico de LLM cloud** — Dados enviados para OpenAI/Azure podem ser usados para treinamento | Baixa | Alto | Usar Azure OpenAI (Microsoft garante que dados nao sao usados para treinamento). Para OpenAI, verificar e documentar os termos vigentes. PII redaction como camada extra. LLM local como opcao padrao. |
| 8 | **Resistencia dos usuarios** — Advogados mais velhos nao adotam a ferramenta | Alta | Medio | Interface ultra-simples (chat). Treinamento presencial de 1 hora. "Campeao interno" (geralmente o associado mais jovem). Demonstrar ROI com caso real do escritorio na primeira semana. Bot Telegram como entrada de baixa friccao. |
| 9 | **Atualizacao de documentos** — Documentos atualizados geram versoes conflitantes no indice | Media | Medio | Versionamento simples (manter versoes anteriores acessiveis). Deduplicacao por hash. Flag "versao mais recente" para busca. |
| 10 | **Dependencia de profissional tecnico** — Marcos (IT meio-periodo) nao consegue manter o sistema | Media | Alto | Deploy e update com um unico comando. Wizard de configuracao. Health check com alertas via Telegram. Documentacao de troubleshooting. Suporte remoto incluso no primeiro ano. |

---

## 8. Estrategia de Go-to-Market (Interior SP)

### 8.1 Posicionamento

**Mensagem-chave:** *"Seus documentos, sua inteligencia, seu servidor. A IA que pesquisa o acervo do seu escritorio sem que nenhum dado saia de la."*

O posicionamento explora o perfil conservador do publico-alvo, transformando a objecao mais comum ("nao vou colocar meus dados na nuvem") em diferencial competitivo.

### 8.2 Estrategia de Piloto

**Fase 1 — Piloto gratuito (2 escritorios, 30 dias)**
- Selecionar 2 escritorios em Ribeirao Preto (1 medio, 1 pequeno)
- Instalacao presencial com acompanhamento semanal
- Ingestao do acervo real do escritorio
- Coleta intensiva de feedback e metricas
- Objetivo: gerar caso de sucesso documentado com numeros reais

**Fase 2 — Early Adopters (10 escritorios, 90 dias)**
- Preco promocional (50% de desconto no primeiro ano)
- Compromisso de participar de caso de estudo
- Suporte prioritario

**Fase 3 — Comercializacao aberta**
- Apos validacao com early adopters, abertura comercial

### 8.3 Modelo de Precificacao

#### Opcao A: Licenca On-Premise (recomendada para o perfil do publico)

| Plano | Escritorio | Preco Mensal | Inclui |
|---|---|---|---|
| **Starter** | Ate 5 usuarios, 5.000 docs | R$ 990/mes | Suporte por e-mail, atualizacoes |
| **Professional** | Ate 15 usuarios, 20.000 docs | R$ 1.990/mes | Suporte prioritario, treinamento remoto |
| **Enterprise** | Ate 30 usuarios, 50.000 docs | R$ 3.490/mes | Suporte dedicado, treinamento presencial, customizacoes |

- **Setup fee:** R$ 2.500 (instalacao, configuracao, ingestao inicial, treinamento de 2h)
- **Hardware nao incluso** — recomendacao de mini-PC (~R$ 3.500-5.000)

#### Opcao B: SaaS Hibrido (cloud opcional, para escritorios mais abertos)

- Mesmo preco + R$ 500/mes pelo custo de LLM cloud (Azure OpenAI)
- Dados continuam on-premise, apenas as queries vao para a nuvem (com PII redaction)

### 8.4 Demonstracao de ROI

**Calculo de referencia para escritorio de 10 advogados:**

| Metrica | Antes | Depois | Economia |
|---|---|---|---|
| Tempo de pesquisa/dia por advogado | 3 horas | 1 hora | 2 horas/dia |
| Valor-hora medio (interior SP) | R$ 150 | - | - |
| Economia diaria (10 advogados) | - | - | R$ 3.000/dia |
| Economia mensal (22 dias uteis) | - | - | **R$ 66.000/mes** |
| Custo Acervus (Professional) | - | - | R$ 1.990/mes |
| **ROI** | - | - | **33x** |

*Mesmo com reducao conservadora de 30% (em vez de 66%), o ROI fica em 10x.*

### 8.5 Canais de Aquisicao

| Canal | Acao | Prioridade |
|---|---|---|
| **OAB Subseccoes** | Parceria para palestras e workshops sobre "IA na advocacia com seguranca de dados". Presenca em eventos da OAB local (almoco da subseccao, semana do advogado). | Alta |
| **Indicacao de pilotos** | Programa de indicacao: escritorio que indica ganha 1 mes gratis | Alta |
| **Associacoes de advogados** | Parceria com associacoes locais (ex: Associacao dos Advogados de Ribeirao Preto) | Media |
| **LinkedIn regional** | Conteudo educativo sobre IA + privacidade para advogados do interior | Media |
| **Eventos presenciais** | Demonstracoes ao vivo em eventos juridicos regionais (CEJUS, congressos estaduais) | Media |
| **Seminarios de TI juridica** | Participacao em eventos como Fenalaw (posicionamento de nicho) | Baixa |

### 8.6 Abordagem Conservadora como Diferencial

O discurso comercial deve enfatizar:

1. **"Os dados nunca saem do seu escritorio"** — Frase repetida em todo material. O servidor fica fisicamente no escritorio, sob controle total do socio.
2. **"Compativel com o sigilo profissional (Art. 7 do Estatuto da OAB)"** — Conexao direta com a obrigacao etica do advogado.
3. **"Funciona sem internet"** — Para escritorios em cidades menores com internet instavel.
4. **"Verificavel — toda resposta tem fonte"** — Diferencial vs ChatGPT e similares.
5. **"Nao substitui o advogado"** — Complementar, nunca substitutivo. Respeita a expertise do profissional.

---

## 9. Metricas de Sucesso

### 9.1 Metricas de Produto

| Metrica | Como medir | Meta MVP (3 meses) | Meta 12 meses |
|---|---|---|---|
| **Reducao no tempo de pesquisa** | Comparar tempo medio de pesquisa antes/depois (questionario + logs) | Reducao de 40% | Reducao de 60% |
| **Tempo medio de resposta** | Log do sistema (timestamp pergunta → timestamp resposta completa) | < 8 segundos | < 5 segundos |
| **Adocao de usuarios** | Usuarios ativos semanais / usuarios cadastrados | 60% | 80% |
| **Volume de consultas** | Total de perguntas por usuario por dia | 5 consultas/usuario/dia | 10 consultas/usuario/dia |
| **Cobertura documental** | Documentos indexados / total de documentos do escritorio | 50% | 90% |
| **Precisao das citacoes** | Amostragem manual: citacao aponta para trecho relevante? | 85% | 95% |
| **Taxa de recusa (anti-alucinacao)** | Perguntas recusadas por falta de evidencia / total de perguntas | 10-20% (esperado) | 5-10% (mais docs = menos recusas) |
| **Satisfacao do usuario** | Polegar cima / (polegar cima + polegar baixo) | 75% | 90% |

### 9.2 Metricas de Negocio

| Metrica | Meta 6 meses | Meta 12 meses |
|---|---|---|
| **Escritorios ativos** | 5 | 20 |
| **MRR (Receita Mensal Recorrente)** | R$ 7.500 | R$ 35.000 |
| **Churn mensal** | < 5% | < 3% |
| **NPS** | > 40 | > 60 |
| **Custo de aquisicao (CAC)** | < R$ 5.000 | < R$ 3.000 |
| **Tempo de payback** | < 5 meses | < 3 meses |

### 9.3 Metricas Tecnicas

| Metrica | Meta |
|---|---|
| **Uptime** | > 99% (medido mensalmente) |
| **Taxa de erro de ingestao** | < 5% dos documentos |
| **Taxa de sucesso OCR** | > 80% dos documentos escaneados |
| **Tempo de ingestao por documento** | < 30 segundos (10 paginas) |
| **Uso de disco por 1.000 documentos** | < 10 GB (documentos + indice + embeddings) |

---

## 10. Politica Anti-Alucinacao

### 10.1 Principio Fundamental

> O Acervus.ai **nunca** deve apresentar como fato algo que nao esteja explicitamente presente nos documentos recuperados do acervo. Em caso de duvida, o sistema deve recusar responder. **Uma recusa e sempre preferivel a uma alucinacao.**

### 10.2 System Prompt

```
Voce e o Acervus, assistente de pesquisa juridica do escritorio.

REGRAS ABSOLUTAS:
1. Responda EXCLUSIVAMENTE com base nos documentos fornecidos no contexto abaixo.
2. SEMPRE cite a fonte: nome do documento, pagina e trecho relevante.
3. Se os documentos fornecidos NAO contiverem informacao suficiente para responder,
   diga: "Nao encontrei informacao suficiente no acervo para responder com seguranca.
   Sugiro reformular a pergunta ou verificar se os documentos relevantes ja foram indexados."
4. NUNCA invente, extrapole ou complete informacoes alem do que esta nos documentos.
5. NUNCA cite jurisprudencia, artigos de lei ou doutrina que NAO estejam nos documentos
   fornecidos, mesmo que voce "saiba" que existem.
6. Se a pergunta for sobre algo que exige julgamento profissional (ex: "devo entrar com
   essa acao?"), responda com as informacoes encontradas e SEMPRE finalize com:
   "Esta e uma analise baseada nos documentos do acervo. A decisao final cabe ao
   advogado responsavel."
7. Voce e um assistente de PESQUISA, nao um advogado. Nunca de conselhos juridicos.

FORMATO DE RESPOSTA:
- Resposta clara e estruturada
- Citacoes no final, no formato:
  [1] Documento: {titulo} | Pagina: {pagina} | Trecho: "{snippet}"
```

### 10.3 Retrieval Prompt (Query para o RAG)

```
Dada a pergunta do usuario abaixo, busque os documentos mais relevantes no acervo.

Pergunta: {user_query}

Filtros ativos: {metadata_filters}

Retorne os top {k} documentos mais relevantes, incluindo:
- Titulo do documento
- Pagina(s) relevante(s)
- Trecho(s) exato(s) que respondem a pergunta (copie o texto original, nao parafrasei)
- Score de relevancia (0 a 1)

Se nenhum documento tiver score acima de {confidence_threshold}, retorne lista vazia.
```

### 10.4 Regras de Recusa

| Cenario | Comportamento |
|---|---|
| Nenhum documento retornado com score >= threshold | Recusar. Mensagem: "Nao encontrei documentos suficientes..." |
| Documentos retornados, mas nenhum responde diretamente a pergunta | Recusar. Mensagem: "Encontrei documentos relacionados, mas nenhum responde diretamente sua pergunta. Documentos possivelmente relevantes: [lista]" |
| Pergunta requer conhecimento externo ao acervo | Recusar. Mensagem: "Essa pergunta requer informacoes que nao estao no acervo do escritorio. Consulte fontes externas." |
| Pergunta solicita opiniao ou aconselhamento juridico | Responder com dados do acervo + disclaimer: "A decisao final cabe ao advogado responsavel." |
| Pergunta ambigua ou muito ampla | Pedir clarificacao: "Sua pergunta pode ter varias interpretacoes. Voce quis dizer: (a)... (b)... (c)...?" |

### 10.5 Logica de Threshold de Confianca

```python
# Configuracao de thresholds (ajustaveis no painel admin)
CONFIDENCE_CONFIG = {
    "retrieval_min_score": 0.35,      # Score minimo para um documento ser considerado
    "retrieval_top_k": 10,            # Documentos recuperados na busca
    "generation_min_docs": 1,         # Minimo de docs acima do threshold para gerar resposta
    "generation_max_docs": 5,         # Maximo de docs enviados ao LLM
    "high_confidence_threshold": 0.7, # Acima disso: resposta direta
    "medium_confidence_threshold": 0.5, # Entre medium e high: resposta com ressalva
    "low_confidence_threshold": 0.35,  # Abaixo disso: recusa
}

def evaluate_confidence(retrieved_docs):
    """
    Avalia a confianca dos documentos recuperados e decide o comportamento.
    """
    # Filtrar documentos abaixo do score minimo
    valid_docs = [d for d in retrieved_docs if d.score >= CONFIDENCE_CONFIG["retrieval_min_score"]]

    if len(valid_docs) < CONFIDENCE_CONFIG["generation_min_docs"]:
        return {
            "action": "REFUSE",
            "message": "Nao encontrei documentos suficientes no acervo para responder com seguranca.",
            "docs": []
        }

    max_score = max(d.score for d in valid_docs)

    if max_score >= CONFIDENCE_CONFIG["high_confidence_threshold"]:
        return {
            "action": "ANSWER",
            "confidence": "high",
            "docs": valid_docs[:CONFIDENCE_CONFIG["generation_max_docs"]]
        }
    elif max_score >= CONFIDENCE_CONFIG["medium_confidence_threshold"]:
        return {
            "action": "ANSWER_WITH_CAVEAT",
            "confidence": "medium",
            "message": "Encontrei informacoes possivelmente relevantes, mas com confianca moderada.",
            "docs": valid_docs[:CONFIDENCE_CONFIG["generation_max_docs"]]
        }
    else:
        return {
            "action": "REFUSE",
            "message": "Os documentos encontrados nao tem relevancia suficiente para uma resposta segura.",
            "docs": []
        }
```

### 10.6 Monitoramento de Alucinacoes

| Mecanismo | Descricao |
|---|---|
| **Feedback do usuario** | Polegar baixo registra a resposta para revisao humana |
| **Sampling automatico** | 5% das respostas sao verificadas automaticamente: snippet citado vs. texto real do documento |
| **Dashboard de qualidade** | Painel admin com: taxa de recusa, taxa de polegar baixo, respostas flagadas |
| **Review semanal** | Processo recomendado: socio revisa 10 respostas aleatoriamente por semana no primeiro mes |

---

## Anexo: Glossario

| Termo | Definicao |
|---|---|
| **RAG** | Retrieval-Augmented Generation — tecnica de IA que busca documentos relevantes antes de gerar uma resposta |
| **LLM** | Large Language Model — modelo de inteligencia artificial para processamento de linguagem natural |
| **Embedding** | Representacao vetorial (numerica) do texto, usada para busca por similaridade semantica |
| **BM25** | Algoritmo classico de busca por palavras-chave, usado em motores de busca tradicionais |
| **kNN** | k-Nearest Neighbors — busca por vizinhos mais proximos no espaco vetorial |
| **Chunking** | Processo de dividir documentos grandes em trechos menores para indexacao e busca |
| **OCR** | Optical Character Recognition — tecnologia para extrair texto de imagens/PDFs escaneados |
| **PII** | Personally Identifiable Information — dados pessoais identificaveis |
| **LGPD** | Lei Geral de Protecao de Dados (Lei 13.709/2018) |
| **On-premise** | Software instalado e executado em servidor local do cliente (nao na nuvem) |
| **Docker Compose** | Ferramenta para definir e executar aplicacoes multi-container |
| **OpenSearch** | Motor de busca e analise open-source (fork do Elasticsearch) |
| **Ollama** | Ferramenta para executar LLMs localmente |
| **Langflow** | Plataforma visual para construcao de pipelines de IA |

---

> **Proximo passo:** Validar esta especificacao com stakeholders e iniciar Sprint 1 (Infraestrutura + Ingestao).
