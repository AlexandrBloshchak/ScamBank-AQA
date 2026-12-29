from src.main.api.models.base_models import BaseModel


class TransferAccountResponse(BaseModel):
    fromAccountId: int
    toAccountId: int
    fromAccountIdBalance: float
