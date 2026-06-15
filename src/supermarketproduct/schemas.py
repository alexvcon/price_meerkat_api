from decimal import Decimal

from pydantic import PositiveInt

from src.products.schemas import ProductResponse, ProductCreate
from src.schemas import CustomBase
from src.supermarketproduct.unit_of_measurement import UnitOfMeasurement
from src.supermarkets.schemas import SupermarketResponse


class AssociationResponse(CustomBase):
    id: PositiveInt | None = None
    product_price: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measure: UnitOfMeasurement | None = None
    product_discount: Decimal | None = None


class DetailResponse(SupermarketResponse):
    detail: AssociationResponse = AssociationResponse()


class AssociationWithDetail(ProductResponse):
    supermarkets: list[DetailResponse] = []


class NewAssociationWithProductCreate(ProductCreate):
    supermarket_id: PositiveInt
    product_price: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measure: UnitOfMeasurement | None = None
    product_discount: Decimal | None = None


class NewAssociationWithProductExists(CustomBase):
    supermarket_id: PositiveInt
    product_price: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measure: UnitOfMeasurement | None = None
    product_discount: Decimal | None = None


class UpdateAssociationResponse(CustomBase):
    product_price: Decimal | None = None
    quantity: PositiveInt | Decimal | None = None
    unit_of_measure: UnitOfMeasurement | None = None
    product_discount: Decimal | None = None
