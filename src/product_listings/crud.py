from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, contains_eager

from src.products.models import Product
from src.product_listings.models import ProductListing
from src.product_listings.schemas import ProductListingCreate, ProductListingUpdate, ProductWithListingCreate


async def list_products_with_listings(session: AsyncSession):
    stmt = select(Product).options(
        selectinload(
            Product.product_listings).selectinload(ProductListing.supermarket)
    )
    try:
        result = await session.scalars(stmt)
        return result.all()
    except IntegrityError:
        await session.rollback()
        return None


async def get_product_with_listings(session: AsyncSession, product_id: int):
    stmt = (
        select(Product)
        .where(Product.id == product_id)
        .options(
            selectinload(Product.product_listings)
            .selectinload(ProductListing.supermarket)
        )
    )

    try:
        result = await session.scalars(stmt)
        return result.first()
    except IntegrityError:
        await session.rollback()
        return None


async def get_product_with_listing_by_supermarket(session: AsyncSession, product_id: int, supermarket_id: int):
    stmt = select(Product).join(Product.product_listings).options(
        contains_eager(Product.product_listings).selectinload(ProductListing.supermarket)
    ).where(Product.id == product_id, ProductListing.supermarket_id == supermarket_id)
    try:
        result = await session.scalars(stmt)
        return result.first()
    except IntegrityError:
        await session.rollback()
        return None


async def create_product_with_listing(session: AsyncSession, payload: ProductWithListingCreate):
    new_product = Product(
        product_name=payload.product_name
    )
    session.add(new_product)
    try:
        await session.flush()
        new_listing = ProductListing(
            product_id=new_product.id,
            supermarket_id=payload.supermarket_id,
            price=payload.price,
            quantity=payload.quantity,
            unit_of_measurement=payload.unit_of_measurement,
            discount=payload.discount
        )
        session.add(new_listing)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        return None

    stmt = select(Product).options(selectinload(
        Product.product_listings).joinedload(ProductListing.supermarket)
                                   ).where(Product.id == new_product.id)

    result = await session.scalars(stmt)
    product = result.unique().first()
    return product


async def create_listing_for_existing_product(session: AsyncSession, payload: ProductListingCreate, product_id: int):
    try:
        new_listing = ProductListing(
            product_id=product_id,
            supermarket_id=payload.supermarket_id,
            price=payload.price,
            quantity=payload.quantity,
            unit_of_measurement=payload.unit_of_measurement,
            discount=payload.discount
        )
        session.add(new_listing)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        return None

    stmt = (
        select(Product).options(
            selectinload(Product.product_listings)
            .joinedload(ProductListing.supermarket)
        )
        .where(Product.id == product_id)
    )

    result = await session.scalars(stmt)
    product = result.unique().first()
    return product


async def update_listing_by_product_and_supermarket(payload: ProductListingUpdate, session: AsyncSession, product_id: int, supermarket_id: int):
    stmt = (select(ProductListing).where(
        ProductListing.product_id == product_id,
        ProductListing.supermarket_id == supermarket_id
    ))
    result = await session.scalars(stmt)
    listing = result.first()
    if not listing:
        return None

    update_data = payload.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(listing, key, value)

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        return None

    product = (select(Product).options(
        selectinload(Product.product_listings).
        selectinload(ProductListing.supermarket)).
               where(Product.id == product_id))
    product_result = await session.scalars(product)
    return product_result.first()


async def get_listing_by_product_and_supermarket(session: AsyncSession, product_id: int, supermarket_id: int):
    stmt = (select(ProductListing).where(
        ProductListing.product_id == product_id,
        ProductListing.supermarket_id == supermarket_id
    ))
    result = await session.scalars(stmt)
    listing = result.first()
    return listing


async def delete_listing(session: AsyncSession, listing: ProductListing):
    await session.delete(listing)
    await session.commit()
    return True
