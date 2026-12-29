from polyfactory import Require
from polyfactory.factories.pydantic_factory import ModelFactory

from src.main.api.models.repay_credit_request import RepayCreditRequest


class RepayCreditFactory(ModelFactory[RepayCreditRequest]):
    creditId = Require()
    accountId = Require()
    amount = Require()
