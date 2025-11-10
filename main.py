"""
Точка входа в приложение для управления личными финансами.
"""
from cli.app import FinanceApp


def main():
    """Главная функция."""
    app = FinanceApp()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\n\n✓ Приложение завершено")
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")


if __name__ == "__main__":
    main()