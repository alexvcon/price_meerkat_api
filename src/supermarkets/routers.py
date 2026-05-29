from fastapi import APIRouter, Depends
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_async_session
from src.security import check_api_key
from src.supermarkets.models import Supermarket
from src.supermarkets.schemas import SupermarketResponse, SupermarketCreate, SupermarketListResponse, SupermarketUpdate

from src.supermarkets import crud
router = APIRouter(
    prefix="/supermarkets",
    tags=["Supermarkets"],
    dependencies=[Depends(check_api_key)]
)


@router.get("/", response_model=SupermarketListResponse)
async def read_supermarkets(session: AsyncSession = Depends(get_async_session)):
    supermarkets = await crud.get_supermarkets(session)

    if not supermarkets:
        raise HTTPException(status_code=404, detail="No supermarkets found")
    return {"supermarkets": supermarkets}


@router.get("/{supermarket_id}", response_model=SupermarketResponse)
async def read_supermarket_by_id(supermarket_id: int, session: AsyncSession = Depends(get_async_session)):

    supermarket = await crud.get_supermarket_by_id(supermarket_id=supermarket_id, session=session)

    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")
    return supermarket


@router.post("/", response_model=SupermarketResponse)
async def create_supermarket(payload: SupermarketCreate, session: AsyncSession = Depends(get_async_session)):
    new_supermarket = await crud.create_supermarket(payload=payload, session=session)
    if not new_supermarket:
        raise HTTPException(status_code=409, detail="Supermarket already exists")
    return new_supermarket


@router.patch("/{supermarket_id}", response_model=SupermarketResponse)
async def update_supermarket_by_id(supermarket_id: int, payload: SupermarketUpdate,
                            session: AsyncSession = Depends(get_async_session)):
    supermarket = await crud.get_supermarket_by_id(supermarket_id=supermarket_id, session=session)

    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")

    updated_supermarket = await crud.update_supermarket_by_id(supermarket=supermarket, payload=payload, session=session)

    if not updated_supermarket:
        raise HTTPException(status_code=400, detail="Supermarket already exists")
    return updated_supermarket

@router.delete("/{supermarket_id}", status_code=204)
async def delete_supermarket_by_id(supermarket_id: int, session: AsyncSession = Depends(get_async_session)):

    supermarket = await crud.get_supermarket_by_id(supermarket_id=supermarket_id, session=session)

    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")
    await crud.delete_supermarket(session=session, supermarket=supermarket)
    return None
