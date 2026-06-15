from decimal import Decimal
from enum import unique

from sqlalchemy import Integer, ForeignKey, Numeric, Enum, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.products.models import Product
from src.supermarketproduct.unit_of_measurement import UnitOfMeasurement
from src.supermarkets.models import Supermarket


class SupermarketProduct(Base):
    __tablename__ = "supermarket_product"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    supermarket_id: Mapped[int] = mapped_column(ForeignKey("supermarkets.id"))

    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    product_price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    product_discount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))

    quantity: Mapped[Decimal | None] = mapped_column(Numeric(10, 3))
    unit_of_measure: Mapped[UnitOfMeasurement | None] = mapped_column(Enum(UnitOfMeasurement))

    supermarket: Mapped["Supermarket"] = relationship(back_populates="supermarket_products")
    product: Mapped["Product"] = relationship(back_populates="supermarket_products")

    __table_args__ = (
        UniqueConstraint("product_id", "supermarket_id", name="uq_product_supermarket"),
    )

    @property
    def association_id(self):
        return self.id
