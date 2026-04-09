"""Абстрактный модуль для работы с API"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional


class AbstractAPI(ABC):
    """Абстрактный класс для работы с API"""

    @abstractmethod
    def _connect(self) -> None:
        """
        Приватный метод подключения к API.
        Должен быть реализован в дочернем классе.
        """
        pass

    @abstractmethod
    def get_aeroplanes_by_country(self, country_name: str) -> List[Dict]:
        """
        Метод получения информации о самолетах по названию страны.

        Args:
            country_name: Название страны

        Returns:
            List[Dict]: Список словарей с данными о самолетах
        """
        pass
