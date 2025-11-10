"""
Исключения для приложения.
"""


class FinanceAppException(Exception):
    """Базовое исключение приложения."""
    pass


class UserNotFoundException(FinanceAppException):
    """Пользователь не найден."""
    pass


class InvalidCredentialsException(FinanceAppException):
    """Неверные учетные данные."""
    pass


class UserAlreadyExistsException(FinanceAppException):
    """Пользователь уже существует."""
    pass


class InvalidAmountException(FinanceAppException):
    """Неверная сумма."""
    pass


class CategoryNotFoundException(FinanceAppException):
    """Категория не найдена."""
    pass


class InsufficientFundsException(FinanceAppException):
    """Недостаточно средств."""
    pass


class BudgetExceededException(FinanceAppException):
    """Бюджет превышен."""
    pass