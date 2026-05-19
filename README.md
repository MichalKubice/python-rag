# Python RAG Service

FastAPI service implementing retrieval-augmented generation via LangChain 1.x +
Pinecone. Tenant isolation via Pinecone namespaces; LCEL chain for retrieval +
generation with citations.

## Run

1. **Prereq:** Pinecone index exists with `dimension=1536, metric=cosine`
   (serverless `aws/us-east-1` recommended). `from_documents` does NOT
   auto-create the index.
2. Copy the env template and fill the required keys:
   ```
   cp .env.example .env
   ```
   Fill `OPENAI_API_KEY`, `PINECONE_API_KEY`, `INDEX_NAME`.
3. Install dependencies:
   ```
   uv sync
   ```
4. Start the service:
   ```
   uv run uvicorn app.main:app --reload
   ```
5. Open <http://localhost:8000/docs> for Swagger UI.
6. Place tenant docs in `api/data/tenants/<tenant_id>/` as `.md` or `.txt`.
7. Smoke test (service must already be running):
   ```
   bash smoke.sh
   ```

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/rag/index/{tenant_id}` | Ingest tenant docs |
| POST | `/rag/query` | Query w/ retrieval + answer + citations |
| GET  | `/rag/status/{tenant_id}` | Namespace chunk count |
| POST | `/rag/cache/{tenant_id}/invalidate` | Clear cached responses |
| GET  | `/health` | Liveness |

## Environment

See `.env.example`. Required: `OPENAI_API_KEY`, `PINECONE_API_KEY`,
`INDEX_NAME`. Defaults applied for `TENANT_DATA_DIR`, `CHUNK_SIZE`,
`CHUNK_OVERLAP`, `PORT`, `CORS_ORIGINS`, `LOG_LEVEL`, `EMBEDDING_MODEL`,
`OPENAI_MODEL`.

## Notes

- Cache is in-process (worker-local, TTL 5 min). Restart drops it.
- Ingest awaits inline (v1). Large corpora should switch to BackgroundTasks
  + 202.
- Embedding model is pinned to `text-embedding-3-small` (1536-dim) — index
  dimension must match.
