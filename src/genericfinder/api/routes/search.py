"""Semantic search API."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from genericfinder.api.deps import SessionDep, SettingsDep
from genericfinder.ingest.embed import (
    ApiEmbedder,
    EmbeddingError,
    build_embedder,
)
from genericfinder.retrieval.semantic import search_chunks

router = APIRouter(prefix="/search", tags=["search"])


class SemanticSearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=20)
    source: str | None = Field(default=None, max_length=100)
    doc_type: str | None = Field(default=None, max_length=50)

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 3:
            raise ValueError("Query must contain at least 3 characters.")
        return value


@router.post("/semantic")
async def semantic_search(
    body: SemanticSearchRequest,
    session: SessionDep,
    settings: SettingsDep,
) -> dict:
    """Find relevant document chunks using semantic similarity."""

    embedder = build_embedder(settings)

    if embedder is None:
        raise HTTPException(
            status_code=503,
            detail="Embedding service is not configured.",
        )

    try:
        results = await search_chunks(
            session=session,
            embedder=embedder,
            strategy=settings.chunk_strategy,
            query=body.query,
            top_k=body.top_k,
            source=body.source,
            doc_type=body.doc_type,
        )
    except EmbeddingError as exc:
        raise HTTPException(
            status_code=502,
            detail="Could not generate query embedding.",
        ) from exc
    finally:
        if isinstance(embedder, ApiEmbedder):
            await embedder.aclose()

    return {
        "query": body.query,
        "strategy": settings.chunk_strategy,
        "top_k": body.top_k,
        "count": len(results),
        "results": results,
    }
