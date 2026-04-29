"""Главный модуль программы для мониторинга воздушного пространства"""

import json
import os
import sys
from typing import Optional, List

# Добавляем путь к src для импорта модулей
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from src.api import AeroplanesAPI
from src.models.aeroplane import Aeroplane
from src.storage.file_saver import JSONSaver
from src.utils.helpers import (
    filter_by_altitude_range,
    filter_by_country,
    format_aeroplane_table,
    get_top_by_altitude,
)

# Путь к файлу данных в директории data
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)
DATA_FILE = os.path.join(DATA_DIR, "aeroplanes.json")


class AeroplanesMonitor:
    """Основной класс мониторинга"""

    def __init__(self) -> None:
        """Инициализация мониторинга"""
        self.api = AeroplanesAPI()
        self.saver = JSONSaver(DATA_FILE)
        self.current_aeroplanes: List[Aeroplane] = []

    def get_aeroplanes_for_country(self, country: str) -> bool:
        """
        Получение самолетов для страны.

        Args:
            country: Название страны

        Returns:
            bool: True если получены данные
        """
        print(f"\nПолучение информации о самолетах над {country}...")
        aeroplanes_data = self.api.get_aeroplanes_by_country(country)
        self.current_aeroplanes = Aeroplane.cast_to_object_list(aeroplanes_data)

        if self.current_aeroplanes:
            for a in self.current_aeroplanes:
                self.saver.add_aeroplane(a)
            print(
                f"Найдено {len(self.current_aeroplanes)} самолетов. Данные сохранены."
            )
            print(format_aeroplane_table(self.current_aeroplanes[:15]))
            return True
        else:
            print("Самолеты не найдены или произошла ошибка.")
            return False

    def show_top_by_altitude(self, n: int) -> None:
        """Показать топ N самолетов по высоте"""
        aeroplanes = (
            self.current_aeroplanes if self.current_aeroplanes else self.saver.get_all()
        )
        if aeroplanes:
            top = get_top_by_altitude(aeroplanes, n)
            print(format_aeroplane_table(top))
        else:
            print("Нет данных. Сначала получите данные о самолетах.")

    def filter_by_country(self, countries: List[str]) -> None:
        """Фильтрация по странам"""
        aeroplanes = (
            self.current_aeroplanes if self.current_aeroplanes else self.saver.get_all()
        )
        filtered = filter_by_country(aeroplanes, countries)
        print(format_aeroplane_table(filtered))

    def filter_by_altitude(self, min_alt: Optional[float] = None, max_alt: Optional[float] = None) -> None:
        """Фильтрация по диапазону высот"""
        aeroplanes = (
            self.current_aeroplanes if self.current_aeroplanes else self.saver.get_all()
        )
        filtered = filter_by_altitude_range(aeroplanes, min_alt, max_alt)
        print(format_aeroplane_table(filtered))

    def show_saved(self) -> None:
        """Показать сохраненные данные"""
        saved = self.saver.get_all()
        if saved:
            print(format_aeroplane_table(saved))
        else:
            print("Файл пуст. Сначала получите данные о самолетах.")

    def clear_data(self) -> None:
        """Очистить файл с данными"""
        self.saver.delete_all()
        print("Файл очищен.")


def user_interaction() -> None:
    """Функция взаимодействия с пользователем через консоль"""
    print("\n" + "=" * 60)
    print("🛩  СИСТЕМА МОНИТОРИНГА ВОЗДУШНОГО ПРОСТРАНСТВА  🛩")
    print("=" * 60)

    monitor = AeroplanesMonitor()

    while True:
        print("\n" + "─" * 50)
        print("ГЛАВНОЕ МЕНЮ:")
        print("1. Получить данные о самолетах над страной")
        print("2. Показать топ N самолетов по высоте")
        print("3. Фильтрация по стране регистрации")
        print("4. Фильтрация по диапазону высот")
        print("5. Показать сохраненные данные из файла")
        print("6. Очистить файл с данными")
        print("0. Выход")
        print("─" * 50)

        choice = input("Выберите действие: ").strip()

        if choice == "0":
            print("\nДо свидания!")
            break

        elif choice == "1":
            country = input(
                "\nВведите название страны (например, Russia, Spain, Canada): "
            ).strip()
            if country:
                monitor.get_aeroplanes_for_country(country)

        elif choice == "2":
            try:
                n = int(input("Введите количество самолетов для топа: "))
                if n > 0:
                    monitor.show_top_by_altitude(n)
            except ValueError:
                print("Ошибка: введите корректное число")

        elif choice == "3":
            countries_input = input(
                "Введите страны через пробел (например, Russia United States): "
            ).strip()
            if countries_input:
                monitor.filter_by_country(countries_input.split())

        elif choice == "4":
            try:
                min_alt = input("Минимальная высота (м) [Enter - пропустить]: ").strip()
                max_alt = input(
                    "Максимальная высота (м) [Enter - пропустить]: "
                ).strip()

                min_val: Optional[float] = float(min_alt) if min_alt else None
                max_val: Optional[float] = float(max_alt) if max_alt else None

                monitor.filter_by_altitude(min_val, max_val)
            except ValueError:
                print("Ошибка: введите корректные числа")

        elif choice == "5":
            monitor.show_saved()

        elif choice == "6":
            confirm = (
                input("Вы уверены, что хотите очистить файл? (да/нет): ")
                .strip()
                .lower()
            )
            if confirm == "да":
                monitor.clear_data()

        else:
            print("Неверный выбор. Попробуйте снова.")


def run_tests() -> None:
    """Запуск всех тестов проекта"""
    import unittest

    print("\n" + "=" * 50)
    print("ЗАПУСК ТЕСТОВ")
    print("=" * 50)

    tests_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests")
    loader = unittest.TestLoader()
    suite = loader.discover(tests_path, pattern="test_*.py")

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print("\n" + "=" * 50)
    if result.wasSuccessful():
        print("ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО! ✅")
    else:
        print(
            f"ТЕСТЫ ПРОВАЛЕНЫ! ❌ (не пройдено: {len(result.failures) + len(result.errors)})"
        )
    print("=" * 50)


def main() -> None:
    """Главная функция программы"""
    print("\nВыберите режим:")
    print("1. Запустить основную программу")
    print("2. Запустить тесты")

    choice = input("Ваш выбор: ").strip()

    if choice == "2":
        run_tests()
    else:
        user_interaction()


if __name__ == "__main__":
    main()
