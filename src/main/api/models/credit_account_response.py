from src.main.api.models.base_models import BaseModel


class CreditAccountResponse(BaseModel):
    id: int
    amount: float
    termMonths: int
    balance: float
    creditId: int
