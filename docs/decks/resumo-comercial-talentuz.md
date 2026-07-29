---
title: acervuz.ia — resumo comercial para pitch
subtitle: IA sobre os documentos internos da empresa, com fonte sempre
audience: Decisor de RH na Talentuz (piloto)
purpose: Base para pitch de venda / fechamento de piloto pago
tone: Direto, pragmático, sem juridiquês (produto aqui é genérico, não jurídico)
brand: acervuz.ia
date: 2026
---

# Resumo comercial — acervuz.ia (versão RH / Talentuz)

> **Tese central:** o RH já escreveu tudo isso — política de férias, manual do
> colaborador, norma de home office, tabela de benefícios. O problema é que
> ninguém lembra onde, e o time de RH vira central de dúvida repetida. O
> **acervuz.ia** transforma esses documentos numa IA que responde com a
> política e a página exata — sem que um único documento saia do servidor da
> empresa.

---

## 1. A dor

- Colaborador pergunta pro RH a mesma dúvida todo mês: "quantos dias de
  home office eu tenho?", "como funciona o reembolso médico?", "qual o prazo
  de aviso prévio?"
- Cada resposta certa já está escrita em algum PDF/Word de política interna —
  só que ninguém tem tempo de procurar, e o RH vira suporte manual de busca.
- Alternativa mais comum hoje (colar tudo no ChatGPT) tem dois problemas
  sérios: **inventa resposta** quando não sabe, e **manda dado interno da
  empresa** (às vezes sensível — saúde, salário, avaliação) pra fora, sem
  controle.

## 2. A solução

- Plataforma de IA **on-premise** (roda no servidor da empresa, dado não sai
  de lá) — mesmo motor usado por escritórios de advocacia, adaptado pra
  RH: sem jargão jurídico, RAG puro sobre os documentos da empresa.
- Sobe os documentos (políticas, manual do colaborador, normas internas).
- Colaborador ou RH pergunta em português normal, no chat.
- Resposta vem citando o documento e a página exata.
- **Se não tem a resposta no material carregado, ela diz que não sabe — não
  inventa.**

## 3. Por que isso importa especificamente pra RH

- Documento de RH costuma ter dado sensível (saúde, remuneração, avaliação de
  desempenho) — LGPD trata isso como dado sensível/pessoal com regras mais
  rígidas. Rodar em serviço de nuvem genérico (ChatGPT direto, por exemplo)
  é zona de risco.
- On-premise resolve isso na largada: nada sai do servidor da própria empresa.
- Reduz volume de dúvida repetida chegando pro time de RH por e-mail/Slack —
  libera tempo pra trabalho que não é "onde está o documento X".

## 4. Como funciona, na prática

```
1. Empresa sobe os PDFs/Word de política interna (em lote ou aos poucos)
2. acervuz.ia lê, organiza e indexa — em segundos por documento
3. Colaborador pergunta no chat:
   "quantos dias de home office eu tenho por semana?"
4. Resposta:
   - Explicação direta, em linguagem simples
   - Cita: "Política de Trabalho Remoto 2026.pdf, página 3"
5. Quem recebeu a resposta confere a fonte. Confiança total.
```

## 5. Diferencial frente ao que existe hoje

| Alternativa | Por que não resolve |
|---|---|
| Intranet / pasta compartilhada | Acha arquivo, não acha resposta dentro dele |
| ChatGPT direto | Inventa política que não existe; dado sensível sai da empresa |
| RH respondendo manualmente | Não escala, consome hora de gente cara pra pergunta repetida |
| **acervuz.ia** | Responde com a política certa, cita a fonte, fica dentro da empresa |

## 6. Modelo de piloto sugerido

- **Piloto pago, escopo pequeno**: ingestão dos documentos de RH já
  existentes (política, manual, normas), acesso pra um grupo controlado de
  usuários, suporte direto durante o teste.
- Sem mensalidade por usuário — modelo de licença, não SaaS por assento.
- Meta do piloto: reduzir tempo de resposta a dúvida de política interna e
  reduzir volume de pergunta repetida chegando no RH.

## 7. Próximos passos

1. Levantar quais documentos de RH entram no piloto (política de férias,
   manual do colaborador, normas de benefícios, etc.)
2. Definir grupo de teste (quantos usuários, qual área)
3. Calibrar número comercial do piloto pro tamanho da Talentuz
4. Rodar o piloto com prazo definido e critério claro de sucesso

---

## Notas (não vão pro pitch)

- Ainda não temos número de ROI calculado especificamente pra RH (o cálculo
  do deck jurídico — horas de advogado buscando peça — não se aplica direto
  aqui). Antes de prometer número de economia, vale perguntar pra Talentuz
  quantas dúvidas de política o RH deles recebe por mês, pra montar uma conta
  real em vez de estimativa genérica.
- Produto técnico já está rodando em instância separada de teste
  (`talentuz.acervuz.ia.br`, perfil `generico` — sem as ferramentas
  jurídicas, RAG puro).
- Ver [[deck-comercial-escritorios]] pra estrutura de pitch mais completa
  (slide a slide, script, objeções) — esse resumo é a base de conteúdo, não
  o roteiro de apresentação inteiro.
