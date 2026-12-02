from contextlib import asynccontextmanager

from app.database import SessionLocal


@asynccontextmanager
async def get_session():
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_session_dependency():
    async with get_session() as session:
        yield session
