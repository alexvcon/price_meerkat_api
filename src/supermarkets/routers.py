from fastapi import APIRouter, Depends
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_async_session
from src.security import check_api_key
from src.supermarkets.models import Supermarket
from src.supermarkets.schemas import SupermarketResponse, SupermarketCreate, SupermarketListResponse, SupermarketUpdate

router = APIRouter(
    prefix="/supermarkets",
    tags=["Supermarkets"],
    dependencies=[Depends(check_api_key)]
)


@router.get("/", response_model=SupermarketListResponse)
async def get_all_supermarkets(session: AsyncSession = Depends(get_async_session)):
    supermarket_query = select(Supermarket)
    db_supermarkets = await session.scalars(supermarket_query)
    supermarkets_list = db_supermarkets.all()
    if not supermarkets_list:
        raise HTTPException(status_code=404, detail="No supermarkets found")
    return {"supermarkets": supermarkets_list}


@router.get("/{supermarket_id}", response_model=SupermarketResponse)
async def get_supermarket_by_id(supermarket_id: int, session: AsyncSession = Depends(get_async_session)):
    supermarket_query = select(Supermarket).where(Supermarket.id == supermarket_id)
    db_supermarket = await session.scalars(supermarket_query)
    supermarket_found = db_supermarket.first()

    if not supermarket_found:
        raise HTTPException(status_code=404, detail="Supermarket not found")
    return supermarket_found


@router.post("/", response_model=SupermarketResponse)
async def create_supermarket(payload: SupermarketCreate, session: AsyncSession = Depends(get_async_session)):
    new_supermarket = Supermarket(
        supermarket_name=payload.supermarket_name
    )
    session.add(new_supermarket)
    try:
        await session.commit()
        await session.refresh(new_supermarket)
    except IntegrityError:
        raise HTTPException(status_code=400, detail="Supermarket already exists")
    return new_supermarket


@router.patch("/{supermarket_id}", response_model=SupermarketResponse)
async def update_supermarket(supermarket_id: int, payload: SupermarketUpdate,
                            session: AsyncSession = Depends(get_async_session)):
    supermarket_query = select(Supermarket).where(Supermarket.id == supermarket_id)
    db_supermarket = await session.scalars(supermarket_query)
    supermarket_found = db_supermarket.first()
    if not supermarket_found:
        raise HTTPException(status_code=404, detail="Supermarket not found")

    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(supermarket_found, key, value)
    try:
        await session.commit()
    except IntegrityError:
        raise HTTPException(status_code=400, detail="Supermarket already exists")
    return supermarket_found


@router.delete("/{supermarket_id}", status_code=204)
async def delete_supermarket(supermarket_id: int, session: AsyncSession = Depends(get_async_session)):
    supermarket_query = select(Supermarket).where(Supermarket.id == supermarket_id)
    db_supermarket = await session.scalars(supermarket_query)
    supermarket_found = db_supermarket.first()
    if not supermarket_found:
        raise HTTPException(status_code=404, detail="Supermarket not found")
    await session.delete(supermarket_found)
    await session.commit()
    return None
