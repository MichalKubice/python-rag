from typing import TYPE_CHECKING

from fastapi import Request
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from pinecone import Pinecone

from app.config import settings

if TYPE_CHECKING:
    from app.services.rag_service import RagService


def init_pinecone():
    pc = Pinecone(api_key=settings.pinecone_api_key)
    return pc.Index(settings.index_name)


def init_embedding_model() -> OpenAIEmbeddings:
    return OpenAIEmbeddings(
        model=settings.embedding_model,
        api_key=settings.openai_api_key,
    )


def init_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=0,
    )


def get_pinecone_index(request: Request):
    return request.app.state.pinecone_index


def get_embedding_model(request: Request) -> OpenAIEmbeddings:
    return request.app.state.embedding_model


def get_llm(request: Request) -> ChatOpenAI:
    return request.app.state.llm


def get_rag_service(request: Request) -> "RagService":
    return request.app.state.rag_service
