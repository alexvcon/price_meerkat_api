from decimal import Decimal

from pydantic import PositiveInt

from src.products.schemas import ProductResponse, ProductCreate
from src.schemas import CustomBase
from src.product_listings.unit_of_measurement import UnitOfMeasurement
from src.supermarkets.schemas import SupermarketResponse


class ProductListingDetails(CustomBase):
    id: PositiveInt | None = None
    price: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measurement: UnitOfMeasurement | None = None
    discount: Decimal | None = None


class SupermarketWithListingDetails(SupermarketResponse):
    detail: ProductListingDetails = ProductListingDetails()


class ProductWithSupermarketListings(ProductResponse):
    supermarkets: list[SupermarketWithListingDetails] = []


class ProductWithListingCreate(ProductCreate):
    supermarket_id: PositiveInt
    price: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measurement: UnitOfMeasurement | None = None
    discount: Decimal | None = None


class ProductListingCreate(CustomBase):
    supermarket_id: PositiveInt
    price: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measurement: UnitOfMeasurement | None = None
    discount: Decimal | None = None


class ProductListingUpdate(CustomBase):
    price: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measurement: UnitOfMeasurement | None = None
    discount: Decimal | None = None
