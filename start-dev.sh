#!/bin/bash
# ============================================
# Acervus.ai - Quick Start Local (Dev Mode)
# ============================================
set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

echo ""
echo "  Acervus.ai - Iniciando ambiente de desenvolvimento..."
echo ""

# 1. OpenSearch
if docker ps --format '{{.Names}}' | grep -q acervus-opensearch; then
  echo "[1/4] OpenSearch ja esta rodando"
else
  echo "[1/4] Subindo OpenSearch..."
  docker rm -f acervus-opensearch 2>/dev/null || true
  docker run -d --name acervus-opensearch \
    -p 9200:9200 \
    -e "discovery.type=single-node" \
    -e "plugins.security.disabled=true" \
    -e "OPENSEARCH_JAVA_OPTS=-Xms512m -Xmx512m" \
    -e "OPENSEARCH_INITIAL_ADMIN_PASSWORD=Acervus@2026!" \
    opensearchproject/opensearch:2.12.0
  echo "  Aguardando OpenSearch ficar pronto..."
  for i in $(seq 1 30); do
    if curl -s http://localhost:9200 2>/dev/null | grep -q cluster_name; then
      echo "  OpenSearch pronto!"
      break
    fi
    sleep 2
  done
fi

# 2. .env
if [ ! -f .env ]; then
  echo "[2/4] Criando .env a partir do .env.example..."
  cp .env.example .env
else
  echo "[2/4] .env ja existe"
fi

# 3. Backend
echo "[3/4] Subindo Backend (FastAPI) na porta 8000..."
cd "$PROJECT_DIR/src/backend"
if [ ! -d "$PROJECT_DIR/.venv" ]; then
  echo "  Criando virtualenv..."
  python3 -m venv "$PROJECT_DIR/.venv"
  source "$PROJECT_DIR/.venv/bin/activate"
  pip install -r requirements.txt
else
  source "$PROJECT_DIR/.venv/bin/activate"
fi

mkdir -p "$PROJECT_DIR/data/uploads" "$PROJECT_DIR/data/watch"

export DATABASE_URL="sqlite+aiosqlite:///$PROJECT_DIR/data/acervus.db"
export OPENSEARCH_HOST=localhost
export OPENSEARCH_PORT=9200
export UPLOAD_DIR="$PROJECT_DIR/data/uploads"
export WATCH_DIR="$PROJECT_DIR/data/watch"

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# 4. Frontend
echo "[4/4] Subindo Frontend (Next.js) na porta 3000..."
cd "$PROJECT_DIR/src/frontend"
if [ ! -d node_modules ]; then
  echo "  Instalando dependencias..."
  npm install
fi
npm run dev &
FRONTEND_PID=$!

# Salvar PIDs para o stop script
echo "$BACKEND_PID" > "$PROJECT_DIR/.backend.pid"
echo "$FRONTEND_PID" > "$PROJECT_DIR/.frontend.pid"

echo ""
echo "============================================"
echo "  Acervus.ai rodando!"
echo "============================================"
echo ""
echo "  Frontend:    http://localhost:3000"
echo "  API:         http://localhost:8000"
echo "  Swagger UI:  http://localhost:8000/docs"
echo "  OpenSearch:  http://localhost:9200"
echo ""
echo "  Login:"
echo "    Email: admin@acervus.local"
echo "    Senha: change-me"
echo ""
echo "  Para parar: ./stop-dev.sh"
echo "============================================"

wait
