import os

import allure
from dotenv import load_dotenv
from requests import Response

from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_user_response import CreateUserResponse
from src.main.api.requesters.crud_requester import CrudRequester
from src.main.api.requesters.endepont import Endepoint
from src.main.api.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs


class AdminSteps:
    @staticmethod
    def valid_create_user(user_request: CreateUserRequest) -> CreateUserResponse:
        with allure.step(f"Создаём пользователя {user_request.username}"):
            response = ValidateCrudRequester(
                request_spec=RequestSpecs.authorization_headers(**AdminSteps.credentials()),
                endpoint=Endepoint.ADMIN_CREATE_USER,
                response_spec=ResponseSpecs.response_ok,
            ).post(user_request)
            return response

    @staticmethod
    def credentials() -> dict[str, str]:
        load_dotenv()
        return {"username": os.getenv("SCAMBANK_ADMIN_USERNAME", "admin"), "password": os.environ["SCAMBANK_ADMIN_PASSWORD"]}

    @staticmethod
    def invalid_create_user(user_request: CreateUserRequest) -> Response:
        with allure.step(f"Пытаемся создать пользователя {user_request.username} с некорректными данными"):
            return CrudRequester(
                request_spec=RequestSpecs.authorization_headers(**AdminSteps.credentials()),
                endpoint=Endepoint.ADMIN_CREATE_USER,
                response_spec=ResponseSpecs.response_bad_request,
            ).post(user_request)

    @staticmethod
    def valid_delete_user(user_id: int) -> None:
        with allure.step(f"Удаляем пользователя с ID {user_id}"):
            CrudRequester(
                request_spec=RequestSpecs.authorization_headers(**AdminSteps.credentials()),
                endpoint=Endepoint.ADMIN_DELETE_USER,
                response_spec=ResponseSpecs.response_ok,
            ).delete(params=user_id)

    @staticmethod
    def invalid_create_account() -> Response:
        with allure.step("Пытаемся создать счёт от имени администратора"):
            return CrudRequester(
                request_spec=RequestSpecs.authorization_headers(**AdminSteps.credentials()),
                endpoint=Endepoint.ACCOUNT_CREATE,
                response_spec=ResponseSpecs.response_forbidden,
            ).post()
