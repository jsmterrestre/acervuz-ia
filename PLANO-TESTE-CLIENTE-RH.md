# Plano — Teste piloto com cliente de RH

## Objetivo
Testar o acervuz.ia com um possível cliente de RH, sem perder ou misturar os
documentos da demo jurídica (Almeida & Prado) e sem gastar infra nova.

## Decisão
Reaproveitar a infraestrutura de "segunda instância" que já existe no repo
(`docker-compose.client.yml` + `.env.client.example`), rodando na MESMA EC2
da demo, com dados separados (índice de busca e banco próprios). Não criar
nada novo — só ativar o que já está no código.

## Por que não é só reiniciar/reaproveitar a instância atual
- Os documentos do advogado não ficam no container, ficam em disco (`./data`
  + índice OpenSearch) — reiniciar o container não apaga nada.
- Mas reaproveitar a MESMA base de dados pro RH mistura os documentos: o
  chat do RH ia puxar peça jurídica junto, e doc de RH ia poluir a demo do
  advogado depois.
- Rodar uma segunda "gaveta" isolada evita isso sem precisar de
  backup/restore manual toda vez que for testar algo novo.

## Custo
- Zero custo de infra nova: mesma EC2 (US$70/mês já pago), mesmo
  OpenSearch, sem domínio novo.
- Único custo é uso de API (OpenAI) proporcional ao teste — centavos.
- Atenção: RAM da EC2 (t3.large, 8GB) fica mais apertada rodando as duas
  instâncias ao mesmo tempo (principal já aloca até ~5.7G, a segunda soma
  +1.5G). Ok pra teste pontual; reavaliar se virar uso pesado simultâneo
  constante (pode exigir upgrade de instância).

## Passo a passo pra ativar o teste
1. Na EC2: `cp .env.client.example .env.client`
2. Editar no `.env.client`:
   - `OPENSEARCH_INDEX_PREFIX` — prefixo novo e exclusivo pro RH (garante
     índice separado do jurídico)
   - `DOMAIN_PROFILE=generico` (desliga prompt jurídico e a calculadora de
     progressão de pena)
3. Subir a segunda instância:
   ```bash
   docker compose -p acervuz-client -f docker-compose.client.yml \
     --env-file .env.client up -d --build
   ```
4. Acessar via `http://<IP-da-EC2>:3010` pra testar/demo. Não precisa de
   domínio nem HTTPS nessa fase — é só pra teste/call com o prospect.

## Se o cliente fechar (uso real, não só teste)
Só nesse ponto vale investir em:
- Registro DNS pro subdomínio `cliente.acervuz.ia.br` (gratuito, é
  subdomínio do domínio que já é registrado, não é domínio novo)
- Descomentar o bloco já escrito em `infrastructure/Caddyfile` (linhas
  65–105) e recarregar o Caddy (`sudo systemctl reload caddy`)
- `deploy.sh` hoje não envia `.env.client` sozinho — copiar manualmente via
  `scp` (documentado em `infrastructure/README.md`)
- Rótulo "Advogado" no admin
  (`src/frontend/src/components/admin/users-tab.tsx`) ainda é hardcoded
  pro jurídico — ajustar se o cliente for ver essa tela

## Status
Ainda não executado. Retomar por aqui na próxima sessão.
