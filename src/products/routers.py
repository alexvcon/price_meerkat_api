from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_async_session
from src.products import crud
from src.products.schemas import ProductResponse, ProductCreate, ProductListResponse, ProductUpdate
from src.security import check_api_key

router = APIRouter(
    prefix="/products",
    tags=["Products"],
    dependencies=[Depends(check_api_key)]
)


@router.get("/", response_model=ProductListResponse, response_model_exclude_none=True)
async def read_products(session: AsyncSession = Depends(get_async_session)):
    products = await crud.get_products(session=session)
    return {"products": products}


@router.get("/{product_id}", response_model=ProductResponse, response_model_exclude_none=True)
async def read_product_by_id(product_id: int, session: AsyncSession = Depends(get_async_session)):
    product = await crud.get_product_by_id(session=session, product_id=product_id)
    if not product:
        raise HTTPException(status_code=404, detail="No products found")
    return product


@router.post("/", response_model=ProductResponse, response_model_exclude_none=True)
async def create_product(payload: ProductCreate, session: AsyncSession = Depends(get_async_session)):
    new_product = await crud.create_product(payload=payload, session=session)
    if not new_product:
        raise HTTPException(status_code=409, detail="Product already exists")
    return new_product


@router.patch("/{product_id}", response_model=ProductResponse)
async def update_product(product_id: int, payload: ProductUpdate, session: AsyncSession = Depends(get_async_session)):
    product = await crud.get_product_by_id(session=session, product_id=product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    modified_product = await crud.update_product(payload=payload, product=product, session=session)
    if not modified_product:
        raise HTTPException(status_code=409, detail="Product already exists")
    return modified_product



@router.delete("/{product_id}", status_code=204)
async def delete_product(product_id: int, session: AsyncSession = Depends(get_async_session)):
    product = await crud.get_product_by_id(session=session, product_id=product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    await crud.delete_product(session=session, product=product)
