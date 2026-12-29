from src.main.api.models.base_models import BaseModel


class LoginUser(BaseModel):
    username: str
    role: str


class LoginResponse(BaseModel):
    token: str
    user: LoginUser
