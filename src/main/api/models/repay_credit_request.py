from src.main.api.models.base_models import BaseModel


class RepayCreditRequest(BaseModel):
    creditId: int
    accountId: int
    amount: float
