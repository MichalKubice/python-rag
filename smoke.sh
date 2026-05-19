#!/usr/bin/env bash
set -euo pipefail
BASE="${BASE:-http://localhost:8000}"
TENANT="${TENANT:-demo}"

echo "[1/5] /health"
curl -fsS "$BASE/health" | jq -e '.status == "ok"' >/dev/null

echo "[2/5] POST /rag/index/$TENANT"
curl -fsS -X POST "$BASE/rag/index/$TENANT" | jq -e '.status as $s | ($s == "READY" or $s == "EMPTY")' >/dev/null

echo "[3/5] GET /rag/status/$TENANT"
curl -fsS "$BASE/rag/status/$TENANT" | jq -e '.tenant_id' >/dev/null

echo "[4/5] POST /rag/query"
curl -fsS -X POST "$BASE/rag/query" -H 'Content-Type: application/json' \
  -d "{\"tenant_id\":\"$TENANT\",\"query\":\"What is in the documents?\",\"session_id\":\"smoke\"}" \
  | jq -e '.text | length > 0' >/dev/null

echo "[5/5] POST /rag/cache/$TENANT/invalidate"
curl -fsS -X POST "$BASE/rag/cache/$TENANT/invalidate" | jq -e '.tenant_id' >/dev/null

echo "SMOKE OK"
