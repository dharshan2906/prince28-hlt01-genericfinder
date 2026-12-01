from types import SimpleNamespace

from genericfinder.retrieval.semantic import rank_chunks


def make_row(chunk_id, vector):
    chunk = SimpleNamespace(
        id=chunk_id,
        page_no=1,
        page_end=1,
        headings=["Medicine"],
        text=f"Chunk {chunk_id}",
    )
    return chunk, f"Document {chunk_id}", None, vector


def test_rank_chunks_returns_highest_similarity_first():
    query = [1.0, 0.0, 0.0]

    rows = [
        make_row(1, [0.0, 1.0, 0.0]),
        make_row(2, [1.0, 0.0, 0.0]),
        make_row(3, [0.7, 0.7, 0.0]),
    ]

    results = rank_chunks(query, rows, top_k=3)

    assert [row["chunk_id"] for row in results] == [2, 3, 1]
    assert results[0]["similarity"] == 1.0


def test_rank_chunks_respects_top_k():
    query = [1.0, 0.0]

    rows = [
        make_row(1, [1.0, 0.0]),
        make_row(2, [0.0, 1.0]),
        make_row(3, [0.8, 0.6]),
    ]

    results = rank_chunks(query, rows, top_k=2)

    assert len(results) == 2
    assert results[0]["chunk_id"] == 1


def test_rank_chunks_handles_empty_results():
    assert rank_chunks([1.0, 0.0], [], top_k=5) == []


def test_rank_chunks_skips_incompatible_dimensions():
    rows = [
        make_row(1, [1.0, 0.0]),
        make_row(2, [1.0, 0.0, 0.0]),
    ]

    results = rank_chunks([1.0, 0.0], rows)

    assert len(results) == 1
    assert results[0]["chunk_id"] == 1
