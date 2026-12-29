from src.main.api.models.base_models import BaseModel


class CreditAccountRequest(BaseModel):
    accountId: int
    amount: float
    termMonths: int
