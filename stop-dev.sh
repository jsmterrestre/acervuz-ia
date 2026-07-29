#!/bin/bash
# ============================================
# Acervus.ai - Stop Dev Environment
# ============================================

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Parando Acervus.ai..."

# Stop backend
if [ -f "$PROJECT_DIR/.backend.pid" ]; then
  kill $(cat "$PROJECT_DIR/.backend.pid") 2>/dev/null
  rm "$PROJECT_DIR/.backend.pid"
  echo "  Backend parado"
fi

# Stop frontend
if [ -f "$PROJECT_DIR/.frontend.pid" ]; then
  kill $(cat "$PROJECT_DIR/.frontend.pid") 2>/dev/null
  rm "$PROJECT_DIR/.frontend.pid"
  echo "  Frontend parado"
fi

# Stop OpenSearch
docker rm -f acervus-opensearch 2>/dev/null && echo "  OpenSearch parado"

echo "Tudo parado."
