from __future__ import annotations

import allure
import pytest

from src.main.api.conctants.error_messages import ErrorMessages
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.error_response import ErrorResponse, TokenErrorResponse
from src.main.api.steps import AdminSteps, UserSteps
from src.main.db.steps.account_steps import AccountDbSteps


@pytest.mark.api
@allure.tag("счета")
class TestCreateAccount:
    def test_create_bank_account(self, create_user: CreateUserRequest, account_db_steps: AccountDbSteps):
        create_account_response = UserSteps.valid_create_account(create_user.username, create_user.password)
        assert create_account_response.balance == 0
        assert account_db_steps.get_balance(create_account_response.id) == 0,\
        f"Ожидался баланс в БД равным 0, пришел {account_db_steps.get_balance(create_account_response.id)}"

    def test_create_account_invalid_token(self):
        response = UserSteps.invalid_create_account(token="invalid-token")
        error = TokenErrorResponse.model_validate_json(response.content)
        assert error.message == ErrorMessages.INVALID_JWT_TOKEN

    def test_admin_cannot_create_account(self):
        response = AdminSteps.invalid_create_account()
        error = ErrorResponse.model_validate_json(response.content)
        assert error.error == ErrorMessages.ADMIN_CANNOT_CREATE_ACCOUNT

    def test_user_cannot_create_third_account(self, create_user: CreateUserRequest):
        first_account = UserSteps.valid_create_account(create_user.username, create_user.password)
        second_account = UserSteps.valid_create_account(create_user.username, create_user.password)
        assert first_account.id != second_account.id

        response = UserSteps.invalid_create_account_limit(create_user.username, create_user.password)
        error = ErrorResponse.model_validate_json(response.content)
        assert error.error == ErrorMessages.ACCOUNT_LIMIT_REACHED
