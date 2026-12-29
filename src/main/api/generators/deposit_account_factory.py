from polyfactory import Require
from polyfactory.factories.pydantic_factory import ModelFactory

from src.main.api.models.deposit_account_request import DepositAccountRequest


class DepositAccountFactory(ModelFactory[DepositAccountRequest]):
    accountId = Require()

    @classmethod
    def amount(cls) -> float:
        return round(cls.__random__.uniform(1_000, 9_000), 2)
