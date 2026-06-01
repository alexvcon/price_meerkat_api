from decimal import Decimal

from pydantic import PositiveInt, Field

from src.schemas import CustomBase
from src.supermarketproduct.unit_of_measurement import UnitOfMeasurement
from src.supermarkets.schemas import SupermarketResponse


class SupermarketDetailModel(CustomBase):
    id: PositiveInt | None = None
    product_price: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measure: UnitOfMeasurement | None = None
    product_discount: Decimal | None = None


class DetailResponse(SupermarketResponse):
    detail: SupermarketDetailModel = SupermarketDetailModel()



class ProductResponse(CustomBase):
    id: PositiveInt
    product_name: str = Field(..., max_length=30)


class ProductResponseDetail(ProductResponse):
    supermarkets: list[DetailResponse] = []



class ProductCreate(CustomBase):
    product_name: str = Field(..., max_length=30)


class ProductCreateDetail(ProductCreate):
    supermarket_id: PositiveInt
    product_price: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measure: UnitOfMeasurement | None = None
    product_discount: Decimal | None = None


class ProductUpdate(CustomBase):
    product_name: str = Field(None, max_length=30)




class ProductUpdateDetail(CustomBase):
    supermarket_id: PositiveInt | None = None
    product_price: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measure: UnitOfMeasurement | None = None
    product_discount: Decimal | None = None


class ProductListResponse(CustomBase):
    products: list[ProductResponse] = []
