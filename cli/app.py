"""
CLI-интерфейс для приложения управления финансами.
"""
from typing import Optional
from core.services import UserService, WalletService
from core.exceptions import FinanceAppException, BudgetExceededException
from infrastructure.storage import StorageService


class FinanceApp:
    """Главное приложение для управления финансами."""
    
    def __init__(self):
        self.user_service = UserService()
        self.wallet_service = WalletService(self.user_service)
        self.storage_service = StorageService()
        self.running = False
        
        # Загрузка существующих пользователей
        self._load_users()
    
    def _load_users(self):
        """Загрузить всех пользователей из файлов."""
        try:
            users = self.storage_service.load_all_users()
            self.user_service.users = users
            print(f"✓ Загружено пользователей: {len(users)}")
        except Exception as e:
            print(f"Информация: {e}")
    
    def _save_current_user(self):
        """Сохранить данные текущего пользователя."""
        user = self.user_service.get_current_user()
        if user:
            self.storage_service.save_user(user)
    
    def run(self):
        """Запустить приложение."""
        self.running = True
        print("=" * 60)
        print("💰 Приложение для управления личными финансами")
        print("=" * 60)
        
        while self.running:
            if not self.user_service.is_authenticated():
                self._auth_menu()
            else:
                self._main_menu()
    
    def _auth_menu(self):
        """Меню авторизации."""
        print("\n--- Авторизация ---")
        print("1. Войти")
        print("2. Регистрация")
        print("0. Выход")
        
        choice = input("\nВыберите действие: ").strip()
        
        if choice == '1':
            self._login()
        elif choice == '2':
            self._register()
        elif choice == '0':
            self.running = False
            print("До свидания!")
        else:
            print("❌ Неверный выбор")
    
    def _login(self):
        """Авторизация."""
        print("\n--- Вход в систему ---")
        username = input("Логин: ").strip()
        password = input("Пароль: ").strip()
        
        try:
            user = self.user_service.login(username, password)
            print(f"✓ Добро пожаловать, {user.username}!")
            
            # Показать оповещения при входе
            alerts = self.wallet_service.check_alerts()
            if alerts:
                print("\n🔔 Оповещения:")
                for alert in alerts:
                    print(f"  {alert}")
        except FinanceAppException as e:
            print(f"❌ Ошибка: {e}")
    
    def _register(self):
        """Регистрация."""
        print("\n--- Регистрация ---")
        username = input("Логин: ").strip()
        password = input("Пароль: ").strip()
        
        if not username or not password:
            print("❌ Логин и пароль не могут быть пустыми")
            return
        
        try:
            user = self.user_service.register(username, password)
            self.storage_service.save_user(user)
            print(f"✓ Пользователь '{username}' успешно зарегистрирован!")
        except FinanceAppException as e:
            print(f"❌ Ошибка: {e}")
    
    def _main_menu(self):
        """Главное меню."""
        user = self.user_service.get_current_user()
        print(f"\n--- Главное меню ({user.username}) ---")
        print("1. Добавить доход")
        print("2. Добавить расход")
        print("3. Установить бюджет")
        print("4. Показать статистику")
        print("5. Показать бюджеты")
        print("6. Показать баланс")
        print("7. Перевод другому пользователю")
        print("8. Экспорт отчета")
        print("9. Проверить оповещения")
        print("h. Помощь")
        print("0. Выход")
        
        choice = input("\nВыберите действие: ").strip().lower()
        
        if choice == '1':
            self._add_income()
        elif choice == '2':
            self._add_expense()
        elif choice == '3':
            self._set_budget()
        elif choice == '4':
            self._show_statistics()
        elif choice == '5':
            self._show_budgets()
        elif choice == '6':
            self._show_balance()
        elif choice == '7':
            self._transfer()
        elif choice == '8':
            self._export_report()
        elif choice == '9':
            self._show_alerts()
        elif choice == 'h':
            self._show_help()
        elif choice == '0':
            self._logout()
        else:
            print("❌ Неверный выбор")
    
    def _add_income(self):
        """Добавить доход."""
        print("\n--- Добавление дохода ---")
        try:
            category = input("Категория: ").strip()
            amount_str = input("Сумма: ").strip()
            description = input("Описание (необязательно): ").strip()
            
            amount = float(amount_str)
            self.wallet_service.add_income(amount, category, description)
            self._save_current_user()
            print(f"✓ Доход {amount:,.2f} добавлен в категорию '{category}'")
        except ValueError:
            print("❌ Ошибка: неверный формат суммы")
        except FinanceAppException as e:
            print(f"❌ Ошибка: {e}")
    
    def _add_expense(self):
        """Добавить расход."""
        print("\n--- Добавление расхода ---")
        try:
            category = input("Категория: ").strip()
            amount_str = input("Сумма: ").strip()
            description = input("Описание (необязательно): ").strip()
            
            amount = float(amount_str)
            self.wallet_service.add_expense(amount, category, description)
            self._save_current_user()
            print(f"✓ Расход {amount:,.2f} добавлен в категорию '{category}'")
        except BudgetExceededException as e:
            print(f"⚠️  {e}")
            self._save_current_user()  # Транзакция все равно сохраняется
        except ValueError:
            print("❌ Ошибка: неверный формат суммы")
        except FinanceAppException as e:
            print(f"❌ Ошибка: {e}")
    
    def _set_budget(self):
        """Установить бюджет."""
        print("\n--- Установка бюджета ---")
        try:
            category = input("Категория: ").strip()
            limit_str = input("Лимит: ").strip()
            
            limit = float(limit_str)
            self.wallet_service.set_budget(category, limit)
            self._save_current_user()
            print(f"✓ Бюджет для категории '{category}' установлен: {limit:,.2f}")
        except ValueError:
            print("❌ Ошибка: неверный формат лимита")
        except FinanceAppException as e:
            print(f"❌ Ошибка: {e}")
    
    def _show_statistics(self):
        """Показать статистику."""
        print("\n" + "=" * 60)
        print("📊 СТАТИСТИКА")
        print("=" * 60)
        
        total_income = self.wallet_service.get_total_income()
        total_expense = self.wallet_service.get_total_expense()
        balance = self.wallet_service.get_balance()
        
        print(f"\n💰 Общий доход: {total_income:,.2f}")
        print(f"💸 Общие расходы: {total_expense:,.2f}")
        print(f"💵 Баланс: {balance:,.2f}")
        
        # Доходы по категориям
        income_by_category = self.wallet_service.get_income_by_category()
        if income_by_category:
            print("\n📈 Доходы по категориям:")
            for category, amount in sorted(income_by_category.items()):
                print(f"  • {category}: {amount:,.2f}")
        
        # Расходы по категориям
        expense_by_category = self.wallet_service.get_expense_by_category()
        if expense_by_category:
            print("\n📉 Расходы по категориям:")
            for category, amount in sorted(expense_by_category.items()):
                print(f"  • {category}: {amount:,.2f}")
        
        print("=" * 60)
    
    def _show_budgets(self):
        """Показать бюджеты."""
        print("\n" + "=" * 60)
        print("📋 БЮДЖЕТЫ ПО КАТЕГОРИЯМ")
        print("=" * 60)
        
        budget_status = self.wallet_service.get_budget_status()
        
        if not budget_status:
            print("Бюджеты не установлены")
            return
        
        for category, status in sorted(budget_status.items()):
            print(f"\n📁 {category}:")
            print(f"  Лимит: {status['limit']:,.2f}")
            print(f"  Потрачено: {status['spent']:,.2f}")
            
            remaining = status['remaining']
            if remaining >= 0:
                print(f"  Осталось: {remaining:,.2f} ✓")
            else:
                print(f"  ПРЕВЫШЕНИЕ: {abs(remaining):,.2f} ⚠️")
        
        print("=" * 60)
    
    def _show_balance(self):
        """Показать баланс."""
        balance = self.wallet_service.get_balance()
        print(f"\n💵 Текущий баланс: {balance:,.2f}")
    
    def _transfer(self):
        """Перевод другому пользователю."""
        print("\n--- Перевод ---")
        try:
            recipient = input("Логин получателя: ").strip()
            amount_str = input("Сумма: ").strip()
            description = input("Описание (необязательно): ").strip()
            
            amount = float(amount_str)
            self.wallet_service.transfer(recipient, amount, description)
            self._save_current_user()
            
            # Сохранить получателя
            recipient_user = self.user_service.users[recipient]
            self.storage_service.save_user(recipient_user)
            
            print(f"✓ Перевод {amount:,.2f} пользователю '{recipient}' выполнен")
        except ValueError:
            print("❌ Ошибка: неверный формат суммы")
        except FinanceAppException as e:
            print(f"❌ Ошибка: {e}")
        except Exception as e:
            print(f"❌ Ошибка: {e}")
    
    def _export_report(self):
        """Экспортировать отчет."""
        print("\n--- Экспорт отчета ---")
        print("1. JSON")
        print("2. CSV")
        
        choice = input("Выберите формат: ").strip()
        
        format_map = {'1': 'json', '2': 'csv'}
        if choice not in format_map:
            print("❌ Неверный выбор")
            return
        
        try:
            data = {
                'total_income': self.wallet_service.get_total_income(),
                'total_expense': self.wallet_service.get_total_expense(),
                'balance': self.wallet_service.get_balance(),
                'income_by_category': self.wallet_service.get_income_by_category(),
                'expense_by_category': self.wallet_service.get_expense_by_category(),
                'budget_status': self.wallet_service.get_budget_status()
            }
            
            user = self.user_service.get_current_user()
            file_path = self.storage_service.export_report(
                user.username,
                data,
                format_map[choice]
            )
            print(f"✓ Отчет экспортирован: {file_path}")
        except Exception as e:
            print(f"❌ Ошибка: {e}")
    
    def _show_alerts(self):
        """Показать оповещения."""
        alerts = self.wallet_service.check_alerts()
        
        print("\n🔔 Оповещения:")
        if alerts:
            for alert in alerts:
                print(f"  {alert}")
        else:
            print("  ✓ Все в порядке!")
    
    def _show_help(self):
        """Показать справку."""
        print("\n" + "=" * 60)
        print("📖 СПРАВКА")
        print("=" * 60)
        print("""
Приложение для управления личными финансами.

ОСНОВНЫЕ КОМАНДЫ:
  1 - Добавить доход (категория, сумма)
  2 - Добавить расход (категория, сумма)
  3 - Установить бюджет на категорию
  4 - Показать статистику (доходы, расходы по категориям)
  5 - Показать бюджеты и остатки
  6 - Показать текущий баланс
  7 - Перевести деньги другому пользователю
  8 - Экспортировать отчет (JSON или CSV)
  9 - Проверить оповещения
  0 - Выход из приложения

ПРИМЕРЫ:
  • Добавить доход: категория "Зарплата", сумма 50000
  • Добавить расход: категория "Еда", сумма 500
  • Установить бюджет: категория "Еда", лимит 10000

ОПОВЕЩЕНИЯ:
  • Превышение бюджета по категории
  • Расходы превысили доходы
  • Бюджет близок к исчерпанию (осталось <20%)

ДАННЫЕ:
  • Автоматически сохраняются при выходе
  • Автоматически загружаются при входе
        """)
        print("=" * 60)
    
    def _logout(self):
        """Выход из системы."""
        self._save_current_user()
        self.user_service.logout()
        print("✓ Вы вышли из системы")