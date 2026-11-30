import asyncio

from sqlalchemy import select

from genericfinder.config import get_settings
from genericfinder.db.models import Chunk, Document
from genericfinder.db.session import make_engine, make_sessionmaker


async def main():
    settings = get_settings()
    engine = make_engine(settings)
    try:
        async with make_sessionmaker(engine)() as session:
            for strategy in ("fixed", "structure"):
                print(f"\n{'=' * 80}\nSTRATEGY: {strategy}")
                stmt = (
                    select(Chunk, Document.title)
                    .join(Document, Document.id == Chunk.document_id)
                    .where(
                        Chunk.strategy == strategy,
                        Chunk.kind != "parent",
                        Document.title.ilike("%National List%"),
                    )
                    .order_by(Chunk.page_no, Chunk.ordinal)
                )
                rows = (await session.execute(stmt)).all()
                print(f"Total NLEM chunks: {len(rows)}")
                for chunk, _title in rows:
                    text = chunk.text
                    if any(
                        term in text.lower()
                        for term in ("medicine", "healthcare", "dosage form", "strength")
                    ):
                        print(
                            f"\nChunk {chunk.id} | page {chunk.page_no} | "
                            f"{chunk.tokens} tokens | {chunk.kind}"
                        )
                        print("Headings:", " > ".join(chunk.headings or []))
                        print(text[:1800])
    finally:
        await engine.dispose()


asyncio.run(main())
