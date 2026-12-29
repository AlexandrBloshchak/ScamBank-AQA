from src.main.api.generators.credit_account_factory import CreditAccountFactory
from src.main.api.models.account_transactions_response import AccountTransactionsResponse
from src.main.api.models.credit_account_response import CreditAccountResponse
from src.main.api.steps import CreditSteps


class HelpersApi:

    def request_credit_and_get_transactions(self, account_id: int, amount: float, username: str, password: str) -> tuple[CreditAccountResponse, AccountTransactionsResponse]:
        credit_request = CreditAccountFactory.build(accountId=account_id, amount=amount)
        credit_response = CreditSteps.valid_request_credit(credit_request, username, password)
        account = CreditSteps.valid_get_transactions(account_id, username, password)
        return credit_response, account
