"""
Модели данных для приложения управления финансами.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional
from enum import Enum


class TransactionType(Enum):
    """Тип транзакции."""
    INCOME = "income"
    EXPENSE = "expense"


@dataclass
class Transaction:
    """Транзакция (доход или расход)."""
    amount: float
    category: str
    transaction_type: TransactionType
    timestamp: datetime = field(default_factory=datetime.now)
    description: str = ""
    
    def to_dict(self) -> dict:
        """Конвертация в словарь для сохранения."""
        return {
            'amount': self.amount,
            'category': self.category,
            'transaction_type': self.transaction_type.value,
            'timestamp': self.timestamp.isoformat(),
            'description': self.description
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Transaction':
        """Создание из словаря."""
        return cls(
            amount=data['amount'],
            category=data['category'],
            transaction_type=TransactionType(data['transaction_type']),
            timestamp=datetime.fromisoformat(data['timestamp']),
            description=data.get('description', '')
        )


@dataclass
class Budget:
    """Бюджет для категории."""
    category: str
    limit: float
    
    def to_dict(self) -> dict:
        """Конвертация в словарь."""
        return {
            'category': self.category,
            'limit': self.limit
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Budget':
        """Создание из словаря."""
        return cls(
            category=data['category'],
            limit=data['limit']
        )


@dataclass
class Wallet:
    """Кошелек пользователя."""
    transactions: List[Transaction] = field(default_factory=list)
    budgets: Dict[str, float] = field(default_factory=dict)
    
    def add_transaction(self, transaction: Transaction) -> None:
        """Добавить транзакцию."""
        self.transactions.append(transaction)
    
    def set_budget(self, category: str, limit: float) -> None:
        """Установить бюджет для категории."""
        self.budgets[category] = limit
    
    def get_balance(self) -> float:
        """Получить текущий баланс."""
        total_income = sum(
            t.amount for t in self.transactions 
            if t.transaction_type == TransactionType.INCOME
        )
        total_expense = sum(
            t.amount for t in self.transactions 
            if t.transaction_type == TransactionType.EXPENSE
        )
        return total_income - total_expense
    
    def get_total_income(self) -> float:
        """Получить общий доход."""
        return sum(
            t.amount for t in self.transactions 
            if t.transaction_type == TransactionType.INCOME
        )
    
    def get_total_expense(self) -> float:
        """Получить общие расходы."""
        return sum(
            t.amount for t in self.transactions 
            if t.transaction_type == TransactionType.EXPENSE
        )
    
    def get_income_by_category(self, category: Optional[str] = None) -> Dict[str, float]:
        """Получить доходы по категориям."""
        income_by_category = {}
        for t in self.transactions:
            if t.transaction_type == TransactionType.INCOME:
                if category is None or t.category == category:
                    income_by_category[t.category] = income_by_category.get(t.category, 0) + t.amount
        return income_by_category
    
    def get_expense_by_category(self, category: Optional[str] = None) -> Dict[str, float]:
        """Получить расходы по категориям."""
        expense_by_category = {}
        for t in self.transactions:
            if t.transaction_type == TransactionType.EXPENSE:
                if category is None or t.category == category:
                    expense_by_category[t.category] = expense_by_category.get(t.category, 0) + t.amount
        return expense_by_category
    
    def get_expense_for_categories(self, categories: List[str]) -> Dict[str, float]:
        """Получить расходы по нескольким категориям."""
        result = {}
        for category in categories:
            expenses = self.get_expense_by_category(category)
            if category in expenses:
                result[category] = expenses[category]
        return result
    
    def get_budget_status(self) -> Dict[str, Dict[str, float]]:
        """Получить статус бюджета по категориям."""
        expenses = self.get_expense_by_category()
        status = {}
        
        for category, limit in self.budgets.items():
            spent = expenses.get(category, 0)
            remaining = limit - spent
            status[category] = {
                'limit': limit,
                'spent': spent,
                'remaining': remaining
            }
        
        return status
    
    def to_dict(self) -> dict:
        """Конвертация в словарь для сохранения."""
        return {
            'transactions': [t.to_dict() for t in self.transactions],
            'budgets': self.budgets
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Wallet':
        """Создание из словаря."""
        wallet = cls()
        wallet.transactions = [Transaction.from_dict(t) for t in data.get('transactions', [])]
        wallet.budgets = data.get('budgets', {})
        return wallet


@dataclass
class User:
    """Пользователь системы."""
    username: str
    password: str  # В реальном приложении нужно хешировать
    wallet: Wallet = field(default_factory=Wallet)
    
    def to_dict(self) -> dict:
        """Конвертация в словарь для сохранения."""
        return {
            'username': self.username,
            'password': self.password,
            'wallet': self.wallet.to_dict()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'User':
        """Создание из словаря."""
        return cls(
            username=data['username'],
            password=data['password'],
            wallet=Wallet.from_dict(data.get('wallet', {}))
        )