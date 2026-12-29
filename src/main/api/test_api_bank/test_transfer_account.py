from __future__ import annotations

from functools import partial

import allure
import pytest

from src.main.api.conctants.error_messages import ErrorMessages
from src.main.api.generators.create_user_factory import CreateUserRequestFactory
from src.main.api.generators.transfer_account_factory import TransferAccountFactory
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.error_response import ErrorResponse
from src.main.api.steps import AdminSteps, UserSteps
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
    def test_transfer_account(self, create_user: CreateUserRequest, deposit: CreateAccountResponse, amount_transfer: float, account_db_steps: AccountDbSteps, transaction_db_steps: TransactionDbSteps):
        receiver_account = UserSteps.valid_create_account(create_user.username, create_user.password)

        transfer_request = TransferAccountFactory.build(fromAccountId=deposit.id, toAccountId=receiver_account.id, amount=amount_transfer)

        transfer_response = UserSteps.valid_transfer_account(transfer_request, create_user.username, create_user.password)
        sender_balance_db = account_db_steps.get_balance(deposit.id)
        receiver_balance_db = account_db_steps.get_balance(receiver_account.id)
        transactions = transaction_db_steps.get_for_account(deposit.id)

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
        assert any(row.transaction_type == "transfer" and row.amount == amount_transfer and row.from_account_id == deposit.id and row.to_account_id == receiver_account.id for row in transactions), (
            f"В БД не найдена транзакция перевода {amount_transfer} со счёта {deposit.id} на счёт {receiver_account.id}"
        )

    @pytest.mark.parametrize(
        "amount_transfer",
        [
            pytest.param(499, id="below_minimum"),
            pytest.param(10_001, id="above_maximum"),
        ],
    )
    def test_transfer_account_about_limit(self, create_user: CreateUserRequest, deposit: CreateAccountResponse, amount_transfer: float):
        receiver_account = UserSteps.valid_create_account(create_user.username, create_user.password)
        sender_balance_before = deposit.balance

        transfer_request = TransferAccountFactory.build(fromAccountId=deposit.id, toAccountId=receiver_account.id, amount=amount_transfer)

        response = UserSteps.invalid_transfer_account_bad_request(transfer_request, create_user.username, create_user.password
                                                                  )
        response_error = ErrorResponse.model_validate_json(response.content)

        assert response_error.error == ErrorMessages.TRANSFER_AMOUNT_OUT_OF_RANGE, (
            f"Для суммы {amount_transfer} ожидали ошибку ограничения перевода, получили: {response_error.error}"
        )

        sender_account = UserSteps.valid_get_transactions(deposit.id, create_user.username, create_user.password)
        updated_receiver = UserSteps.valid_get_transactions(receiver_account.id, create_user.username, create_user.password)

        assert sender_account.balance == sender_balance_before, (
            f"Баланс отправителя изменился после отклонённого перевода. "
            f"Ожидалось {sender_balance_before}, получено {sender_account.balance}. "
            f"Ошибка сервера: {response_error.error}"
        )
        assert updated_receiver.balance == 0 and updated_receiver.transactions == [], (
            "После отклонённого перевода изменился баланс или список транзакций получателя"
        )

    def test_transfer_account_insufficient_funds(self, create_user: CreateUserRequest, deposit: CreateAccountResponse):
        empty_account = UserSteps.valid_create_account(create_user.username, create_user.password)
        funded_balance_before = deposit.balance

        transfer_request = TransferAccountFactory.build(fromAccountId=empty_account.id, toAccountId=deposit.id)

        response = UserSteps.invalid_transfer_account(transfer_request, create_user.username, create_user.password
                                                      )
        response_error = ErrorResponse.model_validate_json(response.content)

        assert response_error.error == ErrorMessages.INSUFFICIENT_FUNDS.format(
            balance=0.0, amount=transfer_request.amount
        ), f"Ожидали ошибку нехватки средств для перевода {transfer_request.amount}, получили: {response_error.error}"

        updated_sender = UserSteps.valid_get_transactions(empty_account.id, create_user.username, create_user.password)
        updated_receiver = UserSteps.valid_get_transactions(deposit.id, create_user.username, create_user.password)

        assert updated_sender.balance == 0 and updated_sender.transactions == [], (
            f"После отклонённого перевода ожидали нулевой баланс и пустую историю отправителя, "
            f"получили баланс {updated_sender.balance} и транзакции {updated_sender.transactions}"
        )
        assert updated_receiver.balance == funded_balance_before, (
            f"После отклонённого перевода ожидали баланс получателя {funded_balance_before}, "
            f"получили {updated_receiver.balance}"
        )

    def test_transfer_account_to_missing_account(self, create_user: CreateUserRequest, deposit: CreateAccountResponse):
        receiver_account = UserSteps.valid_create_account(create_user.username, create_user.password)
        missing_account_id = max(deposit.id, receiver_account.id) + 1_000_000
        balance_before = deposit.balance

        transfer_request = TransferAccountFactory.build(fromAccountId=deposit.id, toAccountId=missing_account_id)

        response = UserSteps.invalid_transfer_account_not_found(transfer_request, create_user.username, create_user.password
                                                                )
        response_error = ErrorResponse.model_validate_json(response.content)

        assert response_error.error == ErrorMessages.ACCOUNT_NOT_FOUND.format(account_id=missing_account_id), (
            f"Для несуществующего счёта {missing_account_id} ожидали ошибку поиска счёта, получили: {response_error.error}"
        )

        updated_sender = UserSteps.valid_get_transactions(deposit.id, create_user.username, create_user.password)

        assert updated_sender.balance == balance_before, (
            f"После отклонённого перевода ожидали баланс отправителя {balance_before}, получили {updated_sender.balance}"
        )

    def test_transfer_account_from_foreign_account(self, create_user: CreateUserRequest, request: pytest.FixtureRequest):
        other_request = CreateUserRequestFactory.build(role=UserSteps.role)

        other_response = AdminSteps.valid_create_user(other_request)
        request.addfinalizer(partial(AdminSteps.valid_delete_user, other_response.id))
        source_account = UserSteps.valid_create_account(create_user.username, create_user.password)
        destination_account = UserSteps.valid_create_account(other_request.username, other_request.password)

        transfer_request = TransferAccountFactory.build(fromAccountId=source_account.id, toAccountId=destination_account.id)

        response = UserSteps.invalid_transfer_account_not_found(transfer_request, other_request.username, other_request.password)
        error = ErrorResponse.model_validate_json(response.content)

        assert error.error == ErrorMessages.FOREIGN_ACCOUNT.format(account_id=source_account.id, user_id=other_response.id), (
            f"При переводе с чужого счёта {source_account.id} ожидали ошибку доступа, получили: {error.error}"
        )

        source_after = UserSteps.valid_get_transactions(source_account.id, create_user.username, create_user.password)
        destination_after = UserSteps.valid_get_transactions(destination_account.id, other_request.username, other_request.password)

        assert source_after.balance == 0 and source_after.transactions == [], (
            f"После отклонённого перевода ожидали нулевой баланс и пустую историю отправителя, "
            f"получили баланс {source_after.balance} и транзакции {source_after.transactions}"
        )
        assert destination_after.balance == 0 and destination_after.transactions == [], (
            f"После отклонённого перевода ожидали нулевой баланс и пустую историю получателя, "
            f"получили баланс {destination_after.balance} и транзакции {destination_after.transactions}"
        )
