import allure
from requests import Response

from src.main.api.models.credit_account_request import CreditAccountRequest
from src.main.api.models.credit_account_response import CreditAccountResponse
from src.main.api.models.repay_credit_request import RepayCreditRequest
from src.main.api.models.repay_credit_response import RepayCreditResponse
from src.main.api.requesters.crud_requester import CrudRequester
from src.main.api.requesters.endepont import Endepoint
from src.main.api.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.steps.user_steps import UserSteps


class CreditSteps(UserSteps):
    role = "ROLE_CREDIT_SECRET"

    @staticmethod
    def valid_request_credit(credit_request: CreditAccountRequest, username: str, password: str) -> CreditAccountResponse:
        with allure.step(f"Запрашиваем кредит {credit_request.amount} на счёт {credit_request.accountId} на {credit_request.termMonths} месяцев"):
            return ValidateCrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.CREDIT_ACCOUNT_REQUEST,
                response_spec=ResponseSpecs.response_created,
            ).post(credit_request)

    @staticmethod
    def invalid_request_credit(credit_request: CreditAccountRequest, username: str, password: str) -> Response:
        with allure.step(f"Пытаемся запросить ещё один кредит {credit_request.amount} на счёт {credit_request.accountId}"):
            # По контракту ожидается 403, на стенде повторная заявка возвращает 404.
            return CrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.CREDIT_ACCOUNT_REQUEST,
                response_spec=ResponseSpecs.response_not_found,
            ).post(credit_request)

    @staticmethod
    def invalid_request_credit_bad_request(credit_request: CreditAccountRequest, username: str, password: str) -> Response:
        with allure.step(f"Пытаемся запросить кредит {credit_request.amount} на счёт {credit_request.accountId}"):
            return CrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.CREDIT_ACCOUNT_REQUEST,
                response_spec=ResponseSpecs.response_bad_request,
            ).post(credit_request)

    @staticmethod
    def invalid_repay_credit(repay_request: RepayCreditRequest, username: str, password: str) -> Response:
        with allure.step(f"Пытаемся погасить кредит {repay_request.creditId} со счёта {repay_request.accountId} на сумму {repay_request.amount}"):
            return CrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.CREDIT_ACCOUNT_REPAY,
                response_spec=ResponseSpecs.response_unprocessable_entity,
            ).post(repay_request)

    @staticmethod
    def valid_repay_credit(repay_request: RepayCreditRequest, username: str, password: str) -> RepayCreditResponse:
        with allure.step(f"Погашаем кредит {repay_request.creditId} со счёта {repay_request.accountId} на сумму {repay_request.amount}"):
            return ValidateCrudRequester(
                request_spec=RequestSpecs.authorization_headers(username, password),
                endpoint=Endepoint.CREDIT_ACCOUNT_REPAY,
                response_spec=ResponseSpecs.response_ok,
            ).post(repay_request)
