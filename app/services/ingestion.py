import asyncio
import logging
from datetime import datetime, timezone
from pathlib import Path

from langchain_pinecone import PineconeVectorStore
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)

from app.models.responses import IndexResponse

logger = logging.getLogger(__name__)


class IngestionService:
    def __init__(
        self,
        index,
        embeddings,
        data_dir: str,
        chunk_size: int,
        chunk_overlap: int,
    ):
        self._index = index
        self._embeddings = embeddings
        self._data_dir = Path(data_dir)
        self._md_headers = MarkdownHeaderTextSplitter(
            headers_to_split_on=[("#", "h1"), ("##", "h2"), ("###", "h3")],
            strip_headers=False,
        )
        self._size = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

    async def index(self, tenant_id: str) -> IndexResponse:
        await asyncio.to_thread(self._delete_namespace, tenant_id)

        tenant_dir = self._data_dir / tenant_id
        if not tenant_dir.exists():
            return self._empty(tenant_id)

        files = sorted([*tenant_dir.glob("*.md"), *tenant_dir.glob("*.txt")])
        if not files:
            return self._empty(tenant_id)

        chunks = []
        for f in files:
            text = f.read_text(encoding="utf-8")
            if f.suffix == ".md":
                header_chunks = self._md_headers.split_text(text)
                pieces = self._size.split_documents(header_chunks)
            else:
                pieces = self._size.create_documents([text])
            for i, c in enumerate(pieces):
                section_path = " > ".join(
                    v for v in (
                        c.metadata.get("h1"),
                        c.metadata.get("h2"),
                        c.metadata.get("h3"),
                    ) if v
                )
                c.metadata = {
                    **c.metadata,
                    "source_file": f.name,
                    "title": c.metadata.get("h1") or f.stem,
                    "section_path": section_path,
                    "chunk_index": i,
                    "snippet": c.page_content[:200],
                }
            chunks.extend(pieces)

        if not chunks:
            return self._empty(tenant_id)

        vs = PineconeVectorStore(
            index=self._index,
            embedding=self._embeddings,
            namespace=tenant_id,
        )
        ids = [f"{tenant_id}_{i}" for i in range(len(chunks))]
        await vs.aadd_documents(chunks, ids=ids)

        return IndexResponse(
            tenant_id=tenant_id,
            documents_indexed=len(files),
            chunks_created=len(chunks),
            documents_skipped=0,
            status="READY",
            indexed_at=datetime.now(timezone.utc).isoformat(),
        )

    def _delete_namespace(self, tenant_id: str) -> None:
        try:
            self._index.delete(delete_all=True, namespace=tenant_id)
        except Exception as e:
            # NotFoundException for first-time tenant — namespace doesn't exist yet
            logger.debug("delete namespace %s skipped: %s", tenant_id, e)

    def _empty(self, tenant_id: str) -> IndexResponse:
        return IndexResponse(
            tenant_id=tenant_id,
            documents_indexed=0,
            chunks_created=0,
            documents_skipped=0,
            status="EMPTY",
            indexed_at=datetime.now(timezone.utc).isoformat(),
        )
