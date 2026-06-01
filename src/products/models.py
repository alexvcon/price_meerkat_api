from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_name: Mapped[str] = mapped_column(String(30), unique=True)

    supermarket_products: Mapped[list["SupermarketProduct"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
    )

    @property
    def supermarkets(self) -> list[dict]:
        return [

            {
                "id": supermarket_product.supermarket.id,
                "supermarket_name": supermarket_product.supermarket.supermarket_name,
                "detail": {
                    "id": supermarket_product.id,
                    "product_price": supermarket_product.product_price,
                    "quantity": supermarket_product.quantity,
                    "unit_of_measure": supermarket_product.unit_of_measure,
                    "product_discount": supermarket_product.product_discount
                }
            }
            for supermarket_product in self.supermarket_products
        ]
