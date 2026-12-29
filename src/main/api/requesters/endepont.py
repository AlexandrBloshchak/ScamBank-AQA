from dataclasses import dataclass
from enum import Enum

from src.main.api.models.account_transactions_response import AccountTransactionsResponse
from src.main.api.models.base_models import BaseModel
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_response import CreateUserResponse
from src.main.api.models.credit_account_response import CreditAccountResponse
from src.main.api.models.deposit_account_response import DepositAccountResponse
from src.main.api.models.login_user_response import LoginResponse
from src.main.api.models.repay_credit_response import RepayCreditResponse
from src.main.api.models.transfer_account_response import TransferAccountResponse


@dataclass(eq=False)
class EndepointConfiguration:
    url: str
    response_model: type[BaseModel] | None = None


class Endepoint(EndepointConfiguration, Enum):
    AUTH_LOGIN = ("/auth/token/login", LoginResponse)
    ADMIN_CREATE_USER = ("/admin/create", CreateUserResponse)
    ADMIN_DELETE_USER = ("/admin/users", None)
    ADMIN_GET_USERS = ("/admin/users", None)
    ACCOUNT_CREATE = ("/account/create", CreateAccountResponse)
    DEPOSIT_ACCOUNT = ("/account/deposit", DepositAccountResponse)
    TRANSFER_ACCOUNT = ("/account/transfer", TransferAccountResponse)
    TRANSACTION_ACCOUNT = ("/account/transactions", AccountTransactionsResponse)
    CREDIT_ACCOUNT_REQUEST = ("/credit/request", CreditAccountResponse)
    CREDIT_ACCOUNT_REPAY = ("/credit/repay", RepayCreditResponse)
