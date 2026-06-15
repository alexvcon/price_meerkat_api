from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.products.models import Product
from src.products.schemas import ProductCreate, ProductUpdate


async def get_products(session: AsyncSession):
    stmt = select(Product)
    result = await session.scalars(stmt)
    return result.all()


async def get_product_by_id(session: AsyncSession, product_id: int):
    stmt = select(Product).where(Product.id == product_id)
    result = await session.scalars(stmt)
    return result.first()


async def create_product(payload: ProductCreate, session: AsyncSession):
    new_product = Product(
        product_name=payload.product_name
    )
    session.add(new_product)
    try:
        await session.commit()
        await session.refresh(new_product)
        return new_product
    except IntegrityError:
        await session.rollback()
        return None




async def update_product(payload: ProductUpdate, session: AsyncSession, product: Product):
    update_data = payload.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(product, key, value)

    try:
        await session.commit()
        await session.refresh(product)
        return product
    except IntegrityError:
        await session.rollback()
        return None




async def delete_product(session: AsyncSession, product: Product):
    await session.delete(product)
    await session.commit()
    return True
