from __future__ import annotations

import allure
import pytest

from src.main.api.conctants.error_messages import ErrorMessages
from src.main.api.generators.create_user_factory import CreateUserRequestFactory
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.error_response import ErrorResponse
from src.main.api.steps import AdminSteps, UserSteps
from src.main.db.steps.user_steps import UserDbSteps


@pytest.mark.api
@allure.tag("пользователи")
class TestUserCreate:
    def test_create_user(self, user_db_steps: UserDbSteps):
        user_request = CreateUserRequestFactory.build(role=UserSteps.role)

        create_user_response = AdminSteps.valid_create_user(user_request)
        db_username = user_db_steps.get_username(create_user_response.id)

        assert create_user_response.username == user_request.username, (
            f"Ожидали имя пользователя {user_request.username}, получили {create_user_response.username}"
        )
        assert create_user_response.role == user_request.role, (
            f"Ожидали роль {user_request.role}, получили {create_user_response.role}"
        )
        assert db_username == user_request.username, (
            f"Ожидали имя пользователя в БД {user_request.username}, получили {db_username}"
        )

    def test_user_cannot_create_user(self, create_user: CreateUserRequest):
        user_request = CreateUserRequestFactory.build(role=UserSteps.role)

        response = UserSteps.invalid_create_user(user_request, create_user.username, create_user.password)
        error = ErrorResponse.model_validate_json(response.content)

        assert error.error == ErrorMessages.ADMIN_ACCESS_REQUIRED, (
            f"Ожидали ошибку {ErrorMessages.ADMIN_ACCESS_REQUIRED}, получили {error.error}"
        )

    @pytest.mark.parametrize(
        ("username", "expected_error"),
        [
            pytest.param("ab", ErrorMessages.USERNAME_TOO_SHORT, id="too_short"),
            pytest.param("abcdefghijklmnop", ErrorMessages.USERNAME_TOO_LONG, id="too_long"),
            pytest.param("ab_", ErrorMessages.USERNAME_INVALID_CHARS, id="special_character"),
            pytest.param("абв", ErrorMessages.USERNAME_INVALID_CHARS, id="non_latin"),
        ],
    )
    def test_create_user_with_wrong_username(self, username: str, expected_error: ErrorMessages):
        user_request = CreateUserRequestFactory.build(role=UserSteps.role, username=username)

        response = AdminSteps.invalid_create_user(user_request)
        error = ErrorResponse.model_validate_json(response.content)

        assert error.error == expected_error, (
            f"Ожидали ошибку имени пользователя {expected_error}, получили {error.error}"
        )

    @pytest.mark.parametrize(
        ("password", "expected_errors"),
        [
            pytest.param(
                " ",
                (
                    ErrorMessages.PASSWORD_TOO_SHORT,
                    ErrorMessages.PASSWORD_INVALID_CHARS,
                    ErrorMessages.PASSWORD_NO_UPPERCASE,
                    ErrorMessages.PASSWORD_NO_LOWERCASE,
                    ErrorMessages.PASSWORD_NO_NUMBER,
                    ErrorMessages.PASSWORD_NO_SPECIAL,
                ),
                id="space",
            ),
            pytest.param(
                "password",
                (ErrorMessages.PASSWORD_NO_UPPERCASE, ErrorMessages.PASSWORD_NO_NUMBER, ErrorMessages.PASSWORD_NO_SPECIAL),
                id="lowercase_only",
            ),
            pytest.param(
                "PASSWORD",
                (ErrorMessages.PASSWORD_NO_LOWERCASE, ErrorMessages.PASSWORD_NO_NUMBER, ErrorMessages.PASSWORD_NO_SPECIAL),
                id="uppercase_only",
            ),
            pytest.param(
                "!!!!!!!!",
                (ErrorMessages.PASSWORD_NO_UPPERCASE, ErrorMessages.PASSWORD_NO_LOWERCASE, ErrorMessages.PASSWORD_NO_NUMBER),
                id="special_only",
            ),
            pytest.param(
                "12345678",
                (ErrorMessages.PASSWORD_NO_UPPERCASE, ErrorMessages.PASSWORD_NO_LOWERCASE, ErrorMessages.PASSWORD_NO_SPECIAL),
                id="digits_only",
            ),
            pytest.param(
                "Password",
                (ErrorMessages.PASSWORD_NO_NUMBER, ErrorMessages.PASSWORD_NO_SPECIAL),
                id="letters_only",
            ),
            pytest.param(
                "password1",
                (ErrorMessages.PASSWORD_NO_UPPERCASE, ErrorMessages.PASSWORD_NO_SPECIAL),
                id="without_uppercase_and_special",
            ),
            pytest.param(
                "1234567!",
                (ErrorMessages.PASSWORD_NO_UPPERCASE, ErrorMessages.PASSWORD_NO_LOWERCASE),
                id="without_letters",
            ),
            pytest.param(
                "Abcdef1!Ж",
                (ErrorMessages.PASSWORD_INVALID_CHARS,),
                id="non_latin",
            ),
        ],
    )
    def test_create_user_with_wrong_password(self, password: str, expected_errors: tuple[ErrorMessages, ...]):
        user_request = CreateUserRequestFactory.build(role=UserSteps.role, password=password)

        response = AdminSteps.invalid_create_user(user_request)
        error = ErrorResponse.model_validate_json(response.content)

        assert error.error.splitlines() == list(expected_errors), (
            f"Ожидали ошибки пароля {list(expected_errors)}, получили {error.error.splitlines()}"
        )
