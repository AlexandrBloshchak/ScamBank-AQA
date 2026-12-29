from __future__ import annotations

from polyfactory import Require
from polyfactory.factories.pydantic_factory import ModelFactory

from src.main.api.models.credit_account_request import CreditAccountRequest


class CreditAccountFactory(ModelFactory[CreditAccountRequest]):
    accountId = Require()

    @classmethod
    def amount(cls) -> float:
        return round(cls.__random__.uniform(5_000, 15_000), 2)

    @classmethod
    def termMonths(cls) -> int:
        return cls.__random__.randint(3, 24)
