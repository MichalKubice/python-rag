# Response models for the RAG Python service API.
# These models mirror the TypeScript interfaces in the Node.js API (snake_case equivalents).
from pydantic import BaseModel
from typing import Literal


class CitationModel(BaseModel):
    source_file: str
    title: str
    snippet: str
    relevance: float


class QueryResponse(BaseModel):
    text: str
    type: Literal["text", "link", "error"]
    citations: list[CitationModel] | None = None
    confidence: float | None = None
    response_source: Literal["rag", "fallback", "mock"] | None = None


class IndexResponse(BaseModel):
    tenant_id: str
    documents_indexed: int
    chunks_created: int
    documents_skipped: int
    status: Literal["READY", "UPDATING", "ERROR", "EMPTY"]
    indexed_at: str


class StatusResponse(BaseModel):
    tenant_id: str
    status: Literal["READY", "UPDATING", "ERROR", "EMPTY"]
    chunks_count: int


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str


class CacheInvalidateResponse(BaseModel):
    tenant_id: str
    message: str
