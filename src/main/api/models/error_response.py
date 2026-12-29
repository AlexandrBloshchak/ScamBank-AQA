from src.main.api.models.base_models import BaseModel


class ErrorResponse(BaseModel):
    error: str


class TokenErrorResponse(BaseModel):
    code: int
    message: str
