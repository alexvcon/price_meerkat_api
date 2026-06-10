from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_async_session
from src.products import crud
from src.products.schemas import ProductResponse, ProductCreate, ProductListResponse, ProductCreateDetail, \
    ProductUpdate, ProductUpdateDetail, ProductResponseDetail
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


@router.get("/details", response_model=list[ProductResponseDetail], response_model_exclude_none=True)
async def read_products_details(session: AsyncSession = Depends(get_async_session)):
    products = await crud.get_products_details(session=session)
    return products


@router.get("/{product_id}", response_model=ProductResponse, response_model_exclude_none=True)
async def read_product_by_id(product_id: int, session: AsyncSession = Depends(get_async_session)):
    product = await crud.get_product_by_id(session=session, product_id=product_id)
    if not product:
        raise HTTPException(status_code=404, detail="No products found")
    return product

@router.get("/{product_id}/details", response_model=ProductResponseDetail, response_model_exclude_none=True)
async def read_product_details_by_id(product_id: int, session: AsyncSession = Depends(get_async_session)):
    product = await crud.get_product_details_by_id(session=session, product_id=product_id)

    if not product:
        raise HTTPException(status_code=404, detail="No product found")
    return product

#todo da rivedere l'inserimento dello stesso prodotto in supermercati diversi. Trovato bug che viola la constraint.


@router.get("/{product_id}/supermarket/{supermarket_id}/details", response_model=ProductResponseDetail,
            response_model_exclude_none=True)
async def read_product_details_by_id_supermarket_id(supermarket_id: int, product_id: int,
                                     session: AsyncSession = Depends(get_async_session)):
    product = await crud.get_product_detail_by_id_supermarket_id(session=session, product_id=product_id, supermarket_id=supermarket_id)
    if not product:
        raise HTTPException(status_code=404, detail="No product found")
    return product


@router.post("/", response_model=ProductResponse, response_model_exclude_none=True)
async def create_product(payload: ProductCreate, session: AsyncSession = Depends(get_async_session)):
    new_product = await crud.create_product(payload=payload, session=session)
    if not new_product:
        raise HTTPException(status_code=409, detail="Product already exists")
    return new_product


@router.post("/details", response_model=ProductResponseDetail, response_model_exclude_none=True)
async def create_product_detail(payload: ProductCreateDetail, session: AsyncSession = Depends(get_async_session)):
    new_product = await crud.create_product_detail(session=session, payload=payload)
    if not new_product:
        raise HTTPException(status_code=409, detail="Breach of database constraints")
    return new_product


# todo metodo per vedere un prodotto con la lista di supermercati


@router.patch("/{product_id}", response_model=ProductResponse)
async def update_product(product_id: int, payload: ProductUpdate, session: AsyncSession = Depends(get_async_session)):
    product = await crud.get_product_by_id(session=session, product_id=product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    update_product = await crud.update_product(payload=payload, product=product, session=session)
    if not update_product:
        raise HTTPException(status_code=404, detail="Product already exists")
    return update_product


@router.patch("/{product_id}/supermarket/{supermarket_id}/details", response_model=ProductResponseDetail)
async def update_product_supermarket(product_id: int, supermarket_id: int, payload: ProductUpdateDetail,
                                     session: AsyncSession = Depends(get_async_session)):
    product_detail = await crud.update_product_detail(session=session, product_id=product_id,
                                                      supermarket_id=supermarket_id, payload=payload)
    if not product_detail:
        raise HTTPException(status_code=404, detail="Product's Detail not found")
    return product_detail


@router.delete("/{product_id}", status_code=204)
async def delete_product(product_id: int, session: AsyncSession = Depends(get_async_session)):
    product = await crud.get_product_by_id(session=session, product_id=product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    await crud.delete_product(session=session, product=product)
