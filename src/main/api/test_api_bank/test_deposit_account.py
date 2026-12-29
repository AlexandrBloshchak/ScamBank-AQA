from __future__ import annotations

import allure
import pytest

from src.main.api.conctants.error_messages import ErrorMessages
from src.main.api.generators.deposit_account_factory import DepositAccountFactory
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.error_response import ErrorResponse
from src.main.api.steps import UserSteps
from src.main.db.steps.account_steps import AccountDbSteps
from src.main.db.steps.transaction_steps import TransactionDbSteps


@pytest.mark.api
@allure.tag("пополнение")
class TestDepositAccount:
    # Swagger исключает нижнюю границу 1000, хотя по требованиям пополнение на 1000 допустимо.
    def test_deposit_account(self, create_user: CreateUserRequest, create_account: CreateAccountResponse, account_db_steps: AccountDbSteps, transaction_db_steps: TransactionDbSteps):
        deposit_request = DepositAccountFactory.build(accountId=create_account.id)

        deposit_account_response = UserSteps.valid_deposit_account(deposit_request, create_user.username, create_user.password)
        db_balance = account_db_steps.get_balance(create_account.id)
        transactions = transaction_db_steps.get_for_account(create_account.id)

        assert deposit_account_response.balance == create_account.balance + deposit_request.amount, (
            f"Ожидали баланс {create_account.balance + deposit_request.amount}, получили {deposit_account_response.balance}"
        )
        assert db_balance == deposit_account_response.balance, (
            f"Ожидали баланс в БД {deposit_account_response.balance}, получили {db_balance}"
        )
        assert len(transactions) == 1, f"Ожидали одну транзакцию пополнения, получили {len(transactions)}"
        assert transactions[0].transaction_type == "deposit", (
            f"Ожидали тип транзакции deposit, получили {transactions[0].transaction_type}"
        )
        assert transactions[0].to_account_id == create_account.id, (
            f"Ожидали пополнение счёта {create_account.id}, получили счёт {transactions[0].to_account_id}"
        )
        assert transactions[0].amount == deposit_request.amount, (
            f"Ожидали сумму транзакции {deposit_request.amount}, получили {transactions[0].amount}"
        )

    @pytest.mark.parametrize(
        "amount",
        [
            pytest.param(999.0, id="below_minimum"),
            pytest.param(9_001.0, id="above_maximum"),
        ],
    )
    def test_deposit_amount_out_of_range(self, create_user: CreateUserRequest, create_account: CreateAccountResponse, amount: float):
        deposit_request = DepositAccountFactory.build(accountId=create_account.id, amount=amount)

        response = UserSteps.invalid_deposit_account_bad_request(deposit_request, create_user.username, create_user.password)
        error = ErrorResponse.model_validate_json(response.content)

        assert error.error == ErrorMessages.DEPOSIT_AMOUNT_OUT_OF_RANGE, (
            f"Ожидали ошибку {ErrorMessages.DEPOSIT_AMOUNT_OUT_OF_RANGE}, получили {error.error}"
        )

        updated_account = UserSteps.valid_get_transactions(create_account.id, create_user.username, create_user.password)

        assert updated_account.balance == create_account.balance, (
            f"После отказа ожидали баланс {create_account.balance}, получили {updated_account.balance}"
        )
        assert updated_account.transactions == [], (
            f"После отказа ожидали пустую историю транзакций, получили {updated_account.transactions}"
        )
