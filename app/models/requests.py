# Request models for the RAG Python service API.
# These models define the exact API contract consumed from Node.js.
from pydantic import BaseModel


class QuerySettings(BaseModel):
    top_k: int = 5
    min_rank: float = 0.3
    fallback_behavior: str = "admit_unknown"
    cache_enabled: bool = True


class QueryRequest(BaseModel):
    tenant_id: str
    query: str
    session_id: str
    settings: QuerySettings | None = None


class IndexRequest(BaseModel):
    tenant_id: str
    documents: list[dict] | None = None  # User may switch to multipart later
