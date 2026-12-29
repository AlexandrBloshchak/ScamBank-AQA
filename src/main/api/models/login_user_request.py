from src.main.api.models.base_models import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str
