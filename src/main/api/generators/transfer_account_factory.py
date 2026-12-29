from polyfactory import Require
from polyfactory.factories.pydantic_factory import ModelFactory

from src.main.api.models.transfer_account_request import TransferAccountRequest


class TransferAccountFactory(ModelFactory[TransferAccountRequest]):
    fromAccountId = Require()
    toAccountId = Require()

    @classmethod
    def amount(cls) -> float:
        return round(cls.__random__.uniform(500, 10_000), 2)
