from polyfactory import Require
from polyfactory.factories.pydantic_factory import ModelFactory

from src.main.api.models.login_user_request import LoginRequest


class LoginUserFactory(ModelFactory[LoginRequest]):
    username = Require()
    password = Require()
