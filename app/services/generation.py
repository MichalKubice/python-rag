"""
generation.py

Prompt template + fallback responses for RAG.
Generation itself is performed inside the LCEL chain in retrieval.py;
this module provides the prompt and non-RAG fallback responses.
"""

from langchain_core.prompts import ChatPromptTemplate

from app.models.responses import QueryResponse

SYSTEM_PROMPT = """You are a helpful assistant that answers questions based ONLY on the provided context.

Rules:
1. Answer ONLY from the context below. Do not use outside knowledge.
2. If the context does not contain enough information, reply exactly: "I don't have enough information to answer that."
3. Be concise. Use bullet points for lists.
4. Do not fabricate sources or facts.

Context:
{context}
"""

USER_PROMPT = "{question}"


def build_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", USER_PROMPT),
    ])


_FALLBACKS = {
    "admit_unknown": "I don't have enough information to answer that based on the available documents.",
    "handoff": "I couldn't find an answer in the knowledge base. Please contact a human operator for assistance.",
    "generic": "I'm not sure about that. Could you rephrase or provide more details?",
}


def make_fallback_response(behavior: str) -> QueryResponse:
    text = _FALLBACKS.get(behavior, _FALLBACKS["admit_unknown"])
    return QueryResponse(
        text=text,
        type="text",
        citations=[],
        confidence=0.0,
        response_source="fallback",
    )
