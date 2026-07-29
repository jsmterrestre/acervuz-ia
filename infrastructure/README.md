# Deploy demo — acervuz.ia na AWS

Infra mínima pra subir o ambiente de prospecção em `acervuz.ia.br`.

## O que está aqui

```
infrastructure/
├── terraform/         # EC2 + EIP + SG + IAM (Bedrock + SSM)
├── Caddyfile          # Reverse proxy + HTTPS automático + basic auth
├── deploy.sh          # Sincroniza código e sobe os containers
└── README.md          # Este arquivo
```

## Pré-requisitos locais

- Terraform >= 1.5
- AWS CLI configurado com a conta **982534364015** (`aws configure`)
- Chave SSH (`~/.ssh/id_rsa.pub` ou similar)
- `rsync`, `ssh`, `scp`

## Passo a passo

### 1. Provisionar a EC2

```bash
cd infrastructure/terraform
cp terraform.tfvars.example terraform.tfvars

# edite terraform.tfvars:
#   - cole sua chave pública SSH em ssh_public_key
#   - (recomendado) restrinja ssh_allowed_cidrs ao seu IP/32

terraform init
terraform plan
terraform apply
```

Saída útil:
- `public_ip` — IP da EC2
- `dns_record_instructions` — texto pronto pra colar no Registro.br

**Custo:** ~US$ 75/mês (t3.large + EBS 50GB + EIP).

### 2. Apontar DNS no Registro.br

Pegue o IP do output:
```bash
terraform output public_ip
```

No painel do Registro.br, na zona `acervuz.ia.br`, crie **1 registro A**:

| Tipo | Nome | Valor                  | TTL |
|------|------|------------------------|-----|
| A    | www  | `<public_ip do output>` | 300 |

Propagação típica: 5–30 min. Confira com:
```bash
dig +short A acervuz.ia.br   # deve retornar a EIP
```

### 3. Preparar `.env.production`

Na raiz do repo (não commitar):

```bash
cp .env.example .env.production
```

Ajustes essenciais:

```bash
APP_ENV=production
APP_URL=https://acervuz.ia.br
FRONTEND_URL=https://acervuz.ia.br

# Senhas — TROCAR
APP_SECRET_KEY=$(openssl rand -hex 32)
JWT_SECRET=$(openssl rand -hex 32)
ADMIN_PASSWORD=<senha-forte>

# LLM/Embeddings
LLM_MODE=cloud
EMBEDDING_MODE=cloud

# Provider Bedrock virá na Fase 2. Por enquanto, OpenAI:
OPENAI_API_KEY=sk-...

# PII redaction (recomendado pra cliente jurídico)
PII_REDACTION_ENABLED=true
```

### 4. Configurar basic auth no Caddyfile

Gere um hash de senha:

```bash
ssh ec2-user@<IP> 'caddy hash-password'
# digite a senha duas vezes; copie o hash $2a$14$...
```

Edite `infrastructure/Caddyfile` substituindo `$2a$14$DEMO_PASSWORD_HASH_SUBSTITUIR_AQUI` pelo hash gerado.

Usuário padrão é `demo`. Pra trocar, ajuste a linha `basic_auth`.

### 5. Deploy

```bash
./infrastructure/deploy.sh <IP_DA_EC2>
```

O script:
1. Espera o bootstrap da EC2 terminar
2. Sincroniza código via rsync
3. Envia `.env.production` como `.env` no servidor
4. Atualiza Caddyfile e recarrega
5. `docker compose up -d --build`

### 6. Verificar

```bash
# Saúde da API
curl https://acervuz.ia.br/api/health -u demo:<senha>

# Logs no servidor
ssh ec2-user@<IP> 'cd /opt/acervuz/app && docker compose logs -f api'
```

## Operação

### Atualizar deploy após mudança de código
```bash
./infrastructure/deploy.sh <IP_DA_EC2>
```

### Acesso sem SSH (via SSM)
```bash
aws ssm start-session --target <instance_id> --region sa-east-1
```

### Derrubar tudo (cuidado — apaga EBS por causa de delete_on_termination=false; remova manualmente depois)
```bash
cd infrastructure/terraform
terraform destroy
```

## Segunda instância (cliente) na mesma EC2

Pra dar a um cliente um ambiente próprio (login, DB, uploads e índices
separados) sem custo extra de infra, sobe-se um segundo par api+web na mesma
máquina, compartilhando o OpenSearch da instância principal. Requer
`LLM_MODE=cloud` + `EMBEDDING_MODE=cloud` (API leve; embeddings locais não
cabem duas vezes na t3.large).

```bash
# 1. Na raiz do repo (local), preparar o env do cliente
cp .env.client.example .env.client
# editar: segredos, OPENSEARCH_INDEX_PREFIX exclusivo, domínio, DOMAIN_PROFILE

# 2. Deploy normal sincroniza o código; depois, na EC2:
ssh ec2-user@<IP>
cd /opt/acervuz/app
docker compose -p acervuz-client -f docker-compose.client.yml \
  --env-file .env.client up -d --build
```

> `deploy.sh` não envia `.env.client` — copie manualmente via
> `scp .env.client ec2-user@<IP>:/opt/acervuz/app/.env.client`.

3. DNS: registro A do subdomínio do cliente → mesma EIP.
4. Caddy: descomentar/ajustar o bloco da segunda instância no `Caddyfile`
   (portas 8010/3010) e recarregar (`sudo systemctl reload caddy`).

Isolamento: DB SQLite e uploads em `./data-client/`; índices OpenSearch por
`OPENSEARCH_INDEX_PREFIX`. Com `DOMAIN_PROFILE=generico` o chat opera como
RAG puro (sem prompt jurídico nem tools de execução penal).

## Próximos passos (não inclusos nesta fase)

- **Fase 2** — Adapter Bedrock no backend (`src/backend/app/llm/bedrock.py`) pra trocar OpenAI por Claude/Titan via IAM role da EC2 (sem chave de API).
- **Fase 3** — Script de seed do acervo demo Almeida & Prado (52 peças + 689 ementas) via API de upload.
- Backup automatizado do volume `opensearch-data` (snapshot diário do EBS).
- CloudWatch alarms (CPU, disco, healthcheck).
