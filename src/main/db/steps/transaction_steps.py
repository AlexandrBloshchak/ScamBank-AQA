from sqlalchemy import or_, select

from src.main.db.models.transaction import Transaction
from src.main.db.steps.base import BaseDbSteps


class TransactionDbSteps(BaseDbSteps):
    def get_for_account(self, account_id: int) -> list[Transaction]:
        query = select(Transaction).where(
            or_(Transaction.to_account_id == account_id, Transaction.from_account_id == account_id)
        ).order_by(Transaction.id)
        return [Transaction(**dict(row)) for row in self.connection.execute(query).mappings()]

    def has_transfer(self, from_account_id: int, to_account_id: int, amount: float) -> bool:
        query = select(Transaction.id).where(
            Transaction.transaction_type == "transfer",
            Transaction.amount == amount,
            Transaction.from_account_id == from_account_id,
            Transaction.to_account_id == to_account_id,
        ).limit(1)
        return self.connection.execute(query).scalar_one_or_none() is not None
