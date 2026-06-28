from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_async_session
from src.security import check_api_key
from src.product_listings import crud
from src.product_listings.schemas import (
    ProductListingCreate,
    ProductListingUpdate,
    ProductWithListingCreate,
    ProductWithSupermarketListings,
)
from src.products.crud import get_product_by_id
from src.supermarkets.crud import get_supermarket_by_id

router = APIRouter(
    prefix="/product-listings",
    tags=["Product Listings"],
    dependencies=[Depends(check_api_key)]
)


@router.get("/", response_model=list[ProductWithSupermarketListings], response_model_exclude_none=True)
async def read_products_with_listings(session: AsyncSession = Depends(get_async_session)):
    products = await crud.list_products_with_listings(session=session)
    return products


@router.get("/product/{product_id}", response_model=ProductWithSupermarketListings, response_model_exclude_none=True)
async def read_product_with_listings(product_id: int, session: AsyncSession = Depends(get_async_session)):
    product = await crud.get_product_with_listings(session=session, product_id=product_id)

    if not product:
        raise HTTPException(status_code=404, detail="No product found")
    return product


@router.get("/product/{product_id}/supermarket/{supermarket_id}", response_model=ProductWithSupermarketListings,
            response_model_exclude_none=True)
async def read_product_with_listing_by_supermarket(
    supermarket_id: int,
    product_id: int,
    session: AsyncSession = Depends(get_async_session),
):
    product = await crud.get_product_with_listing_by_supermarket(
        session=session,
        product_id=product_id,
        supermarket_id=supermarket_id,
    )
    if not product:
        raise HTTPException(status_code=404, detail="No product found")
    return product


@router.post("/with-new-product", response_model=ProductWithSupermarketListings, response_model_exclude_none=True)
async def create_new_product_with_listing(
    payload: ProductWithListingCreate,
    session: AsyncSession = Depends(get_async_session),
):
    new_product = await crud.create_product_with_listing(session=session, payload=payload)
    if not new_product:
        raise HTTPException(status_code=409, detail="Breach of database constraints")
    return new_product


@router.post("/product/{product_id}", response_model=ProductWithSupermarketListings, response_model_exclude_none=True)
async def create_listing_for_existing_product(
    payload: ProductListingCreate,
    product_id: int,
    session: AsyncSession = Depends(get_async_session),
):
    product = await get_product_by_id(session=session, product_id=product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    supermarket = await get_supermarket_by_id(session=session, supermarket_id=payload.supermarket_id)
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")

    new_listing = await crud.create_listing_for_existing_product(
        session=session,
        payload=payload,
        product_id=product_id,
    )

    if not new_listing:
        raise HTTPException(status_code=409, detail="Product listing already exists")

    return new_listing


@router.patch("/product/{product_id}/supermarket/{supermarket_id}", response_model=ProductWithSupermarketListings,
              response_model_exclude_none=True)
async def update_listing_by_product_and_supermarket(
    product_id: int,
    supermarket_id: int,
    payload: ProductListingUpdate,
    session: AsyncSession = Depends(get_async_session),
):
    product = await crud.update_listing_by_product_and_supermarket(
        session=session,
        product_id=product_id,
        supermarket_id=supermarket_id,
        payload=payload,
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product listing not found")
    return product


@router.delete("/product/{product_id}/supermarket/{supermarket_id}", status_code=204)
async def delete_listing_by_product_and_supermarket(
    product_id: int,
    supermarket_id: int,
    session: AsyncSession = Depends(get_async_session),
):
    listing = await crud.get_listing_by_product_and_supermarket(
        session=session,
        product_id=product_id,
        supermarket_id=supermarket_id,
    )
    if not listing:
        raise HTTPException(status_code=404, detail="Product listing not found")
    await crud.delete_listing(listing=listing, session=session)
