from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_async_session
from src.security import check_api_key
from src.supermarketproduct import crud
from src.supermarketproduct.schemas import AssociationWithDetail, NewAssociationWithProductCreate, AssociationResponse, UpdateAssociationResponse, \
    NewAssociationWithProductExists
from src.products.crud import get_product_by_id
from src.supermarkets.crud import get_supermarket_by_id

router = APIRouter(
    prefix="/associations",
    tags=["Associations"],
    dependencies=[Depends(check_api_key)]
)


@router.get("/products-detail", response_model=list[AssociationWithDetail], response_model_exclude_none=True)
async def read_product_details(session: AsyncSession = Depends(get_async_session)):
    products_detail = await crud.get_association_details(session=session)
    return products_detail


@router.get("/{product_id}/details", response_model=AssociationWithDetail, response_model_exclude_none=True)
async def read_product_details_by_id(product_id: int, session: AsyncSession = Depends(get_async_session)):
    product_detail = await crud.get_associations_details_by_product_id(session=session, product_id=product_id)

    if not product_detail:
        raise HTTPException(status_code=404, detail="No product found")
    return product_detail


@router.get("/product/{product_id}/supermarket/{supermarket_id}/details", response_model=AssociationWithDetail,
            response_model_exclude_none=True)
async def read_product_details_by_id_supermarket_id(supermarket_id: int, product_id: int,
                                                    session: AsyncSession = Depends(get_async_session)):
    product = await crud.get_association_by_product_id_and_supermarket_id(session=session, product_id=product_id,
                                                                          supermarket_id=supermarket_id)
    if not product:
        raise HTTPException(status_code=404, detail="No product found")
    return product


@router.post("/new-product/details", response_model=AssociationWithDetail, response_model_exclude_none=True)
async def create_new_product_with_association(payload: NewAssociationWithProductCreate,
                                              session: AsyncSession = Depends(get_async_session)):
    new_product = await crud.create_product_and_association(session=session, payload=payload)
    if not new_product:
        raise HTTPException(status_code=409, detail="Breach of database constraints")
    return new_product


@router.post("/product/{product_id}", response_model=AssociationWithDetail, response_model_exclude_none=True)
async def create_new_association_product_exists(
    payload: NewAssociationWithProductExists,
    product_id: int,
    session: AsyncSession = Depends(get_async_session),
):
    product = await get_product_by_id(session=session, product_id=product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    supermarket = await get_supermarket_by_id(session=session, supermarket_id=payload.supermarket_id)
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")

    new_association = await crud.create_association_with_product_exists(
        session=session,
        payload=payload,
        product_id=product_id,
    )

    if not new_association:
        raise HTTPException(status_code=409, detail="Association already exists")

    return new_association


@router.patch("/product/{product_id}/supermarket/{supermarket_id}/details", response_model=AssociationWithDetail,
              response_model_exclude_none=True)
async def update_association_with_product_id_and_supermarket_id(product_id: int, supermarket_id: int,
                                                                payload: UpdateAssociationResponse,
                                                                session: AsyncSession = Depends(get_async_session)):
    product_detail = await crud.update_association_with_product_id_and_supermarket_id(session=session,
                                                                                      product_id=product_id,
                                                                                      supermarket_id=supermarket_id,
                                                                                      payload=payload)
    if not product_detail:
        raise HTTPException(status_code=404, detail="Product's Detail not found")
    return product_detail


@router.delete("/product/{product_id}/supermarket/{supermarket_id}", status_code=204)
async def delete_association_by_product_id_and_supermarket_id(product_id: int, supermarket_id: int,
                                                              session: AsyncSession = Depends(get_async_session)):
    association = await crud.get_only_association(session=session, product_id=product_id, supermarket_id=supermarket_id)
    if not association:
        raise HTTPException(status_code=404, detail="Association not found")
    await crud.delete_association(association=association, session=session)
