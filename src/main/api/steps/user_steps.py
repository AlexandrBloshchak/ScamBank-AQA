import allure
from requests import Response

from src.main.api.models.account_transactions_response import AccountTransactionsResponse
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_account_request import CreditAccountRequest
from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.models.deposit_account_response import DepositAccountResponse
from src.main.api.models.transfer_account_request import TransferAccountRequest
from src.main.api.models.transfer_account_response import TransferAccountResponse
from src.main.api.requesters.crud_requester import CrudRequester
from src.main.api.requesters.endepont import Endepoint
from src.main.api.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs


class UserSteps:
    role = "ROLE_USER"

    @staticmethod
    def invalid_create_user(user_request: CreateUserRequest, username: str, password: str) -> Response:
        with allure.step(f"Пытаемся создать пользователя {user_request.username} от имени {username}"):
            return CrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.ADMIN_CREATE_USER,
                response_spec=ResponseSpecs.response_unauthorized,
            ).post(user_request)

    @staticmethod
    def valid_create_account(username: str, password: str) -> CreateAccountResponse:
        with allure.step(f"Создаём счёт пользователю {username}"):
            return ValidateCrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.ACCOUNT_CREATE,
                response_spec=ResponseSpecs.response_created,
            ).post()

    @staticmethod
    def invalid_create_account(token: str) -> Response:
        with allure.step("Пытаемся создать счёт с некорректным токеном"):
            return CrudRequester(
                request_spec={**RequestSpecs.base_headers(), "Authorization": f"Bearer {token}"},
                endpoint=Endepoint.ACCOUNT_CREATE,
                response_spec=ResponseSpecs.response_unauthorized,
            ).post()

    @staticmethod
    def invalid_create_account_limit(username: str, password: str) -> Response:
        with allure.step(f"Пытаемся создать третий счёт пользователю {username}"):
            return CrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.ACCOUNT_CREATE,
                response_spec=ResponseSpecs.response_conflict,
            ).post()

    @staticmethod
    def valid_deposit_account(deposit_request: DepositAccountRequest, username: str, password: str) -> DepositAccountResponse:
        with allure.step(f"Пополняем счёт {deposit_request.accountId} на {deposit_request.amount}"):
            return ValidateCrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.DEPOSIT_ACCOUNT,
                response_spec=ResponseSpecs.response_ok,
            ).post(deposit_request)

    @staticmethod
    def invalid_deposit_account_bad_request(deposit_request: DepositAccountRequest, username: str, password: str) -> Response:
        with allure.step(f"Пытаемся пополнить счёт {deposit_request.accountId} на {deposit_request.amount}"):
            return CrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.DEPOSIT_ACCOUNT,
                response_spec=ResponseSpecs.response_bad_request,
            ).post(deposit_request)

    @staticmethod
    def valid_get_transactions(account_id: int, username: str, password: str) -> AccountTransactionsResponse:
        with allure.step(f"Получаем историю операций счёта {account_id} пользователя {username}"):
            return ValidateCrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.TRANSACTION_ACCOUNT,
                response_spec=ResponseSpecs.response_ok,
            ).get(params=account_id)

    @staticmethod
    def valid_transfer_account(transfer_request: TransferAccountRequest, username: str, password: str) -> TransferAccountResponse:
        with allure.step(f"Переводим {transfer_request.amount} со счёта {transfer_request.fromAccountId} на счёт {transfer_request.toAccountId}"):
            return ValidateCrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.TRANSFER_ACCOUNT,
                response_spec=ResponseSpecs.response_ok,
            ).post(transfer_request)

    @staticmethod
    def invalid_transfer_account(transfer_request: TransferAccountRequest, username: str, password: str) -> Response:
        with allure.step(f"Пытаемся перевести {transfer_request.amount} со счёта {transfer_request.fromAccountId} на счёт {transfer_request.toAccountId}"):
            return CrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.TRANSFER_ACCOUNT,
                response_spec=ResponseSpecs.response_unprocessable_entity,
            ).post(transfer_request)

    @staticmethod
    def invalid_transfer_account_bad_request(transfer_request: TransferAccountRequest, username: str, password: str) -> Response:
        with allure.step(f"Пытаемся перевести {transfer_request.amount} со счёта {transfer_request.fromAccountId} на счёт {transfer_request.toAccountId}"):
            return CrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.TRANSFER_ACCOUNT,
                response_spec=ResponseSpecs.response_bad_request,
            ).post(transfer_request)

    @staticmethod
    def invalid_transfer_account_not_found(transfer_request: TransferAccountRequest, username: str, password: str) -> Response:
        with allure.step(f"Пытаемся перевести {transfer_request.amount} со счёта {transfer_request.fromAccountId} на счёт {transfer_request.toAccountId}"):
            return CrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.TRANSFER_ACCOUNT,
                response_spec=ResponseSpecs.response_not_found,
            ).post(transfer_request)

    @staticmethod
    def invalid_request_credit(credit_request: CreditAccountRequest, username: str, password: str) -> Response:
        with allure.step(f"Пытаемся запросить кредит {credit_request.amount} на счёт {credit_request.accountId} от имени {username}"):
            return CrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.CREDIT_ACCOUNT_REQUEST,
                response_spec=ResponseSpecs.response_forbidden,
            ).post(credit_request)
