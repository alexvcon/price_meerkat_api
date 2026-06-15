from pydantic import PositiveInt, Field

from src.schemas import CustomBase


class ProductResponse(CustomBase):
    id: PositiveInt
    product_name: str = Field(..., max_length=30)


class ProductCreate(CustomBase):
    product_name: str = Field(..., max_length=30)


class ProductUpdate(CustomBase):
    product_name: str = Field(None, max_length=30)


class ProductListResponse(CustomBase):
    products: list[ProductResponse] = []
