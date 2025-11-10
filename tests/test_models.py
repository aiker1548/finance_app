"""
Unit-тесты для моделей данных.
"""
import unittest
from datetime import datetime
from core.models import Transaction, TransactionType, Wallet, User


class TestTransaction(unittest.TestCase):
    """Тесты для класса Transaction."""
    
    def test_create_income_transaction(self):
        """Тест создания транзакции дохода."""
        transaction = Transaction(
            amount=1000,
            category="Зарплата",
            transaction_type=TransactionType.INCOME
        )
        
        self.assertEqual(transaction.amount, 1000)
        self.assertEqual(transaction.category, "Зарплата")
        self.assertEqual(transaction.transaction_type, TransactionType.INCOME)
    
    def test_transaction_to_dict(self):
        """Тест сериализации транзакции."""
        transaction = Transaction(
            amount=500,
            category="Еда",
            transaction_type=TransactionType.EXPENSE
        )
        
        data = transaction.to_dict()
        self.assertEqual(data['amount'], 500)
        self.assertEqual(data['category'], "Еда")
        self.assertEqual(data['transaction_type'], "expense")
    
    def test_transaction_from_dict(self):
        """Тест десериализации транзакции."""
        data = {
            'amount': 1500,
            'category': "Развлечения",
            'transaction_type': "expense",
            'timestamp': datetime.now().isoformat(),
            'description': "Кино"
        }
        
        transaction = Transaction.from_dict(data)
        self.assertEqual(transaction.amount, 1500)
        self.assertEqual(transaction.category, "Развлечения")
        self.assertEqual(transaction.transaction_type, TransactionType.EXPENSE)


class TestWallet(unittest.TestCase):
    """Тесты для класса Wallet."""
    
    def setUp(self):
        """Подготовка тестовых данных."""
        self.wallet = Wallet()
    
    def test_add_transaction(self):
        """Тест добавления транзакции."""
        transaction = Transaction(
            amount=1000,
            category="Зарплата",
            transaction_type=TransactionType.INCOME
        )
        
        self.wallet.add_transaction(transaction)
        self.assertEqual(len(self.wallet.transactions), 1)
        self.assertEqual(self.wallet.transactions[0].amount, 1000)
    
    def test_set_budget(self):
        """Тест установки бюджета."""
        self.wallet.set_budget("Еда", 5000)
        self.assertEqual(self.wallet.budgets["Еда"], 5000)
    
    def test_get_balance(self):
        """Тест получения баланса."""
        self.wallet.add_transaction(Transaction(
            amount=10000,
            category="Зарплата",
            transaction_type=TransactionType.INCOME
        ))
        self.wallet.add_transaction(Transaction(
            amount=3000,
            category="Еда",
            transaction_type=TransactionType.EXPENSE
        ))
        
        balance = self.wallet.get_balance()
        self.assertEqual(balance, 7000)
    
    def test_get_total_income(self):
        """Тест получения общего дохода."""
        self.wallet.add_transaction(Transaction(
            amount=10000,
            category="Зарплата",
            transaction_type=TransactionType.INCOME
        ))
        self.wallet.add_transaction(Transaction(
            amount=5000,
            category="Бонус",
            transaction_type=TransactionType.INCOME
        ))
        
        total_income = self.wallet.get_total_income()
        self.assertEqual(total_income, 15000)
    
    def test_get_total_expense(self):
        """Тест получения общих расходов."""
        self.wallet.add_transaction(Transaction(
            amount=3000,
            category="Еда",
            transaction_type=TransactionType.EXPENSE
        ))
        self.wallet.add_transaction(Transaction(
            amount=2000,
            category="Транспорт",
            transaction_type=TransactionType.EXPENSE
        ))
        
        total_expense = self.wallet.get_total_expense()
        self.assertEqual(total_expense, 5000)
    
    def test_get_income_by_category(self):
        """Тест получения доходов по категориям."""
        self.wallet.add_transaction(Transaction(
            amount=20000,
            category="Зарплата",
            transaction_type=TransactionType.INCOME
        ))
        self.wallet.add_transaction(Transaction(
            amount=40000,
            category="Зарплата",
            transaction_type=TransactionType.INCOME
        ))
        self.wallet.add_transaction(Transaction(
            amount=3000,
            category="Бонус",
            transaction_type=TransactionType.INCOME
        ))
        
        income_by_category = self.wallet.get_income_by_category()
        self.assertEqual(income_by_category["Зарплата"], 60000)
        self.assertEqual(income_by_category["Бонус"], 3000)
    
    def test_get_expense_by_category(self):
        """Тест получения расходов по категориям."""
        self.wallet.add_transaction(Transaction(
            amount=300,
            category="Еда",
            transaction_type=TransactionType.EXPENSE
        ))
        self.wallet.add_transaction(Transaction(
            amount=500,
            category="Еда",
            transaction_type=TransactionType.EXPENSE
        ))
        self.wallet.add_transaction(Transaction(
            amount=3000,
            category="Развлечения",
            transaction_type=TransactionType.EXPENSE
        ))
        
        expense_by_category = self.wallet.get_expense_by_category()
        self.assertEqual(expense_by_category["Еда"], 800)
        self.assertEqual(expense_by_category["Развлечения"], 3000)
    
    def test_get_budget_status(self):
        """Тест получения статуса бюджета."""
        self.wallet.set_budget("Еда", 4000)
        self.wallet.add_transaction(Transaction(
            amount=300,
            category="Еда",
            transaction_type=TransactionType.EXPENSE
        ))
        self.wallet.add_transaction(Transaction(
            amount=500,
            category="Еда",
            transaction_type=TransactionType.EXPENSE
        ))
        
        budget_status = self.wallet.get_budget_status()
        self.assertEqual(budget_status["Еда"]["limit"], 4000)
        self.assertEqual(budget_status["Еда"]["spent"], 800)
        self.assertEqual(budget_status["Еда"]["remaining"], 3200)
    
    def test_get_budget_status_exceeded(self):
        """Тест превышения бюджета."""
        self.wallet.set_budget("Коммунальные услуги", 2500)
        self.wallet.add_transaction(Transaction(
            amount=3000,
            category="Коммунальные услуги",
            transaction_type=TransactionType.EXPENSE
        ))
        
        budget_status = self.wallet.get_budget_status()
        self.assertEqual(budget_status["Коммунальные услуги"]["remaining"], -500)


class TestUser(unittest.TestCase):
    """Тесты для класса User."""
    
    def test_create_user(self):
        """Тест создания пользователя."""
        user = User(username="test_user", password="password123")
        
        self.assertEqual(user.username, "test_user")
        self.assertEqual(user.password, "password123")
        self.assertIsNotNone(user.wallet)
    
    def test_user_to_dict(self):
        """Тест сериализации пользователя."""
        user = User(username="test_user", password="password123")
        user.wallet.add_transaction(Transaction(
            amount=1000,
            category="Зарплата",
            transaction_type=TransactionType.INCOME
        ))
        
        data = user.to_dict()
        self.assertEqual(data['username'], "test_user")
        self.assertEqual(len(data['wallet']['transactions']), 1)
    
    def test_user_from_dict(self):
        """Тест десериализации пользователя."""
        data = {
            'username': "test_user",
            'password': "password123",
            'wallet': {
                'transactions': [],
                'budgets': {"Еда": 5000}
            }
        }
        
        user = User.from_dict(data)
        self.assertEqual(user.username, "test_user")
        self.assertEqual(user.wallet.budgets["Еда"], 5000)


if __name__ == '__main__':
    unittest.main()