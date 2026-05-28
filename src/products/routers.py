from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.database import get_async_session
from src.products.models import Product
from src.products.schemas import ProductResponse, ProductCreate, ProductListResponse, ProductUpdate, \
    ProductUpdateSupermarket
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

    query = (
        select(Product)
        .options(selectinload(Product.supermarket_products).selectinload(SupermarketProduct.supermarket))
        .where(Product.id == new_product.id)
    )
    try:
        await session.commit()
        result = await session.execute(query)
        product = result.scalar_one()
        return product
    except IntegrityError:
        raise HTTPException(status_code=400, detail="Product already exists")


@router.patch("/{product_id}", response_model=ProductResponse)
async def update_product(product_id: int, payload: ProductUpdate, session: AsyncSession = Depends(get_async_session)):
    products_query = (
        select(Product)
        .options(
            selectinload(Product.supermarket_products).selectinload(SupermarketProduct.supermarket)
        ).where(Product.id == product_id))
    query_result = await session.scalars(products_query)
    product_found = query_result.first()
    if not product_found:
        raise HTTPException(status_code=404, detail="Product not found")

    update_data = payload.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(product_found, key, value)
    try:
        await session.commit()
        await session.refresh(product_found)
    except IntegrityError:
        raise HTTPException(status_code=400, detail="Product already exists")
    return product_found


@router.patch("/{product_id}/supermarket/{supermarket_id}", response_model=ProductResponse)
async def update_product_supermarket(product_id: int, supermarket_id: int, payload: ProductUpdateSupermarket,
                                     session: AsyncSession = Depends(get_async_session)):
    products_query = (
        select(Product)
        .options(
            selectinload(Product.supermarket_products)
            .selectinload(SupermarketProduct.supermarket)
        ).where(Product.id == product_id))

    query_result = await session.scalars(products_query)
    product_found = query_result.first()

    if not product_found:
        raise HTTPException(status_code=404, detail="Product not found")

    update_data = payload.model_dump(exclude_unset=True)
    if not update_data:
        return product_found

    new_supermarket_id = update_data.get("supermarket_id")

    if new_supermarket_id is not None and new_supermarket_id != supermarket_id:
        found_association = False
        for record in product_found.supermarket_products:
            if record.supermarket_id == new_supermarket_id:
                found_association = True
                break

        if found_association:
            raise HTTPException(
                status_code=400,
                detail="This product is already linked to this supermarket"
            )

    association = next((
        x for x in product_found.supermarket_products if x.supermarket_id == supermarket_id), None
    )

    if association:
        for key, value in update_data.items():
            setattr(association, key, value)
    else:
        new_association = SupermarketProduct(supermarket_id=supermarket_id, **update_data)
        product_found.supermarket_products.append(new_association)

    refresh_query = (
        select(Product)
        .options(
            selectinload(Product.supermarket_products)
            .selectinload(SupermarketProduct.supermarket)
        )
        .where(Product.id == product_id)
    )
    try:
        await session.commit()
        product_refreshed = (await session.scalars(refresh_query)).first()
        return product_refreshed
    except IntegrityError:
        raise HTTPException(status_code=400, detail="Impossible to update. Check the data inserted")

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
