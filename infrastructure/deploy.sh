#!/usr/bin/env bash
# ============================================
# acervuz.ia — deploy na EC2
# ============================================
# Uso (na sua máquina local):
#   ./infrastructure/deploy.sh <IP_DA_EC2>
#
# Pré-requisitos:
#   - terraform apply já rodado (você tem o IP)
#   - chave SSH correspondente à ssh_public_key carregada no agent (ssh-add)
#   - .env.production preparado (veja infrastructure/README.md)
# ============================================
set -euo pipefail

if [[ $# -lt 1 ]]; then
	echo "uso: $0 <IP_DA_EC2>" >&2
	exit 1
fi

EC2_IP="$1"
SSH_USER="ec2-user"
REMOTE_DIR="/opt/acervuz/app"
LOCAL_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "→ Aguardando bootstrap da EC2 concluir..."
until ssh -o StrictHostKeyChecking=accept-new "${SSH_USER}@${EC2_IP}" \
	'test -f /opt/acervuz/.bootstrapped' 2>/dev/null; do
	sleep 5
	echo "  ainda esperando..."
done
echo "✓ EC2 pronta"

echo "→ Sincronizando código (rsync)..."
rsync -az --delete \
	--exclude '.git' \
	--exclude 'node_modules' \
	--exclude '.next' \
	--exclude '__pycache__' \
	--exclude '.venv' \
	--exclude 'data/' \
	--exclude '.env' \
	--exclude '.frontend.pid' \
	--exclude '.backend.pid' \
	"${LOCAL_ROOT}/" "${SSH_USER}@${EC2_IP}:${REMOTE_DIR}/"

echo "→ Enviando .env.production como .env..."
if [[ ! -f "${LOCAL_ROOT}/.env.production" ]]; then
	echo "ERRO: ${LOCAL_ROOT}/.env.production não existe. Veja infrastructure/README.md" >&2
	exit 1
fi
scp "${LOCAL_ROOT}/.env.production" "${SSH_USER}@${EC2_IP}:${REMOTE_DIR}/.env"

echo "→ Instalando Caddyfile..."
scp "${LOCAL_ROOT}/infrastructure/Caddyfile" "${SSH_USER}@${EC2_IP}:/tmp/Caddyfile"
ssh "${SSH_USER}@${EC2_IP}" 'sudo mv /tmp/Caddyfile /etc/caddy/Caddyfile && sudo systemctl reload caddy'

echo "→ Build + up dos containers (com profile bot)..."
ssh "${SSH_USER}@${EC2_IP}" "cd ${REMOTE_DIR} && docker compose --profile bot pull && docker compose --profile bot up -d --build"

echo "→ Status:"
ssh "${SSH_USER}@${EC2_IP}" "cd ${REMOTE_DIR} && docker compose --profile bot ps"

echo
echo "✓ Deploy concluído"
echo "  → https://acervuz.ia.br (após DNS propagar)"
echo "  → ou: curl -k https://${EC2_IP}/api/health  (teste direto, ignora cert)"
