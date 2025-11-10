"""
Запуск всех тестов из корневой директории проекта.

Использование:
    python tests/run.py
"""
import sys
import os
import unittest

# Добавляем корневую директорию проекта в путь
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

if __name__ == '__main__':
    # Загружаем тесты
    loader = unittest.TestLoader()
    start_dir = os.path.dirname(os.path.abspath(__file__))
    suite = loader.discover(start_dir, pattern='test_*.py')
    
    # Запускаем тесты с подробным выводом
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Выводим итоги
    print("\n" + "="*70)
    print(f"Всего тестов: {result.testsRun}")
    print(f"Успешно: {result.testsRun - len(result.failures) - len(result.errors)}")
    if result.failures:
        print(f"Провалено: {len(result.failures)}")
    if result.errors:
        print(f"Ошибок: {len(result.errors)}")
    print("="*70)
    
    # Возвращаем код выхода
    sys.exit(0 if result.wasSuccessful() else 1)