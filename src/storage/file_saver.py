"""Модуль для работы с файловым хранилищем"""

import json
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, List

from src.models.aeroplane import Aeroplane


class AbstractFileSaver(ABC):
    """Абстрактный класс для работы с файлами"""

    @abstractmethod
    def add_aeroplane(self, aeroplane: Aeroplane) -> bool:
        """Добавление информации о самолете в файл"""
        pass

    @abstractmethod
    def get_aeroplanes(self, **criteria: Any) -> List[Aeroplane]:
        """
        Получение данных из файла по указанным критериям.

        Args:
            **criteria: Критерии фильтрации (например, origin_country="Russia")
        """
        pass

    @abstractmethod
    def delete_aeroplane(self, aeroplane: Aeroplane) -> bool:
        """Удаление информации о самолете из файла"""
        pass


class JSONSaver(AbstractFileSaver):
    """Класс для сохранения информации о самолетах в JSON-файл"""

    __slots__ = ("_filename",)

    def __init__(self, filename: str = "aeroplanes.json") -> None:
        """
        Инициализация JSON сохранителя.

        Args:
            filename: Имя файла для сохранения (приватный атрибут)
        """
        self._filename: str = filename
        self._ensure_file_exists()

    def _ensure_file_exists(self) -> None:
        """Приватный метод проверки существования файла"""
        if not os.path.exists(self._filename):
            with open(self._filename, "w", encoding="utf-8") as f:
                json.dump([], f)

    def _load_data(self) -> List[Dict[str, Any]]:
        """
        Приватный метод загрузки данных из файла.

        Returns:
            List[Dict[str, Any]]: Список словарей с данными
        """
        try:
            with open(self._filename, "r", encoding="utf-8") as f:
                data: List[Dict[str, Any]] = json.load(f)
                return data
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _save_data(self, data: List[Dict[str, Any]]) -> None:
        """
        Приватный метод сохранения данных в файл.

        Args:
            data: Данные для сохранения
        """
        with open(self._filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_aeroplane(self, aeroplane: Aeroplane) -> bool:
        """
        Добавление самолета в файл (без дублирования).

        Args:
            aeroplane: Объект самолета

        Returns:
            bool: True если добавление успешно
        """
        data: List[Dict[str, Any]] = self._load_data()
        aeroplane_dict: Dict[str, Any] = aeroplane.to_dict()

        # Проверка на дубликаты по ICAO24
        for i, item in enumerate(data):
            if item.get("icao24") == aeroplane_dict["icao24"]:
                data[i] = aeroplane_dict
                self._save_data(data)
                return True

        data.append(aeroplane_dict)
        self._save_data(data)
        return True

    def get_aeroplanes(self, **criteria: Any) -> List[Aeroplane]:
        """
        Получение самолетов из файла по критериям.

        Args:
            **criteria: Критерии фильтрации (например, origin_country="Russia")

        Returns:
            List[Aeroplane]: Список объектов самолетов
        """
        data: List[Dict[str, Any]] = self._load_data()
        aeroplanes: List[Aeroplane] = []

        for item in data:
            match: bool = True
            for key, value in criteria.items():
                if key in item and item[key] != value:
                    match = False
                    break

            if match:
                try:
                    aeroplanes.append(Aeroplane.from_dict(item))
                except ValueError:
                    continue

        return aeroplanes

    def delete_aeroplane(self, aeroplane: Aeroplane) -> bool:
        """
        Удаление самолета из файла.

        Args:
            aeroplane: Объект самолета для удаления

        Returns:
            bool: True если удаление успешно
        """
        data: List[Dict[str, Any]] = self._load_data()
        initial_length: int = len(data)

        data = [item for item in data if item.get("icao24") != aeroplane._icao24]

        if len(data) < initial_length:
            self._save_data(data)
            return True
        return False

    def get_all(self) -> List[Aeroplane]:
        """
        Получение всех самолетов из файла.

        Returns:
            List[Aeroplane]: Список всех объектов самолетов
        """
        return self.get_aeroplanes()

    def delete_all(self) -> bool:
        """
        Удаление всех данных из файла.

        Returns:
            bool: True если удаление успешно
        """
        self._save_data([])
        return True
