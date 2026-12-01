"""Semantic search over cached chunk embeddings."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from genericfinder.db.models import Chunk, Document, EmbeddingCache
from genericfinder.ingest.embed import Embedder, cosine


def rank_chunks(
    query_vector: list[float],
    rows: list[tuple],
    top_k: int = 5,
) -> list[dict]:
    """Rank chunks by cosine similarity."""
    ranked = []

    for chunk, title, source_url, vector in rows:
        if len(vector) != len(query_vector):
            continue

        score = cosine(query_vector, vector)
        ranked.append(
            {
                "chunk_id": chunk.id,
                "document": title,
                "source_url": source_url,
                "page": chunk.page_no,
                "page_end": chunk.page_end,
                "headings": chunk.headings,
                "text": chunk.text,
                "similarity": round(score, 4),
            }
        )

    return sorted(
        ranked,
        key=lambda item: item["similarity"],
        reverse=True,
    )[:top_k]


async def search_chunks(
    session: AsyncSession,
    embedder: Embedder,
    strategy: str,
    query: str,
    top_k: int = 5,
    source: str | None = None,
    doc_type: str | None = None,
) -> list[dict]:
    """Embed a question and retrieve the most similar cached chunks."""

    query_vectors = await embedder.embed([query], query=True)
    query_vector = query_vectors[0]

    statement = (
        select(
            Chunk,
            Document.title,
            Document.source_url,
            EmbeddingCache.vector,
        )
        .join(Document, Document.id == Chunk.document_id)
        .join(
            EmbeddingCache,
            (EmbeddingCache.sha256 == Chunk.sha256)
            & (EmbeddingCache.model == embedder.model)
            & (EmbeddingCache.dims == embedder.dims),
        )
        .where(
            Chunk.strategy == strategy,
            Chunk.kind != "parent",
        )
    )

    if source:
        statement = statement.where(Chunk.metadata_.contains({"source": source}))

    if doc_type:
        statement = statement.where(Chunk.metadata_.contains({"doc_type": doc_type}))

    rows = list((await session.execute(statement)).all())

    return rank_chunks(query_vector, rows, top_k)
