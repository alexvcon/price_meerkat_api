from src.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String


class Supermarket(Base):
    __tablename__ = "supermarkets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    supermarket_name: Mapped[str] = mapped_column(String(30), unique=True)

    supermarket_products: Mapped[list["SupermarketProduct"]] = relationship(
        back_populates="supermarket",
        cascade="all, delete-orphan",
    )