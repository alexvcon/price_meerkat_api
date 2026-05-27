from src.schemas import CustomBase
from pydantic import PositiveInt, Field



class SupermarketResponse(CustomBase):
    id: PositiveInt
    supermarket_name: str = Field(..., min_length=2, max_length=30)


class SupermarketCreate(CustomBase):
    supermarket_name: str = Field(..., min_length=2, max_length=30)


class SupermarketUpdate(CustomBase):
    supermarket_name: str = Field(None, min_length=2, max_length=30)






class SupermarketListResponse(CustomBase):
    supermarkets: list[SupermarketResponse]
