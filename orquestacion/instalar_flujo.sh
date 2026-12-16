#!/bin/sh
# Importa la credencial y el flujo en n8n y lo publica.
set -eu
cd "$(dirname "$0")/.."
docker compose up -d n8n
until curl -sf http://localhost:5678/healthz/readiness >/dev/null; do sleep 2; done
docker compose exec -T n8n n8n import:credentials --input=/credenciales.json
docker compose exec -T n8n n8n import:workflow --input=/flujos/revisor_pr.json
docker compose exec -T n8n n8n publish:workflow --id=revisorPR0000001
docker compose restart n8n
until curl -sf http://localhost:5678/healthz/readiness >/dev/null; do sleep 2; done
echo "Listo: http://localhost:5678/form/revisar-pr"
