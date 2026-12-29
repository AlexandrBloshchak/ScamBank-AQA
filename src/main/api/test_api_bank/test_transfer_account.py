from __future__ import annotations

import allure
import pytest

from src.main.api.conctants.error_messages import ErrorMessages
from src.main.api.generators.transfer_account_factory import TransferAccountFactory
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.error_response import ErrorResponse
from src.main.api.steps import UserSteps
from src.main.db.steps.account_steps import AccountDbSteps
from src.main.db.steps.transaction_steps import TransactionDbSteps


@pytest.mark.api
@allure.tag("переводы")
class TestTransferAccount:
    # Swagger исключает нижнюю границу 500, но по требованиям и на стенде такой перевод успешен.
    @pytest.mark.parametrize(
        "amount_transfer",
        [
            pytest.param(500, id="minimum_amount"),
            pytest.param(500.75, id="fractional_amount"),
            pytest.param(10_000, id="maximum_amount"),
        ],
    )
    def test_transfer_account(self, create_user: CreateUserRequest, deposit: CreateAccountResponse, second_account: CreateAccountResponse, amount_transfer: float, account_db_steps: AccountDbSteps, transaction_db_steps: TransactionDbSteps):
        transfer_request = TransferAccountFactory.build(fromAccountId=deposit.id, toAccountId=second_account.id, amount=amount_transfer)

        transfer_response = UserSteps.valid_transfer_account(transfer_request, create_user.username, create_user.password)
        sender_balance_db = account_db_steps.get_balance(deposit.id)
        receiver_balance_db = account_db_steps.get_balance(second_account.id)
        transfer_in_db = transaction_db_steps.has_transfer(deposit.id, second_account.id, amount_transfer)

        assert transfer_response.fromAccountIdBalance == deposit.balance - amount_transfer, (
            f"После перевода ожидали баланс отправителя {deposit.balance - amount_transfer}, "
            f"получили {transfer_response.fromAccountIdBalance}"
        )
        assert sender_balance_db == transfer_response.fromAccountIdBalance, (
            f"В БД баланс отправителя должен совпадать с ответом API: "
            f"ожидали {transfer_response.fromAccountIdBalance}, получили {sender_balance_db}"
        )
        assert receiver_balance_db == amount_transfer, (
            f"В БД ожидали баланс получателя {amount_transfer} после перевода, получили {receiver_balance_db}"
        )
        assert transfer_in_db, (
            f"В БД не найдена транзакция перевода {amount_transfer} со счёта {deposit.id} на счёт {second_account.id}"
        )

    @pytest.mark.parametrize(
        "amount_transfer",
        [
            pytest.param(499, id="below_minimum"),
            pytest.param(10_001, id="above_maximum"),
        ],
    )
    def test_transfer_account_about_limit(self, create_user: CreateUserRequest, deposit: CreateAccountResponse, second_account: CreateAccountResponse, amount_transfer: float):
        transfer_request = TransferAccountFactory.build(fromAccountId=deposit.id, toAccountId=second_account.id, amount=amount_transfer)

        response = UserSteps.invalid_transfer_account_bad_request(transfer_request, create_user.username, create_user.password)
        response_error = ErrorResponse.model_validate_json(response.content)

        assert response_error.error == ErrorMessages.TRANSFER_AMOUNT_OUT_OF_RANGE, (
            f"Для суммы {amount_transfer} ожидали ошибку ограничения перевода, получили: {response_error.error}"
        )

    def test_transfer_account_insufficient_funds(self, create_user: CreateUserRequest, deposit: CreateAccountResponse, second_account: CreateAccountResponse):
        transfer_request = TransferAccountFactory.build(fromAccountId=second_account.id, toAccountId=deposit.id)

        response = UserSteps.invalid_transfer_account(transfer_request, create_user.username, create_user.password)
        response_error = ErrorResponse.model_validate_json(response.content)

        assert response_error.error == ErrorMessages.INSUFFICIENT_FUNDS.format(
            balance=0.0, amount=transfer_request.amount
        ), f"Ожидали ошибку нехватки средств для перевода {transfer_request.amount}, получили: {response_error.error}"

    def test_transfer_account_to_missing_account(self, create_user: CreateUserRequest, deposit: CreateAccountResponse, missing_account_id: int):
        transfer_request = TransferAccountFactory.build(fromAccountId=deposit.id, toAccountId=missing_account_id)

        response = UserSteps.invalid_transfer_account_not_found(transfer_request, create_user.username, create_user.password)
        response_error = ErrorResponse.model_validate_json(response.content)

        assert response_error.error == ErrorMessages.ACCOUNT_NOT_FOUND.format(account_id=missing_account_id), (
            f"Для несуществующего счёта {missing_account_id} ожидали ошибку поиска счёта, получили: {response_error.error}"
        )

    def test_transfer_account_from_foreign_account(self, foreign_transfer_accounts: tuple[CreateUserRequest, int, CreateAccountResponse, CreateAccountResponse]):
        other_request, other_user_id, source_account, destination_account = foreign_transfer_accounts
        transfer_request = TransferAccountFactory.build(fromAccountId=source_account.id, toAccountId=destination_account.id)

        response = UserSteps.invalid_transfer_account_not_found(transfer_request, other_request.username, other_request.password)
        error = ErrorResponse.model_validate_json(response.content)

        assert error.error == ErrorMessages.FOREIGN_ACCOUNT.format(account_id=source_account.id, user_id=other_user_id), (
            f"При переводе с чужого счёта {source_account.id} ожидали ошибку доступа, получили: {error.error}"
        )
