from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_name: Mapped[str] = mapped_column(String(30), unique=True)

    product_listings: Mapped[list["ProductListing"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
    )

    @property
    def supermarkets(self) -> list[dict]:
        return [

            {
                "id": listing.supermarket.id,
                "supermarket_name": listing.supermarket.supermarket_name,
                "detail": {
                    "id": listing.id,
                    "price": listing.price,
                    "quantity": listing.quantity,
                    "unit_of_measurement": listing.unit_of_measurement,
                    "discount": listing.discount
                }
            }
            for listing in self.product_listings
        ]
