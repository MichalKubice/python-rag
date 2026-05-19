from operator import itemgetter

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable, RunnableParallel, RunnablePassthrough
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore

from app.models.responses import CitationModel


def format_docs(docs) -> str:
    return "\n\n".join(d.page_content for d in docs)


def build_rag_chain(
    namespace: str,
    *,
    embeddings: OpenAIEmbeddings,
    llm: ChatOpenAI,
    index,
    top_k: int,
    prompt: ChatPromptTemplate,
) -> Runnable:
    vs = PineconeVectorStore(index=index, embedding=embeddings, namespace=namespace)
    retriever = vs.as_retriever(search_kwargs={"k": top_k})
    answer = (
        RunnablePassthrough.assign(
            context=itemgetter("question") | retriever | format_docs
        )
        | prompt
        | llm
        | StrOutputParser()
    )
    return RunnableParallel(
        answer=answer,
        documents=itemgetter("question") | retriever,
    )


def chunks_to_citations(documents, scores=None) -> list[CitationModel]:
    out: list[CitationModel] = []
    for i, d in enumerate(documents):
        m = d.metadata or {}
        out.append(
            CitationModel(
                source_file=m.get("source_file", "unknown"),
                title=m.get("title", m.get("source_file", "unknown")),
                snippet=(m.get("snippet") or d.page_content)[:300],
                relevance=float(scores[i]) if scores and i < len(scores) else 0.0,
            )
        )
    return out
