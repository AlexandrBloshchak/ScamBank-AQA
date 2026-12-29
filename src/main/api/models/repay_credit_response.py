from src.main.api.models.base_models import BaseModel


class RepayCreditResponse(BaseModel):
    creditId: int
    amountDeposited: float
