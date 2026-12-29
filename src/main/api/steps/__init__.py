"""Шаги API по ролям пользователей банка."""

from src.main.api.steps.admin_steps import AdminSteps
from src.main.api.steps.credit_steps import CreditSteps
from src.main.api.steps.user_steps import UserSteps

__all__ = ["AdminSteps", "UserSteps", "CreditSteps"]
