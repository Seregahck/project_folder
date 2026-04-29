from typing import Dict, List, Optional, Union, cast

import requests
from requests import Session

from src.api.abstract_api import AbstractAPI


class AeroplanesAPI(AbstractAPI):
    """Класс для работы с API nominatim.openstreetmap и opensky-network"""

    __slots__ = ("_nominatim_url", "_opensky_url", "_session", "_is_connected")

    def __init__(self) -> None:
        """Инициализация API клиента"""
        self._nominatim_url = "https://nominatim.openstreetmap.org/search"
        self._opensky_url = "https://opensky-network.org/api/states/all"
        self._session: Optional[Session] = None
        self._is_connected = False

    def _connect(self) -> None:
        """
        Приватный метод подключения к API.
        Отправляет тестовый запрос для проверки соединения.
        """
        session = requests.Session()
        session.headers.update({"User-Agent": "AeroplanesMonitor/1.0"})

        try:
            response = session.get(
                self._nominatim_url, params={"q": "test", "format": "json"}, timeout=5
            )
            if response.status_code == 200:
                self._session = session
                self._is_connected = True
            else:
                self._is_connected = False
                raise ConnectionError(
                    f"Ошибка подключения к API. Статус код: {response.status_code}"
                )
        except requests.RequestException as e:
            self._is_connected = False
            raise ConnectionError(f"Не удалось подключиться к API: {e}")

    def _get_session(self) -> Session:
        """
        Возвращает активную сессию.

        Returns:
            Session: Активная сессия requests
        """
        if not self._is_connected or self._session is None:
            self._connect()
        return cast(Session, self._session)

    def _get_country_coordinates(self, country_name: str) -> Optional[List[str]]:
        """
        Получение координат страны (bounding box).

        Args:
            country_name: Название страны

        Returns:
            Optional[List[str]]: Список [юг, север, запад, восток] или None
        """
        session = self._get_session()

        params: Dict[str, Union[str, int]] = {
            "q": country_name,
            "format": "json",
            "limit": 1,
        }

        try:
            response = session.get(self._nominatim_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data and len(data) > 0:
                bounding_box = data[0].get("boundingbox", [])
                if bounding_box and len(bounding_box) == 4:
                    return bounding_box

            return None

        except Exception as e:
            print(f"Ошибка при получении координат страны: {e}")
            return None

    def _get_aeroplanes_in_area(self, bounding_box: List[str]) -> List[Dict]:
        """
        Получение самолетов в указанной области.

        Args:
            bounding_box: Список [юг, север, запад, восток]

        Returns:
            List[Dict]: Список данных о самолетах
        """
        session = self._get_session()

        # Преобразуем строки в float и фильтруем None значения
        params: Dict[str, float] = {}

        # Конвертируем строки в float, игнорируем пустые значения
        if len(bounding_box) >= 4:
            try:
                south = float(bounding_box[0]) if bounding_box[0] else None
                north = float(bounding_box[1]) if bounding_box[1] else None
                west = float(bounding_box[2]) if bounding_box[2] else None
                east = float(bounding_box[3]) if bounding_box[3] else None

                if south is not None:
                    params["lamin"] = south
                if north is not None:
                    params["lamax"] = north
                if west is not None:
                    params["lomin"] = west
                if east is not None:
                    params["lomax"] = east

            except (ValueError, TypeError):
                print(f"Ошибка преобразования координат: {bounding_box}")
                return []

        if not params:
            return []

        try:
            response = session.get(self._opensky_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            states = data.get("states", [])
            aeroplanes = []

            for state in states:
                if state and len(state) > 0:
                    aeroplane_data = {
                        "icao24": state[0],
                        "callsign": state[1].strip() if state[1] else None,
                        "origin_country": state[2],
                        "longitude": state[5],
                        "latitude": state[6],
                        "baro_altitude": state[7],
                        "on_ground": state[8],
                        "velocity": state[9],
                        "geo_altitude": state[13] if len(state) > 13 else None,
                    }
                    aeroplanes.append(aeroplane_data)

            return aeroplanes

        except Exception as e:
            print(f"Ошибка при получении данных о самолетах: {e}")
            return []

    def get_aeroplanes_by_country(self, country_name: str) -> List[Dict]:
        """
        Получение всех самолетов над территорией страны.

        Args:
            country_name: Название страны

        Returns:
            List[Dict]: Список данных о самолетах
        """
        bounding_box = self._get_country_coordinates(country_name)
        if bounding_box:
            return self._get_aeroplanes_in_area(bounding_box)
        return []

    def close(self) -> None:
        """Закрытие сессии"""
        if self._session:
            self._session.close()
            self._session = None
            self._is_connected = False
