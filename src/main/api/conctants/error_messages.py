from enum import StrEnum


class ErrorMessages(StrEnum):
    #
    USERNAME_TOO_SHORT = "Username must be at least 3 characters long"
    USERNAME_TOO_LONG = "Username cannot be longer than 15 characters"
    USERNAME_INVALID_CHARS = "Username can only contain Latin letters and numbers"
    PASSWORD_TOO_SHORT = "Password must be at least 8 characters long"
    PASSWORD_NO_UPPERCASE = "Password must contain at least one uppercase letter"
    PASSWORD_NO_LOWERCASE = "Password must contain at least one lowercase letter"
    PASSWORD_NO_NUMBER = "Password must contain at least one number"
    PASSWORD_NO_SPECIAL = "Password must contain at least one special character"
    PASSWORD_INVALID_CHARS = "Password can only contain Latin letters, numbers and special characters"
    INVALID_JWT_TOKEN = "Invalid JWT Token"
    ADMIN_ACCESS_REQUIRED = "Forbidden: Admin access required"
    ADMIN_CANNOT_CREATE_ACCOUNT = "Admins cannot create bank accounts"
    CREDIT_ACCESS_REQUIRED = "Forbidden: ROLE_CREDIT access required"
    ACCOUNT_LIMIT_REACHED = "User already has maximum number of accounts(2)"
    DEPOSIT_AMOUNT_OUT_OF_RANGE = "Amount must be between 1000 and 9000"
    FOREIGN_ACCOUNT = "Account {account_id} not found or does not belong to userId {user_id}"
    TRANSFER_AMOUNT_OUT_OF_RANGE = "Amount must be between 500 and 10000"
    INSUFFICIENT_FUNDS = "Insufficient funds. Current balance: {balance:.2f}, required: {amount:.2f}"
    ACCOUNT_NOT_FOUND = "Account with ID {account_id} not found"
    CREDIT_AMOUNT_OUT_OF_RANGE = "Amount must be between 5000 and 15000"
    ACTIVE_CREDIT_EXISTS = "Only one active credit allowed per user"
    PARTIAL_REPAYMENT = "The amount is not enough. Credit balance: -{credit_balance}"
