from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.supermarkets.models import Supermarket
from src.supermarkets.schemas import SupermarketCreate, SupermarketUpdate


async def get_supermarkets(session: AsyncSession):
    stmt = select(Supermarket)
    result = await session.scalars(stmt)
    return result.all()


async def get_supermarket_by_id(session: AsyncSession, supermarket_id: int):
    stmt = select(Supermarket).where(Supermarket.id == supermarket_id)
    result = await session.scalars(stmt)
    return result.first()


async def create_supermarket(session: AsyncSession, payload: SupermarketCreate):
    new_supermarket = Supermarket(
        supermarket_name=payload.supermarket_name
    )
    session.add(new_supermarket)
    try:
        await session.commit()
        await session.refresh(new_supermarket)
        return new_supermarket
    except IntegrityError:
        await session.rollback()
        return None


async def update_supermarket_by_id(session: AsyncSession, payload: SupermarketUpdate, supermarket: Supermarket):
    update_data = payload.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(supermarket, key, value)

    try:
        await session.commit()
        await session.refresh(supermarket)
        return supermarket
    except IntegrityError:
        await session.rollback()
        return None


async def delete_supermarket(session: AsyncSession, supermarket: Supermarket):
    await session.delete(supermarket)
    await session.commit()
    return True
