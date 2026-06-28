from decimal import Decimal
from sqlalchemy import Integer, ForeignKey, Numeric, Enum, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.products.models import Product
from src.product_listings.unit_of_measurement import UnitOfMeasurement
from src.supermarkets.models import Supermarket


class ProductListing(Base):
    __tablename__ = "supermarket_product"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    supermarket_id: Mapped[int] = mapped_column(ForeignKey("supermarkets.id"))

    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    price: Mapped[Decimal | None] = mapped_column("product_price", Numeric(10, 2))
    discount: Mapped[Decimal | None] = mapped_column("product_discount", Numeric(10, 2))

    quantity: Mapped[Decimal | None] = mapped_column(Numeric(10, 3))
    unit_of_measurement: Mapped[UnitOfMeasurement | None] = mapped_column("unit_of_measure", Enum(UnitOfMeasurement))

    supermarket: Mapped["Supermarket"] = relationship(back_populates="product_listings")
    product: Mapped["Product"] = relationship(back_populates="product_listings")

    __table_args__ = (
        UniqueConstraint("product_id", "supermarket_id", name="uq_product_supermarket"),
    )
