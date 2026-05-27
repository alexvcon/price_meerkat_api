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
    def supermarket(self):
        if self.supermarket_products:
            return {
                "id": self.supermarket_products[0].id,
                "supermarket_name": self.supermarket_products[0].supermarket.supermarket_name,
                "product_price": self.supermarket_products[0].product_price,
                "quantity": self.supermarket_products[0].quantity,
                "unit_of_measure": self.supermarket_products[0].unit_of_measure,
                "product_discount": self.supermarket_products[0].product_discount
            }
        return None
