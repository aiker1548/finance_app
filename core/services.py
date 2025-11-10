"""
Сервисы с бизнес-логикой.
"""
from typing import Dict, List, Optional
from core.models import User, Transaction, TransactionType, Wallet
from core.exceptions import (
    UserNotFoundException,
    InvalidCredentialsException,
    UserAlreadyExistsException,
    InvalidAmountException,
    CategoryNotFoundException,
    InsufficientFundsException,
    BudgetExceededException
)


class UserService:
    """Сервис для управления пользователями."""
    
    def __init__(self):
        self.users: Dict[str, User] = {}
        self.current_user: Optional[User] = None
    
    def register(self, username: str, password: str) -> User:
        """Регистрация нового пользователя."""
        if username in self.users:
            raise UserAlreadyExistsException(f"Пользователь '{username}' уже существует")
        
        user = User(username=username, password=password)
        self.users[username] = user
        return user
    
    def login(self, username: str, password: str) -> User:
        """Авторизация пользователя."""
        if username not in self.users:
            raise UserNotFoundException(f"Пользователь '{username}' не найден")
        
        user = self.users[username]
        if user.password != password:
            raise InvalidCredentialsException("Неверный пароль")
        
        self.current_user = user
        return user
    
    def logout(self) -> None:
        """Выход из системы."""
        self.current_user = None
    
    def get_current_user(self) -> Optional[User]:
        """Получить текущего пользователя."""
        return self.current_user
    
    def is_authenticated(self) -> bool:
        """Проверка авторизации."""
        return self.current_user is not None


class WalletService:
    """Сервис для управления кошельком."""
    
    def __init__(self, user_service: UserService):
        self.user_service = user_service
    
    def _get_current_wallet(self) -> Wallet:
        """Получить кошелек текущего пользователя."""
        user = self.user_service.get_current_user()
        if not user:
            raise Exception("Пользователь не авторизован")
        return user.wallet
    
    def add_income(self, amount: float, category: str, description: str = "") -> Transaction:
        """Добавить доход."""
        if amount <= 0:
            raise InvalidAmountException("Сумма должна быть положительной")
        
        wallet = self._get_current_wallet()
        transaction = Transaction(
            amount=amount,
            category=category,
            transaction_type=TransactionType.INCOME,
            description=description
        )
        wallet.add_transaction(transaction)
        return transaction
    
    def add_expense(self, amount: float, category: str, description: str = "") -> Transaction:
        """Добавить расход."""
        if amount <= 0:
            raise InvalidAmountException("Сумма должна быть положительной")
        
        wallet = self._get_current_wallet()
        transaction = Transaction(
            amount=amount,
            category=category,
            transaction_type=TransactionType.EXPENSE,
            description=description
        )
        
        # Проверка бюджета
        budget_status = wallet.get_budget_status()
        if category in budget_status:
            new_spent = budget_status[category]['spent'] + amount
            if new_spent > budget_status[category]['limit']:
                # Все равно добавляем транзакцию, но возвращаем предупреждение
                wallet.add_transaction(transaction)
                raise BudgetExceededException(
                    f"Превышен бюджет категории '{category}': "
                    f"лимит {budget_status[category]['limit']}, "
                    f"потрачено {new_spent}"
                )
        
        wallet.add_transaction(transaction)
        return transaction
    
    def set_budget(self, category: str, limit: float) -> None:
        """Установить бюджет для категории."""
        if limit < 0:
            raise InvalidAmountException("Бюджет не может быть отрицательным")
        
        wallet = self._get_current_wallet()
        wallet.set_budget(category, limit)
    
    def get_balance(self) -> float:
        """Получить текущий баланс."""
        wallet = self._get_current_wallet()
        return wallet.get_balance()
    
    def get_total_income(self) -> float:
        """Получить общий доход."""
        wallet = self._get_current_wallet()
        return wallet.get_total_income()
    
    def get_total_expense(self) -> float:
        """Получить общие расходы."""
        wallet = self._get_current_wallet()
        return wallet.get_total_expense()
    
    def get_income_by_category(self) -> Dict[str, float]:
        """Получить доходы по категориям."""
        wallet = self._get_current_wallet()
        return wallet.get_income_by_category()
    
    def get_expense_by_category(self) -> Dict[str, float]:
        """Получить расходы по категориям."""
        wallet = self._get_current_wallet()
        return wallet.get_expense_by_category()
    
    def get_expense_for_categories(self, categories: List[str]) -> Dict[str, float]:
        """Получить расходы по нескольким категориям."""
        wallet = self._get_current_wallet()
        result = wallet.get_expense_for_categories(categories)
        
        # Проверка на несуществующие категории
        missing_categories = [cat for cat in categories if cat not in result]
        if missing_categories:
            raise CategoryNotFoundException(
                f"Категории не найдены: {', '.join(missing_categories)}"
            )
        
        return result
    
    def get_budget_status(self) -> Dict[str, Dict[str, float]]:
        """Получить статус бюджета."""
        wallet = self._get_current_wallet()
        return wallet.get_budget_status()
    
    def check_alerts(self) -> List[str]:
        """Проверить и получить оповещения."""
        alerts = []
        wallet = self._get_current_wallet()
        
        # Проверка превышения расходов над доходами
        balance = wallet.get_balance()
        if balance < 0:
            alerts.append(f"⚠️  ВНИМАНИЕ: Расходы превысили доходы! Баланс: {balance:,.2f}")
        
        # Проверка бюджетов
        budget_status = wallet.get_budget_status()
        for category, status in budget_status.items():
            if status['remaining'] < 0:
                alerts.append(
                    f"⚠️  ПРЕВЫШЕН БЮДЖЕТ '{category}': "
                    f"лимит {status['limit']:,.2f}, "
                    f"потрачено {status['spent']:,.2f}, "
                    f"превышение {abs(status['remaining']):,.2f}"
                )
            elif status['remaining'] <= status['limit'] * 0.2:  # Осталось меньше 20%
                alerts.append(
                    f"⚠️  Близок к исчерпанию бюджет '{category}': "
                    f"осталось {status['remaining']:,.2f} из {status['limit']:,.2f}"
                )
        
        return alerts
    
    def transfer(self, recipient_username: str, amount: float, description: str = "") -> None:
        """Перевод средств другому пользователю."""
        if amount <= 0:
            raise InvalidAmountException("Сумма перевода должна быть положительной")
        
        sender = self.user_service.get_current_user()
        if not sender:
            raise Exception("Пользователь не авторизован")
        
        if sender.username == recipient_username:
            raise Exception("Нельзя переводить самому себе")
        
        if recipient_username not in self.user_service.users:
            raise UserNotFoundException(f"Получатель '{recipient_username}' не найден")
        
        recipient = self.user_service.users[recipient_username]
        
        # Добавляем расход отправителю
        sender.wallet.add_transaction(Transaction(
            amount=amount,
            category="Перевод",
            transaction_type=TransactionType.EXPENSE,
            description=f"Перевод пользователю {recipient_username}: {description}"
        ))
        
        # Добавляем доход получателю
        recipient.wallet.add_transaction(Transaction(
            amount=amount,
            category="Перевод",
            transaction_type=TransactionType.INCOME,
            description=f"Перевод от {sender.username}: {description}"
        ))