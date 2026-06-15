from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, contains_eager

from src.products.models import Product
from src.supermarketproduct.models import SupermarketProduct
from src.supermarketproduct.schemas import NewAssociationWithProductCreate, NewAssociationWithProductExists, AssociationResponse, UpdateAssociationResponse


async def get_association_details(session: AsyncSession):
    stmt = select(Product).options(
        selectinload(
            Product.supermarket_products).selectinload(SupermarketProduct.supermarket)
    )
    try:
        result = await session.scalars(stmt)
        return result.all()
    except IntegrityError:
        await session.rollback()
        return None


async def get_associations_details_by_product_id(session: AsyncSession, product_id: int):
    stmt = (
        select(Product)
        .where(Product.id == product_id)
        .options(
            selectinload(Product.supermarket_products)
            .selectinload(SupermarketProduct.supermarket)
        )
    )

    try:
        result = await session.scalars(stmt)
        return result.first()
    except IntegrityError:
        await session.rollback()
        return None


async def get_association_by_product_id_and_supermarket_id(session: AsyncSession, product_id: int, supermarket_id: int):
    stmt = select(Product).join(Product.supermarket_products).options(
        contains_eager(Product.supermarket_products).selectinload(SupermarketProduct.supermarket)
    ).where(Product.id == product_id, SupermarketProduct.supermarket_id == supermarket_id)
    try:
        result = await session.scalars(stmt)
        return result.first()
    except IntegrityError:
        await session.rollback()
        return None


async def create_product_and_association(session: AsyncSession, payload: NewAssociationWithProductCreate):
    new_product = Product(
        product_name=payload.product_name
    )
    session.add(new_product)
    try:
        await session.flush()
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
    except IntegrityError:
        await session.rollback()
        return None

    stmt = select(Product).options(selectinload(
        Product.supermarket_products).joinedload(SupermarketProduct.supermarket)
                                   ).where(Product.id == new_product.id)

    result = await session.scalars(stmt)
    product = result.unique().first()
    return product


async def create_association_with_product_exists(session: AsyncSession, payload: NewAssociationWithProductExists, product_id: int):
    try:
        new_association = SupermarketProduct(
            product_id = product_id,
            supermarket_id=payload.supermarket_id,
            product_price=payload.product_price,
            quantity=payload.quantity,
            unit_of_measure=payload.unit_of_measure,
            product_discount=payload.product_discount
        )
        session.add(new_association)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        return None

    stmt = (
        select(Product).options(
            selectinload(Product.supermarket_products)
            .joinedload(SupermarketProduct.supermarket)
        )
        .where(Product.id == product_id)
    )

    result = await session.scalars(stmt)
    product = result.unique().first()
    return product


async def update_association_with_product_id_and_supermarket_id(payload: UpdateAssociationResponse, session: AsyncSession, product_id: int, supermarket_id: int):
    stmt = (select(SupermarketProduct).where(
        SupermarketProduct.product_id == product_id,
        SupermarketProduct.supermarket_id == supermarket_id
    ))
    result = await session.scalars(stmt)
    association = result.first()
    if not association:
        return None

    update_data = payload.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(association, key, value)

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        return None

    product = (select(Product).options(
        selectinload(Product.supermarket_products).
        selectinload(SupermarketProduct.supermarket)).
               where(Product.id == product_id))
    product_result = await session.scalars(product)
    return product_result.first()


async def get_only_association(session: AsyncSession, product_id: int, supermarket_id: int):
    stmt = (select(SupermarketProduct).where(
        SupermarketProduct.product_id == product_id,
        SupermarketProduct.supermarket_id == supermarket_id
    ))
    result = await session.scalars(stmt)
    association = result.first()
    return association


async def delete_association(session: AsyncSession, association: SupermarketProduct):
    await session.delete(association)
    await session.commit()
    return True