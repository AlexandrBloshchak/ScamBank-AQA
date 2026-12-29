import allure

from src.main.api.generators.login_user_factory import LoginUserFactory
from src.main.api.models.login_user_request import LoginRequest
from src.main.api.models.login_user_response import LoginResponse
from src.main.api.requesters.endepont import Endepoint
from src.main.api.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.specs.response_specs import ResponseSpecs


class RequestSpecs:
    @staticmethod
    def base_headers() -> dict[str, str]:
        return {
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

    @staticmethod
    def valid_login(login_request: LoginRequest) -> LoginResponse:
        with allure.step(f"Авторизуем пользователя {login_request.username}"):
            return ValidateCrudRequester(
                request_spec=RequestSpecs.base_headers(),
                endpoint=Endepoint.AUTH_LOGIN,
                response_spec=ResponseSpecs.response_ok,
            ).post(login_request)

    @staticmethod
    def authorization_headers(username: str, password: str) -> dict[str, str]:
        login_request = LoginUserFactory.build(username=username, password=password)
        login = RequestSpecs.valid_login(login_request)
        return {**RequestSpecs.base_headers(), "Authorization": f"Bearer {login.token}"}
