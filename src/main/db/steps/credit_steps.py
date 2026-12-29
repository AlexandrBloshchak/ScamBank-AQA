from sqlalchemy import select

from src.main.db.models.credit import Credit
from src.main.db.steps.base import BaseDbSteps


class CreditDbSteps(BaseDbSteps):
    def get_account_id(self, credit_id: int) -> int | None:
        query = select(Credit.account_id).where(Credit.id == credit_id)
        return self.fetch_one_value(query)

    def get_amount(self, credit_id: int) -> float | None:
        query = select(Credit.amount).where(Credit.id == credit_id)
        return self.fetch_one_value(query)

    def get_balance(self, credit_id: int) -> float | None:
        query = select(Credit.balance).where(Credit.id == credit_id)
        return self.fetch_one_value(query)
