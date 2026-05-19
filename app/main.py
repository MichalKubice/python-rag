import asyncio
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.dependencies import init_embedding_model, init_llm, init_pinecone
from app.routers import admin_router, chat_router, ingest_router
from app.services.rag_service import RagService

logging.basicConfig(level=settings.log_level.upper())
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.pinecone_index = await asyncio.to_thread(init_pinecone)
    logger.info("Pinecone initialized")
    app.state.embedding_model = init_embedding_model()
    logger.info("Embeddings initialized")
    app.state.llm = init_llm()
    logger.info("LLM initialized")
    app.state.rag_service = RagService(
        index=app.state.pinecone_index,
        embeddings=app.state.embedding_model,
        llm=app.state.llm,
        data_dir=settings.tenant_data_dir,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    logger.info("RAG service ready")
    yield
    logger.info("Python RAG service shutting down")


app = FastAPI(
    title="Python RAG Service",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins_list(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Unhandled exception on %s %s", request.method, request.url, exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "type": "internal_error"},
    )


@app.get("/health", status_code=200)
async def health() -> dict:
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "version": "0.1.0",
    }


app.include_router(chat_router)
app.include_router(ingest_router)
app.include_router(admin_router)


def main() -> None:
    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.port, reload=True)


if __name__ == "__main__":
    main()
