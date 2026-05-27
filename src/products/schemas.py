from decimal import Decimal

from pydantic import PositiveInt, Field

from src.schemas import CustomBase
from src.supermarketproduct.unit_of_measurement import UnitOfMeasurement
from src.supermarkets.schemas import SupermarketResponse


class SupermarketDetailResponse(SupermarketResponse):
    product_price: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measure: UnitOfMeasurement | None = None
    product_discount: Decimal | None = None


class ProductResponse(CustomBase):
    id: PositiveInt
    product_name: str = Field(..., max_length=30)
    supermarket: SupermarketDetailResponse | None = None


class ProductCreate(CustomBase):
    product_name: str = Field(..., max_length=30)
    supermarket_id: PositiveInt | None = None
    product_price: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measure: UnitOfMeasurement | None = None
    product_discount: Decimal | None = None


class ProductUpdate(CustomBase):
    product_name: str = Field(None, max_length=30)
    supermarket_id: PositiveInt | None = None
    product_price: Decimal | None = None
    product_discount: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measure: UnitOfMeasurement | None = None


class ProductListResponse(CustomBase):
    products: list[ProductResponse]
