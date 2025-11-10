"""
Unit-тесты для сервисов.
"""
import unittest
from core.services import UserService, WalletService
from core.exceptions import (
    UserNotFoundException,
    InvalidCredentialsException,
    UserAlreadyExistsException,
    InvalidAmountException,
    BudgetExceededException
)


class TestUserService(unittest.TestCase):
    """Тесты для UserService."""
    
    def setUp(self):
        """Подготовка тестовых данных."""
        self.user_service = UserService()
    
    def test_register_user(self):
        """Тест регистрации пользователя."""
        user = self.user_service.register("test_user", "password123")
        
        self.assertEqual(user.username, "test_user")
        self.assertIn("test_user", self.user_service.users)
    
    def test_register_duplicate_user(self):
        """Тест регистрации дублирующегося пользователя."""
        self.user_service.register("test_user", "password123")
        
        with self.assertRaises(UserAlreadyExistsException):
            self.user_service.register("test_user", "password456")
    
    def test_login_success(self):
        """Тест успешной авторизации."""
        self.user_service.register("test_user", "password123")
        user = self.user_service.login("test_user", "password123")
        
        self.assertEqual(user.username, "test_user")
        self.assertTrue(self.user_service.is_authenticated())
    
    def test_login_user_not_found(self):
        """Тест авторизации несуществующего пользователя."""
        with self.assertRaises(UserNotFoundException):
            self.user_service.login("nonexistent", "password123")
    
    def test_login_invalid_password(self):
        """Тест авторизации с неверным паролем."""
        self.user_service.register("test_user", "password123")
        
        with self.assertRaises(InvalidCredentialsException):
            self.user_service.login("test_user", "wrong_password")
    
    def test_logout(self):
        """Тест выхода из системы."""
        self.user_service.register("test_user", "password123")
        self.user_service.login("test_user", "password123")
        
        self.assertTrue(self.user_service.is_authenticated())
        
        self.user_service.logout()
        self.assertFalse(self.user_service.is_authenticated())


class TestWalletService(unittest.TestCase):
    """Тесты для WalletService."""
    
    def setUp(self):
        """Подготовка тестовых данных."""
        self.user_service = UserService()
        self.wallet_service = WalletService(self.user_service)
        
        # Создать и авторизовать пользователя
        self.user_service.register("test_user", "password123")
        self.user_service.login("test_user", "password123")
    
    def test_add_income(self):
        """Тест добавления дохода."""
        transaction = self.wallet_service.add_income(1000, "Зарплата")
        
        self.assertEqual(transaction.amount, 1000)
        self.assertEqual(transaction.category, "Зарплата")
        self.assertEqual(self.wallet_service.get_total_income(), 1000)
    
    def test_add_income_negative_amount(self):
        """Тест добавления дохода с отрицательной суммой."""
        with self.assertRaises(InvalidAmountException):
            self.wallet_service.add_income(-1000, "Зарплата")
    
    def test_add_expense(self):
        """Тест добавления расхода."""
        transaction = self.wallet_service.add_expense(500, "Еда")
        
        self.assertEqual(transaction.amount, 500)
        self.assertEqual(transaction.category, "Еда")
        self.assertEqual(self.wallet_service.get_total_expense(), 500)
    
    def test_add_expense_exceeds_budget(self):
        """Тест превышения бюджета при добавлении расхода."""
        self.wallet_service.set_budget("Еда", 1000)
        
        # Первый расход в пределах бюджета
        self.wallet_service.add_expense(500, "Еда")
        
        # Второй расход превышает бюджет
        with self.assertRaises(BudgetExceededException):
            self.wallet_service.add_expense(600, "Еда")
        
        # Но транзакция все равно добавлена
        self.assertEqual(self.wallet_service.get_total_expense(), 1100)
    
    def test_set_budget(self):
        """Тест установки бюджета."""
        self.wallet_service.set_budget("Еда", 5000)
        
        user = self.user_service.get_current_user()
        self.assertEqual(user.wallet.budgets["Еда"], 5000)
    
    def test_get_balance(self):
        """Тест получения баланса."""
        self.wallet_service.add_income(10000, "Зарплата")
        self.wallet_service.add_expense(3000, "Еда")
        
        balance = self.wallet_service.get_balance()
        self.assertEqual(balance, 7000)
    
    def test_get_income_by_category(self):
        """Тест получения доходов по категориям."""
        self.wallet_service.add_income(20000, "Зарплата")
        self.wallet_service.add_income(40000, "Зарплата")
        self.wallet_service.add_income(3000, "Бонус")
        
        income_by_category = self.wallet_service.get_income_by_category()
        self.assertEqual(income_by_category["Зарплата"], 60000)
        self.assertEqual(income_by_category["Бонус"], 3000)
    
    def test_get_expense_by_category(self):
        """Тест получения расходов по категориям."""
        self.wallet_service.add_expense(300, "Еда")
        self.wallet_service.add_expense(500, "Еда")
        self.wallet_service.add_expense(3000, "Развлечения")
        
        expense_by_category = self.wallet_service.get_expense_by_category()
        self.assertEqual(expense_by_category["Еда"], 800)
        self.assertEqual(expense_by_category["Развлечения"], 3000)
    
    def test_get_budget_status(self):
        """Тест получения статуса бюджета."""
        self.wallet_service.set_budget("Еда", 4000)
        self.wallet_service.add_expense(800, "Еда")
        
        budget_status = self.wallet_service.get_budget_status()
        self.assertEqual(budget_status["Еда"]["limit"], 4000)
        self.assertEqual(budget_status["Еда"]["spent"], 800)
        self.assertEqual(budget_status["Еда"]["remaining"], 3200)
    
    def test_check_alerts_budget_exceeded(self):
        """Тест оповещения о превышении бюджета."""
        self.wallet_service.set_budget("Еда", 1000)
        
        try:
            self.wallet_service.add_expense(1500, "Еда")
        except BudgetExceededException:
            pass
        
        alerts = self.wallet_service.check_alerts()
        self.assertTrue(any("ПРЕВЫШЕН БЮДЖЕТ" in alert for alert in alerts))
    
    def test_check_alerts_expenses_exceed_income(self):
        """Тест оповещения о превышении расходов над доходами."""
        self.wallet_service.add_income(1000, "Зарплата")
        self.wallet_service.add_expense(2000, "Еда")
        
        alerts = self.wallet_service.check_alerts()
        self.assertTrue(any("Расходы превысили доходы" in alert for alert in alerts))
    
    def test_transfer(self):
        """Тест перевода между пользователями."""
        # Создать второго пользователя
        self.user_service.register("recipient", "password123")
        
        # Добавить доход первому пользователю
        self.wallet_service.add_income(10000, "Зарплата")
        
        # Перевести второму пользователю
        self.wallet_service.transfer("recipient", 1000, "Подарок")
        
        # Проверить балансы
        sender_balance = self.wallet_service.get_balance()
        self.assertEqual(sender_balance, 9000)
        
        # Проверить баланс получателя
        recipient = self.user_service.users["recipient"]
        self.assertEqual(recipient.wallet.get_total_income(), 1000)


if __name__ == '__main__':
    unittest.main()