#!/bin/bash
# ============================================
# acervuz.ia demo - bootstrap da EC2
# ============================================
# Roda 1x quando a instancia sobe pela primeira vez.
# Instala Docker, Docker Compose plugin, Caddy e prepara /opt/acervuz.
# Logs: /var/log/cloud-init-output.log
# ============================================
set -euxo pipefail

# --- pacotes base ---
dnf update -y
dnf install -y docker git jq tar gzip

# --- Docker Compose v2 (plugin) ---
mkdir -p /usr/libexec/docker/cli-plugins
COMPOSE_VERSION="v2.27.0"
curl -fsSL "https://github.com/docker/compose/releases/download/${COMPOSE_VERSION}/docker-compose-linux-x86_64" \
  -o /usr/libexec/docker/cli-plugins/docker-compose
chmod +x /usr/libexec/docker/cli-plugins/docker-compose

systemctl enable --now docker
usermod -aG docker ec2-user

# --- Caddy (binario oficial - COPR nao tem build pra AL2023) ---
CADDY_VERSION="2.8.4"
curl -fsSL "https://github.com/caddyserver/caddy/releases/download/v${CADDY_VERSION}/caddy_${CADDY_VERSION}_linux_amd64.tar.gz" \
  -o /tmp/caddy.tar.gz
tar -xzf /tmp/caddy.tar.gz -C /tmp caddy
install -m 0755 /tmp/caddy /usr/local/bin/caddy
rm -f /tmp/caddy.tar.gz /tmp/caddy

# user/group caddy
getent group caddy >/dev/null || groupadd --system caddy
getent passwd caddy >/dev/null || useradd --system --gid caddy \
  --create-home --home-dir /var/lib/caddy \
  --shell /usr/sbin/nologin --comment "Caddy web server" caddy

mkdir -p /etc/caddy /var/log/caddy
chown -R caddy:caddy /var/log/caddy

# Caddyfile placeholder (deploy.sh sobrescreve depois)
cat > /etc/caddy/Caddyfile <<'EOF'
:80 {
  respond "Caddy ativo - aguardando deploy."
}
EOF

# systemd unit (oficial do Caddy)
cat > /etc/systemd/system/caddy.service <<'EOF'
[Unit]
Description=Caddy
Documentation=https://caddyserver.com/docs/
After=network.target network-online.target
Requires=network-online.target

[Service]
Type=notify
User=caddy
Group=caddy
ExecStart=/usr/local/bin/caddy run --environ --config /etc/caddy/Caddyfile
ExecReload=/usr/local/bin/caddy reload --config /etc/caddy/Caddyfile --force
TimeoutStopSec=5s
LimitNOFILE=1048576
PrivateTmp=true
ProtectSystem=full
AmbientCapabilities=CAP_NET_BIND_SERVICE

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now caddy

# --- estrutura de diretorios da app ---
mkdir -p /opt/acervuz/{app,data/uploads,data/watch,caddy}
chown -R ec2-user:ec2-user /opt/acervuz

# --- sysctl pra OpenSearch (vm.max_map_count) ---
echo "vm.max_map_count=262144" > /etc/sysctl.d/99-opensearch.conf
sysctl -p /etc/sysctl.d/99-opensearch.conf

# --- marker de bootstrap concluido ---
echo "$(date -u +%FT%TZ) bootstrap concluido" > /opt/acervuz/.bootstrapped
