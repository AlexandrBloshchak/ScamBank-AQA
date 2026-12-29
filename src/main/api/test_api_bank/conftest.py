from collections.abc import Iterator
from functools import partial

import pytest
from sqlalchemy import Connection, Engine

from src.main.api.generators.create_user_factory import CreateUserRequestFactory
from src.main.api.generators.credit_account_factory import CreditAccountFactory
from src.main.api.generators.deposit_account_factory import DepositAccountFactory
from src.main.api.helpers.helpers_api import HelpersApi
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_account_response import CreditAccountResponse
from src.main.api.steps import AdminSteps, CreditSteps, UserSteps
from src.main.db.connections import create_db_engine
from src.main.db.steps.account_steps import AccountDbSteps
from src.main.db.steps.credit_steps import CreditDbSteps
from src.main.db.steps.transaction_steps import TransactionDbSteps
from src.main.db.steps.user_steps import UserDbSteps


@pytest.fixture
def role() -> str:
    return UserSteps.role


@pytest.fixture
def create_account(create_user: CreateUserRequest) -> CreateAccountResponse:
    return UserSteps.valid_create_account(create_user.username, create_user.password)

@pytest.fixture
def helpers_api() -> HelpersApi:
    return HelpersApi()


@pytest.fixture
def create_user(role: str) -> Iterator[CreateUserRequest]:
    user_request = CreateUserRequestFactory.build(role=role)
    user_response = AdminSteps.valid_create_user(user_request)
    assert user_response.username == user_request.username
    assert user_response.role == user_request.role
    yield user_request
    AdminSteps.valid_delete_user(user_response.id)


@pytest.fixture
def deposit(create_user: CreateUserRequest, create_account: CreateAccountResponse) -> CreateAccountResponse:
    amounts: tuple[float, float] = (7_500.0, 7_500.0)
    for amount in amounts:
        deposit_request = DepositAccountFactory.build(accountId=create_account.id, amount=amount)
        deposit_response = UserSteps.valid_deposit_account(deposit_request, create_user.username, create_user.password)

        create_account.balance = deposit_response.balance
    assert create_account.balance == 15_000, (
        f"Не удалось подготовить баланс отправителя: "
        f"ожидали 15000, получили {create_account.balance}"
    )
    return create_account


@pytest.fixture
def second_account(create_user: CreateUserRequest, create_account: CreateAccountResponse) -> CreateAccountResponse:
    return UserSteps.valid_create_account(create_user.username, create_user.password)


@pytest.fixture
def credit_target_account(request: pytest.FixtureRequest, create_user: CreateUserRequest, create_account: CreateAccountResponse) -> CreateAccountResponse:
    if request.param:
        return CreditSteps.valid_create_account(create_user.username, create_user.password)
    return create_account


@pytest.fixture
def active_credit(create_user: CreateUserRequest, create_account: CreateAccountResponse) -> tuple[CreateAccountResponse, CreditAccountResponse]:
    credit_request = CreditAccountFactory.build(accountId=create_account.id)
    credit_response = CreditSteps.valid_request_credit(credit_request, create_user.username, create_user.password)
    return create_account, credit_response


@pytest.fixture
def missing_account_id(deposit: CreateAccountResponse, second_account: CreateAccountResponse) -> int:
    return max(deposit.id, second_account.id) + 1_000_000


@pytest.fixture
def foreign_transfer_accounts(create_user: CreateUserRequest, request: pytest.FixtureRequest) -> tuple[CreateUserRequest, int, CreateAccountResponse, CreateAccountResponse]:
    other_request = CreateUserRequestFactory.build(role=UserSteps.role)
    other_response = AdminSteps.valid_create_user(other_request)
    request.addfinalizer(partial(AdminSteps.valid_delete_user, other_response.id))
    source_account = UserSteps.valid_create_account(create_user.username, create_user.password)
    destination_account = UserSteps.valid_create_account(other_request.username, other_request.password)
    return other_request, other_response.id, source_account, destination_account


@pytest.fixture(scope="session")
def db_engine() -> Iterator[Engine]:
    engine = create_db_engine()
    yield engine
    engine.dispose()

@pytest.fixture()
def db_connection(db_engine: Engine) -> Iterator[Connection]:
    with db_engine.connect() as connection:
        yield connection

@pytest.fixture()
def user_db_steps(db_connection: Connection) -> UserDbSteps:
    return UserDbSteps(db_connection)

@pytest.fixture()
def account_db_steps(db_connection: Connection) -> AccountDbSteps:
    return AccountDbSteps(db_connection)


@pytest.fixture()
def credit_db_steps(db_connection: Connection) -> CreditDbSteps:
    return CreditDbSteps(db_connection)


@pytest.fixture()
def transaction_db_steps(db_connection: Connection) -> TransactionDbSteps:
    return TransactionDbSteps(db_connection)
