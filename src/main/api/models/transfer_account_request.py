from src.main.api.models.base_models import BaseModel


class TransferAccountRequest(BaseModel):
    fromAccountId: int
    toAccountId: int
    amount: float
