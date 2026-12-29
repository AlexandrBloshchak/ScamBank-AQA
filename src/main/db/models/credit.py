from datetime import datetime

from sqlalchemy import DateTime, Double, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from src.main.db.models.base import Base


class Credit(Base):
    __tablename__ = "credit"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("account.id"))
    amount: Mapped[float] = mapped_column(Double)
    term_months: Mapped[int] = mapped_column()
    balance: Mapped[float] = mapped_column(Double)
    created_at: Mapped[datetime] = mapped_column(DateTime)
