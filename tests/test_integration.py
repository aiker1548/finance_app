import unittest
import os
import shutil
from core.services import UserService, WalletService
from infrastructure.storage import StorageService


class TestIntegration(unittest.TestCase):
    """Интеграционные тесты."""
    
    def setUp(self):
        """Подготовка тестовых данных."""
        self.test_data_dir = "test_data"
        
        # Удалить тестовую директорию если существует
        if os.path.exists(self.test_data_dir):
            shutil.rmtree(self.test_data_dir)
        
        self.user_service = UserService()
        self.wallet_service = WalletService(self.user_service)
        self.storage_service = StorageService(self.test_data_dir)
    
    def tearDown(self):
        """Очистка после тестов."""
        if os.path.exists(self.test_data_dir):
            shutil.rmtree(self.test_data_dir)
    
    def test_full_user_workflow(self):
        """Тест полного цикла работы пользователя."""
        # Регистрация
        user = self.user_service.register("test_user", "password123")
        self.assertEqual(user.username, "test_user")
        
        # Авторизация
        self.user_service.login("test_user", "password123")
        self.assertTrue(self.user_service.is_authenticated())
        
        # Добавление доходов
        self.wallet_service.add_income(20000, "Зарплата")
        self.wallet_service.add_income(40000, "Зарплата")
        self.wallet_service.add_income(3000, "Бонус")
        
        # Установка бюджетов
        self.wallet_service.set_budget("Еда", 4000)
        self.wallet_service.set_budget("Развлечения", 3000)
        self.wallet_service.set_budget("Коммунальные услуги", 2500)
        
        # Добавление расходов
        self.wallet_service.add_expense(300, "Еда")
        self.wallet_service.add_expense(500, "Еда")
        self.wallet_service.add_expense(3000, "Развлечения")
        
        try:
            self.wallet_service.add_expense(3000, "Коммунальные услуги")
        except Exception:
            pass  # Превышение бюджета ожидается
        
        self.wallet_service.add_expense(1500, "Такси")
        
        # Проверка результатов
        total_income = self.wallet_service.get_total_income()
        self.assertEqual(total_income, 63000)
        
        total_expense = self.wallet_service.get_total_expense()
        self.assertEqual(total_expense, 8300)
        
        balance = self.wallet_service.get_balance()
        self.assertEqual(balance, 54700)
        
        # Проверка доходов по категориям
        income_by_category = self.wallet_service.get_income_by_category()
        self.assertEqual(income_by_category["Зарплата"], 60000)
        self.assertEqual(income_by_category["Бонус"], 3000)
        
        # Проверка расходов по категориям
        expense_by_category = self.wallet_service.get_expense_by_category()
        self.assertEqual(expense_by_category["Еда"], 800)
        self.assertEqual(expense_by_category["Развлечения"], 3000)
        
        # Проверка бюджетов
        budget_status = self.wallet_service.get_budget_status()
        self.assertEqual(budget_status["Еда"]["remaining"], 3200)
        self.assertEqual(budget_status["Развлечения"]["remaining"], 0)
        self.assertEqual(budget_status["Коммунальные услуги"]["remaining"], -500)
    
    def test_save_and_load_user(self):
        """Тест сохранения и загрузки пользователя."""
        # Создать и наполнить пользователя данными
        user = self.user_service.register("test_user", "password123")
        self.user_service.login("test_user", "password123")
        
        self.wallet_service.add_income(10000, "Зарплата")
        self.wallet_service.add_expense(500, "Еда")
        self.wallet_service.set_budget("Еда", 5000)
        
        # Сохранить
        self.storage_service.save_user(user)
        
        # Загрузить
        loaded_user = self.storage_service.load_user("test_user")
        
        # Проверить
        self.assertEqual(loaded_user.username, "test_user")
        self.assertEqual(loaded_user.wallet.get_total_income(), 10000)
        self.assertEqual(loaded_user.wallet.get_total_expense(), 500)
        self.assertEqual(loaded_user.wallet.budgets["Еда"], 5000)
    
    def test_multiple_users(self):
        """Тест работы с несколькими пользователями."""
        # Создать пользователей
        user1 = self.user_service.register("user1", "password1")
        user2 = self.user_service.register("user2", "password2")
        
        # Работа с первым пользователем
        self.user_service.login("user1", "password1")
        self.wallet_service.add_income(5000, "Зарплата")
        self.wallet_service.add_expense(1000, "Еда")
        
        # Переключение на второго пользователя
        self.user_service.logout()
        self.user_service.login("user2", "password2")
        self.wallet_service.add_income(10000, "Зарплата")
        self.wallet_service.add_expense(2000, "Развлечения")
        
        # Проверка балансов
        user2_balance = self.wallet_service.get_balance()
        self.assertEqual(user2_balance, 8000)
        
        # Переключение обратно на первого
        self.user_service.logout()
        self.user_service.login("user1", "password1")
        user1_balance = self.wallet_service.get_balance()
        self.assertEqual(user1_balance, 4000)
    
    def test_transfer_between_users(self):
        """Тест перевода между пользователями."""
        # Создать пользователей
        self.user_service.register("sender", "password1")
        self.user_service.register("receiver", "password2")
        
        # Авторизоваться как отправитель
        self.user_service.login("sender", "password1")
        self.wallet_service.add_income(10000, "Зарплата")
        
        # Перевести
        self.wallet_service.transfer("receiver", 1000, "Подарок")
        
        # Проверить балансы
        sender_balance = self.wallet_service.get_balance()
        self.assertEqual(sender_balance, 9000)
        
        # Переключиться на получателя
        self.user_service.logout()
        self.user_service.login("receiver", "password2")
        receiver_balance = self.wallet_service.get_balance()
        self.assertEqual(receiver_balance, 1000)
    
    def test_export_report(self):
        """Тест экспорта отчета."""
        # Создать пользователя с данными
        self.user_service.register("test_user", "password123")
        self.user_service.login("test_user", "password123")
        
        self.wallet_service.add_income(10000, "Зарплата")
        self.wallet_service.add_expense(500, "Еда")
        self.wallet_service.set_budget("Еда", 5000)
        
        # Экспортировать отчет
        data = {
            'total_income': self.wallet_service.get_total_income(),
            'total_expense': self.wallet_service.get_total_expense(),
            'balance': self.wallet_service.get_balance(),
            'income_by_category': self.wallet_service.get_income_by_category(),
            'expense_by_category': self.wallet_service.get_expense_by_category(),
            'budget_status': self.wallet_service.get_budget_status()
        }
        
        file_path = self.storage_service.export_report("test_user", data, 'json')
        
        # Проверить, что файл создан
        self.assertTrue(os.path.exists(file_path))


if __name__ == '__main__':
    unittest.main()