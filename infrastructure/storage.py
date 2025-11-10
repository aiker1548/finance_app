"""
Модуль для сохранения и загрузки данных.
"""
import json
import os
from pathlib import Path
from typing import Dict
from core.models import User


class StorageService:
    """Сервис для сохранения и загрузки данных."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
    
    def _get_user_file(self, username: str) -> Path:
        """Получить путь к файлу пользователя."""
        return self.data_dir / f"{username}.json"
    
    def save_user(self, user: User) -> None:
        """Сохранить данные пользователя в файл."""
        user_file = self._get_user_file(user.username)
        with open(user_file, 'w', encoding='utf-8') as f:
            json.dump(user.to_dict(), f, ensure_ascii=False, indent=2)
    
    def load_user(self, username: str) -> User:
        """Загрузить данные пользователя из файла."""
        user_file = self._get_user_file(username)
        if not user_file.exists():
            raise FileNotFoundError(f"Файл пользователя '{username}' не найден")
        
        with open(user_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return User.from_dict(data)
    
    def user_exists(self, username: str) -> bool:
        """Проверить существование файла пользователя."""
        return self._get_user_file(username).exists()
    
    def load_all_users(self) -> Dict[str, User]:
        """Загрузить всех пользователей."""
        users = {}
        for user_file in self.data_dir.glob("*.json"):
            try:
                with open(user_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    user = User.from_dict(data)
                    users[user.username] = user
            except Exception as e:
                print(f"Ошибка загрузки пользователя из {user_file}: {e}")
        
        return users
    
    def save_all_users(self, users: Dict[str, User]) -> None:
        """Сохранить всех пользователей."""
        for user in users.values():
            self.save_user(user)
    
    def export_report(self, username: str, data: dict, format: str = 'json') -> str:
        """Экспортировать отчет в файл."""
        reports_dir = self.data_dir / "reports"
        reports_dir.mkdir(exist_ok=True)
        
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if format == 'json':
            report_file = reports_dir / f"{username}_report_{timestamp}.json"
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        elif format == 'csv':
            import csv
            report_file = reports_dir / f"{username}_report_{timestamp}.csv"
            with open(report_file, 'w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Категория', 'Тип', 'Сумма'])
                
                if 'income_by_category' in data:
                    for category, amount in data['income_by_category'].items():
                        writer.writerow([category, 'Доход', amount])
                
                if 'expense_by_category' in data:
                    for category, amount in data['expense_by_category'].items():
                        writer.writerow([category, 'Расход', amount])
        else:
            raise ValueError(f"Неподдерживаемый формат: {format}")
        
        return str(report_file)