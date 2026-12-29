from datetime import datetime

from sqlalchemy import DateTime, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from src.main.db.models.base import Base


class Transaction(Base):
    __tablename__ = "transaction"

    id: Mapped[int] = mapped_column(primary_key=True)
    to_account_id: Mapped[int | None] = mapped_column(nullable=True)
    from_account_id: Mapped[int | None] = mapped_column(nullable=True)
    credit_id: Mapped[int | None] = mapped_column(nullable=True)
    amount: Mapped[float] = mapped_column(Float)
    transaction_type: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime)
