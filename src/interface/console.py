"""Модуль для консольного интерфейса пользователя"""

from typing import List

from api import AeroplanesAPI
from models.aeroplane import Aeroplane
from storage.file_saver import JSONSaver
from utils.helpers import (
    filter_by_altitude_range,
    filter_by_country,
    format_aeroplane_table,
    get_top_by_altitude,
)


def user_interaction() -> None:
    """
    Функция взаимодействия с пользователем через консоль.
    """
    print("\n" + "=" * 60)
    print("🛩  СИСТЕМА МОНИТОРИНГА ВОЗДУШНОГО ПРОСТРАНСТВА  🛩")
    print("=" * 60)

    api = AeroplanesAPI()
    saver = JSONSaver()
    current_aeroplanes: List[Aeroplane] = []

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
                print(f"\nПолучение информации о самолетах над {country}...")
                aeroplanes_data = api.get_aeroplanes_by_country(country)
                current_aeroplanes = Aeroplane.cast_to_object_list(aeroplanes_data)

                if current_aeroplanes:
                    for a in current_aeroplanes:
                        saver.add_aeroplane(a)
                    print(
                        f"Найдено {len(current_aeroplanes)} самолетов. Данные сохранены."
                    )
                    print(format_aeroplane_table(current_aeroplanes[:15]))
                else:
                    print("Самолеты не найдены или произошла ошибка.")

        elif choice == "2":
            try:
                n = int(input("Введите количество самолетов для топа: "))
                if n > 0:
                    aeroplanes = (
                        current_aeroplanes if current_aeroplanes else saver.get_all()
                    )
                    if aeroplanes:
                        top = get_top_by_altitude(aeroplanes, n)
                        print(format_aeroplane_table(top))
                    else:
                        print("Нет данных. Сначала выполните пункт 1.")
            except ValueError:
                print("Ошибка: введите корректное число")

        elif choice == "3":
            countries_input = input(
                "Введите страны через пробел (например, Russia United States): "
            ).strip()
            if countries_input:
                countries = countries_input.split()
                aeroplanes = (
                    current_aeroplanes if current_aeroplanes else saver.get_all()
                )
                filtered = filter_by_country(aeroplanes, countries)
                print(format_aeroplane_table(filtered))

        elif choice == "4":
            try:
                min_alt = input("Минимальная высота (м) [Enter - пропустить]: ").strip()
                max_alt = input(
                    "Максимальная высота (м) [Enter - пропустить]: "
                ).strip()

                min_val = float(min_alt) if min_alt else None
                max_val = float(max_alt) if max_alt else None

                aeroplanes = (
                    current_aeroplanes if current_aeroplanes else saver.get_all()
                )
                filtered = filter_by_altitude_range(aeroplanes, min_val, max_val)
                print(format_aeroplane_table(filtered))
            except ValueError:
                print("Ошибка: введите корректные числа")

        elif choice == "5":
            saved = saver.get_all()
            if saved:
                print(format_aeroplane_table(saved))
            else:
                print("Файл пуст. Сначала выполните пункт 1.")

        elif choice == "6":
            confirm = (
                input("Вы уверены, что хотите очистить файл? (да/нет): ")
                .strip()
                .lower()
            )
            if confirm == "да":
                saver.delete_all()
                print("Файл очищен.")

        else:
            print("Неверный выбор. Попробуйте снова.")
