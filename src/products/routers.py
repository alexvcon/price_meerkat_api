from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.database import get_async_session
from src.products.models import Product
from src.products.schemas import ProductResponse, ProductCreate, ProductListResponse, ProductUpdate
from src.security import check_api_key
from src.supermarketproduct.models import SupermarketProduct

router = APIRouter(
    prefix="/products",
    tags=["Products"],
    dependencies=[Depends(check_api_key)]
)

@router.get("/", response_model=ProductListResponse, response_model_exclude_none=True)
async def get_all_products(session: AsyncSession = Depends(get_async_session)):
    products_query = select(Product).options(
        selectinload(Product.supermarket_products).selectinload(SupermarketProduct.supermarket)
    )
    query_result = await session.scalars(products_query)
    products_list = query_result.all()
    if not products_list:
        raise HTTPException(status_code=404, detail="No products found")
    return {"products": products_list}


@router.get("/{product_id}", response_model=ProductResponse, response_model_exclude_none=True)
async def get_product_by_id(product_id: int, session: AsyncSession = Depends(get_async_session)):
    products_query = (
        select(Product)
        .options(selectinload(Product.supermarket_products).selectinload(SupermarketProduct.supermarket))
        .where(Product.id == product_id)
    )
    query_result = await session.scalars(products_query)
    products_found = query_result.first()
    if not products_found:
        raise HTTPException(status_code=404, detail="No products found")
    return products_found


@router.post("/", response_model=ProductResponse, response_model_exclude_none=True)
async def create_product(payload: ProductCreate, session: AsyncSession = Depends(get_async_session)):
    new_product = Product(
        product_name=payload.product_name,
    )
    session.add(new_product)
    await session.flush()

    if payload.supermarket_id is not None:
        new_association = SupermarketProduct(
            product_id=new_product.id,
            supermarket_id=payload.supermarket_id,
            product_price=payload.product_price,
            quantity=payload.quantity,
            unit_of_measure=payload.unit_of_measure,
            product_discount=payload.product_discount
        )
        session.add(new_association)

    await session.commit()

    query = (
        select(Product)
        .options(selectinload(Product.supermarket_products).selectinload(SupermarketProduct.supermarket))
        .where(Product.id == new_product.id)
    )
    result = await session.execute(query)
    product = result.scalar_one()

    return product


@router.patch("/{product_id}", response_model=ProductResponse, response_model_exclude_none=True)
async def update_product(product_id: int, payload: ProductUpdate, session: AsyncSession = Depends(get_async_session)):
    products_query = select(Product).where(Product.id == product_id)
    query_result = await session.scalars(products_query)
    product_found = query_result.first()
    if not product_found:
        raise HTTPException(status_code=404, detail="Product not found")

    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(product_found, key, value)

    await session.commit()
    await session.refresh(product_found)
    return product_found


@router.delete("/{product_id}", status_code=204)
async def delete_product(product_id: int, session: AsyncSession = Depends(get_async_session)):
    products_query = select(Product).where(Product.id == product_id)
    query_result = await session.scalars(products_query)
    product_found = query_result.first()

    if not product_found:
        raise HTTPException(status_code=404, detail="Product not found")

    await session.delete(product_found)
    await session.commit()
    return None
