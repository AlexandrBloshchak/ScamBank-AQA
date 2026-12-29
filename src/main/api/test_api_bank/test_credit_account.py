from __future__ import annotations

import allure
import pytest

from src.main.api.conctants.error_messages import ErrorMessages
from src.main.api.generators.credit_account_factory import CreditAccountFactory
from src.main.api.generators.repay_credit_factory import RepayCreditFactory
from src.main.api.helpers.helpers_api import HelpersApi
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.error_response import ErrorResponse
from src.main.api.steps import CreditSteps, UserSteps
from src.main.db.steps.account_steps import AccountDbSteps
from src.main.db.steps.credit_steps import CreditDbSteps


@pytest.mark.api
@allure.tag("кредиты")
class TestCreditAccount:
    def test_user_cannot_request_credit(self, create_user: CreateUserRequest, create_account: CreateAccountResponse):
        credit_request = CreditAccountFactory.build(accountId=create_account.id)

        response = UserSteps.invalid_request_credit(credit_request, create_user.username, create_user.password)

        assert ErrorMessages.CREDIT_ACCESS_REQUIRED in response.text, (
            f"Ожидали отказ в выдаче кредита обычному пользователю: {ErrorMessages.CREDIT_ACCESS_REQUIRED}"
        )

        updated = UserSteps.valid_get_transactions(create_account.id, create_user.username, create_user.password)

        assert updated.balance == create_account.balance, (
            f"После отказа баланс счёта должен остаться {create_account.balance}, получили {updated.balance}"
        )

    # Успешный ответ стенда содержит id вместо accountId из Swagger; повторный кредит проверяется отдельно как отказ.
    @pytest.mark.parametrize("role", [CreditSteps.role])
    @pytest.mark.parametrize(
        "amount_credit",
        [
            pytest.param(5_000, id="minimum_amount"),
            pytest.param(15_000, id="maximum_amount"),
        ],
    )
    def test_request_credit_account(self, create_user: CreateUserRequest, amount_credit: float, helpers_api: HelpersApi, account_db_steps: AccountDbSteps, credit_db_steps: CreditDbSteps):
        create_account = CreditSteps.valid_create_account(create_user.username, create_user.password)

        credit_response, updated_account = helpers_api.request_credit_and_get_transactions(create_account.id, amount_credit, create_user.username, create_user.password)

        expected_balance = create_account.balance + amount_credit

        assert credit_response.amount == amount_credit, (
            f"Ожидали сумму кредита {amount_credit}, "
            f"получили {credit_response.amount}"
        )
        assert updated_account.balance == expected_balance, (
            f"Ожидали баланс счёта {expected_balance}, "
            f"получили {updated_account.balance}"
        )
        assert account_db_steps.get_balance(create_account.id) == expected_balance, (
            f"В БД баланс счёта {create_account.id} должен быть {expected_balance}"
        )
        assert credit_db_steps.get_account_id(credit_response.creditId) == create_account.id, (
            f"В БД кредит {credit_response.creditId} должен относиться к счёту {create_account.id}"
        )
        assert credit_db_steps.get_amount(credit_response.creditId) == amount_credit, (
            f"В БД сумма кредита {credit_response.creditId} должна быть {amount_credit}"
        )
        assert credit_db_steps.get_balance(credit_response.creditId) == -amount_credit, (
            f"В БД долг по кредиту {credit_response.creditId} должен быть {-amount_credit}"
        )

    @pytest.mark.parametrize("role", [CreditSteps.role])
    @pytest.mark.parametrize(
        "amount_credit",
        [
            pytest.param(4_999.0, id="below_minimum"),
            pytest.param(15_001.0, id="above_maximum"),
        ],
    )
    def test_cannot_request_credit_with_invalid_amount(self, create_user: CreateUserRequest, amount_credit: float):
        account = CreditSteps.valid_create_account(create_user.username, create_user.password)
        request = CreditAccountFactory.build(accountId=account.id, amount=amount_credit)

        response = CreditSteps.invalid_request_credit_bad_request(request, create_user.username, create_user.password)
        error = ErrorResponse.model_validate_json(response.content)

        assert error.error == ErrorMessages.CREDIT_AMOUNT_OUT_OF_RANGE, (
            f"Для суммы кредита {amount_credit} ожидали ошибку {ErrorMessages.CREDIT_AMOUNT_OUT_OF_RANGE}, получили {error.error}"
        )

        updated = CreditSteps.valid_get_transactions(account.id, create_user.username, create_user.password)

        assert updated.balance == account.balance, (
            f"После отказа баланс счёта должен остаться {account.balance}, получили {updated.balance}"
        )

    @pytest.mark.parametrize("role", [CreditSteps.role])
    @pytest.mark.parametrize(
        "use_second_account",
        [
            pytest.param(False, id="same_account"),
            pytest.param(True, id="another_account"),
        ],
    )
    def test_cannot_request_second_active_credit(self, create_user: CreateUserRequest, use_second_account: bool):
        first_account = CreditSteps.valid_create_account(create_user.username, create_user.password)
        second_account = (
            CreditSteps.valid_create_account(create_user.username, create_user.password)
            if use_second_account else first_account
        )
        first_request = CreditAccountFactory.build(accountId=first_account.id)

        CreditSteps.valid_request_credit(first_request, create_user.username, create_user.password)

        before = CreditSteps.valid_get_transactions(second_account.id, create_user.username, create_user.password)

        second_request = CreditAccountFactory.build(accountId=second_account.id)

        response = CreditSteps.invalid_request_credit(second_request, create_user.username, create_user.password)
        error = ErrorResponse.model_validate_json(response.content)

        assert error.error == ErrorMessages.ACTIVE_CREDIT_EXISTS, (
            f"При повторном запросе кредита ожидали ошибку {ErrorMessages.ACTIVE_CREDIT_EXISTS}, получили {error.error}"
        )

        after = CreditSteps.valid_get_transactions(second_account.id, create_user.username, create_user.password)

        assert after.balance == before.balance, (
            f"После отказа баланс счёта должен остаться {before.balance}, получили {after.balance}"
        )

    @pytest.mark.parametrize("role", [CreditSteps.role])
    def test_cannot_repay_credit_partially(self, create_user: CreateUserRequest):
        account = CreditSteps.valid_create_account(create_user.username, create_user.password)
        credit_request = CreditAccountFactory.build(accountId=account.id)

        credit = CreditSteps.valid_request_credit(credit_request, create_user.username, create_user.password)
        before = CreditSteps.valid_get_transactions(account.id, create_user.username, create_user.password)

        repay_request = RepayCreditFactory.build(creditId=credit.creditId, accountId=account.id, amount=round(credit.amount / 2, 2))

        response = CreditSteps.invalid_repay_credit(repay_request, create_user.username, create_user.password)
        error = ErrorResponse.model_validate_json(response.content)
        credit_balance = f"{credit.amount:.2f}".rstrip("0").rstrip(".")

        assert error.error == ErrorMessages.PARTIAL_REPAYMENT.format(credit_balance=credit_balance), (
            f"При частичном погашении ожидали ошибку о долге {credit_balance}, получили {error.error}"
        )

        after = CreditSteps.valid_get_transactions(account.id, create_user.username, create_user.password)

        assert after.balance == before.balance, (
            f"После отказа в частичном погашении баланс должен остаться {before.balance}, получили {after.balance}"
        )

    @pytest.mark.parametrize("role", [CreditSteps.role])
    def test_credit_account_repay(self, create_user: CreateUserRequest):
        account = CreditSteps.valid_create_account(create_user.username, create_user.password)
        credit_request = CreditAccountFactory.build(accountId=account.id)

        credit = CreditSteps.valid_request_credit(credit_request, create_user.username, create_user.password)

        repay_request = RepayCreditFactory.build(creditId=credit.creditId, accountId=account.id, amount=credit.amount)

        repay_response = CreditSteps.valid_repay_credit(repay_request, create_user.username, create_user.password)

        assert repay_response.creditId == credit.creditId, (
            f"Ожидали погашение кредита {credit.creditId}, получили {repay_response.creditId}"
        )
        assert repay_response.amountDeposited == credit.amount, (
            f"Ожидали сумму внесения {credit.amount}, получили {repay_response.amountDeposited}"
        )

        updated = CreditSteps.valid_get_transactions(account.id, create_user.username, create_user.password)

        assert updated.balance == account.balance, (
            f"После полного погашения баланс счёта должен быть {account.balance}, получили {updated.balance}"
        )
