import asyncio
import logging
import time

from app.models.requests import QueryRequest, QuerySettings
from app.models.responses import IndexResponse, QueryResponse, StatusResponse
from app.services.generation import build_prompt, make_fallback_response
from app.services.ingestion import IngestionService
from app.services.retrieval import build_rag_chain, chunks_to_citations

logger = logging.getLogger(__name__)


class QueryCache:
    def __init__(self, ttl_s: int = 300):
        self._store: dict[str, tuple[QueryResponse, float]] = {}
        self._ttl = ttl_s

    def get(self, tenant_id: str, query: str) -> QueryResponse | None:
        key = f"{tenant_id}:{query}"
        hit = self._store.get(key)
        if hit is None:
            return None
        resp, ts = hit
        if time.time() - ts < self._ttl:
            return resp
        del self._store[key]
        return None

    def set(self, tenant_id: str, query: str, resp: QueryResponse) -> None:
        self._store[f"{tenant_id}:{query}"] = (resp, time.time())

    def invalidate(self, tenant_id: str) -> None:
        prefix = f"{tenant_id}:"
        for k in [k for k in self._store if k.startswith(prefix)]:
            del self._store[k]


class RagService:
    def __init__(
        self,
        index,
        embeddings,
        llm,
        data_dir: str,
        chunk_size: int,
        chunk_overlap: int,
    ):
        self._index = index
        self._embeddings = embeddings
        self._llm = llm
        self._prompt = build_prompt()
        self._ingestion = IngestionService(
            index, embeddings, data_dir, chunk_size, chunk_overlap
        )
        self._cache = QueryCache()

    async def process_query(self, req: QueryRequest) -> QueryResponse:
        s = req.settings or QuerySettings()
        if s.cache_enabled:
            cached = self._cache.get(req.tenant_id, req.query)
            if cached is not None:
                logger.debug("cache hit tenant=%s", req.tenant_id)
                return cached

        chain = build_rag_chain(
            req.tenant_id,
            embeddings=self._embeddings,
            llm=self._llm,
            index=self._index,
            top_k=s.top_k,
            prompt=self._prompt,
        )
        result = await chain.ainvoke({"question": req.query})
        docs = result.get("documents") or []
        if not docs:
            return make_fallback_response(s.fallback_behavior)

        citations = chunks_to_citations(docs)
        resp = QueryResponse(
            text=result["answer"],
            type="text",
            citations=citations,
            confidence=0.5,
            response_source="rag",
        )
        if s.cache_enabled:
            self._cache.set(req.tenant_id, req.query, resp)
        return resp

    async def index_tenant(self, tenant_id: str) -> IndexResponse:
        self._cache.invalidate(tenant_id)
        return await self._ingestion.index(tenant_id)

    async def get_index_status(self, tenant_id: str) -> StatusResponse:
        stats = await asyncio.to_thread(self._index.describe_index_stats)
        count = _namespace_vector_count(stats, tenant_id)
        return StatusResponse(
            tenant_id=tenant_id,
            status="READY" if count > 0 else "EMPTY",
            chunks_count=count,
        )

    def invalidate_cache(self, tenant_id: str) -> None:
        self._cache.invalidate(tenant_id)


def _namespace_vector_count(stats, tenant_id: str) -> int:
    namespaces = stats.get("namespaces") if isinstance(stats, dict) else getattr(stats, "namespaces", None)
    if not namespaces:
        return 0
    ns = namespaces.get(tenant_id) if hasattr(namespaces, "get") else None
    if ns is None:
        return 0
    if isinstance(ns, dict):
        return int(ns.get("vector_count", 0) or 0)
    return int(getattr(ns, "vector_count", 0) or 0)
