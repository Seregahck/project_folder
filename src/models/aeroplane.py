"""Модуль для работы с моделью самолета"""

from typing import Dict, List, Optional


class Aeroplane:
    """Класс для работы с информацией о самолете"""

    __slots__ = (
        "_icao24",
        "_callsign",
        "_origin_country",
        "_velocity",
        "_baro_altitude",
        "_geo_altitude",
        "_longitude",
        "_latitude",
        "_on_ground",
    )

    def __init__(
        self,
        icao24: str,
        callsign: Optional[str],
        origin_country: str,
        velocity: Optional[float],
        baro_altitude: Optional[float],
        geo_altitude: Optional[float],
        longitude: Optional[float],
        latitude: Optional[float],
        on_ground: bool,
    ) -> None:
        """
        Инициализация объекта самолета.

        Args:
            icao24: Уникальный идентификатор самолета (ICAO 24-bit address)
            callsign: Позывной самолета
            origin_country: Страна регистрации
            velocity: Скорость в м/с
            baro_altitude: Барометрическая высота в метрах
            geo_altitude: Геометрическая высота в метрах
            longitude: Долгота
            latitude: Широта
            on_ground: Находится ли на земле
        """
        self._icao24 = self._validate_string(icao24, "ICAO24", required=True)
        self._callsign = self._validate_string(callsign, "Callsign", required=False)
        self._origin_country = self._validate_string(
            origin_country, "Страна регистрации", required=True
        )
        self._velocity = self._validate_float(
            velocity, "Скорость", min_value=0, required=False
        )
        self._baro_altitude = self._validate_float(
            baro_altitude, "Барометрическая высота", min_value=-1000, required=False
        )
        self._geo_altitude = self._validate_float(
            geo_altitude, "Геометрическая высота", min_value=-1000, required=False
        )
        self._longitude = self._validate_float(
            longitude, "Долгота", min_value=-180, max_value=180, required=False
        )
        self._latitude = self._validate_float(
            latitude, "Широта", min_value=-90, max_value=90, required=False
        )
        self._on_ground = on_ground

    @staticmethod
    def _validate_string(
        value: Optional[str], field_name: str, required: bool = True
    ) -> Optional[str]:
        """
        Приватный метод валидации строковых значений.

        Args:
            value: Проверяемое значение
            field_name: Имя поля для сообщения об ошибке
            required: Обязательно ли поле

        Returns:
            Optional[str]: Валидное значение или None

        Raises:
            ValueError: Если значение не проходит валидацию
        """
        if required and (value is None or str(value).strip() == ""):
            raise ValueError(f"{field_name} не может быть пустым")
        return str(value).strip() if value else None

    @staticmethod
    def _validate_float(
        value: Optional[float],
        field_name: str,
        min_value: Optional[float] = None,
        max_value: Optional[float] = None,
        required: bool = False,
    ) -> Optional[float]:
        """
        Приватный метод валидации числовых значений.

        Args:
            value: Проверяемое значение
            field_name: Имя поля для сообщения об ошибке
            min_value: Минимальное допустимое значение
            max_value: Максимальное допустимое значение
            required: Обязательно ли поле

        Returns:
            Optional[float]: Валидное значение или None

        Raises:
            ValueError: Если значение не проходит валидацию
        """
        if value is None:
            if required:
                raise ValueError(f"{field_name} обязателен для заполнения")
            return None

        try:
            num_value = float(value)
            if min_value is not None and num_value < min_value:
                raise ValueError(f"{field_name} не может быть меньше {min_value}")
            if max_value is not None and num_value > max_value:
                raise ValueError(f"{field_name} не может быть больше {max_value}")
            return num_value
        except (TypeError, ValueError):
            if required:
                raise ValueError(f"{field_name} должен быть числом")
            return None

    @property
    def get_callsign(self) -> Optional[str]:  # строка 135
        return self.callsign

    @property
    def callsign(self) -> Optional[str]:
        """Getter для позывного"""
        return self._callsign

    @property
    def get_origin_country(self) -> Optional[str]:  # строка 145
        return self._origin_country

    @property
    def velocity(self) -> Optional[float]:
        """Getter для скорости"""
        return self._velocity

    @property
    def baro_altitude(self) -> Optional[float]:
        """Getter для барометрической высоты"""
        return self._baro_altitude

    @property
    def geo_altitude(self) -> Optional[float]:
        """Getter для геометрической высоты"""
        return self._geo_altitude

    @property
    def altitude(self) -> Optional[float]:
        """
        Возвращает высоту полета.
        Приоритет у геометрической высоты.

        Returns:
            Optional[float]: Высота в метрах или None
        """
        if self._geo_altitude is not None:
            return self._geo_altitude
        return self._baro_altitude

    @property
    def longitude(self) -> Optional[float]:
        """Getter для долготы"""
        return self._longitude

    @property
    def latitude(self) -> Optional[float]:
        """Getter для широты"""
        return self._latitude

    @property
    def on_ground(self) -> bool:
        """Getter для статуса на земле"""
        return self._on_ground

    def __lt__(self, other: "Aeroplane") -> bool:
        """
        Магический метод для сравнения по высоте (меньше).

        Args:
            other: Другой объект Aeroplane

        Returns:
            bool: True если текущий объект ниже
        """
        if not isinstance(other, Aeroplane):
            return NotImplemented
        alt_self = self.altitude if self.altitude is not None else float("-inf")
        alt_other = other.altitude if other.altitude is not None else float("-inf")
        return alt_self < alt_other

    def __gt__(self, other: "Aeroplane") -> bool:
        """
        Магический метод для сравнения по высоте (больше).

        Args:
            other: Другой объект Aeroplane

        Returns:
            bool: True если текущий объект выше
        """
        if not isinstance(other, Aeroplane):
            return NotImplemented
        alt_self = self.altitude if self.altitude is not None else float("-inf")
        alt_other = other.altitude if other.altitude is not None else float("-inf")
        return alt_self > alt_other

    def __eq__(self, other: object) -> bool:
        """
        Магический метод для сравнения на равенство.

        Args:
            other: Другой объект

        Returns:
            bool: True если объекты равны по ICAO24
        """
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self._icao24 == other._icao24

    @classmethod
    def from_dict(cls, data: Dict) -> "Aeroplane":
        """
        Создание объекта из словаря.

        Args:
            data: Словарь с данными

        Returns:
            Aeroplane: Новый объект самолета
        """
        return cls(
            icao24=data.get("icao24", ""),
            callsign=data.get("callsign"),
            origin_country=data.get("origin_country", "Unknown"),
            velocity=data.get("velocity"),
            baro_altitude=data.get("baro_altitude"),
            geo_altitude=data.get("geo_altitude"),
            longitude=data.get("longitude"),
            latitude=data.get("latitude"),
            on_ground=data.get("on_ground", True),
        )

    @classmethod
    def cast_to_object_list(cls, data_list: List[Dict]) -> List["Aeroplane"]:
        """
        Преобразование списка словарей в список объектов.

        Args:
            data_list: Список словарей с данными

        Returns:
            List[Aeroplane]: Список объектов самолетов
        """
        aeroplanes = []
        for data in data_list:
            try:
                aeroplanes.append(cls.from_dict(data))
            except ValueError as e:
                print(f"Ошибка при создании объекта: {e}")
        return aeroplanes

    def to_dict(self) -> Dict:
        """
        Преобразование объекта в словарь.

        Returns:
            Dict: Словарь с данными самолета
        """
        return {
            "icao24": self._icao24,
            "callsign": self._callsign,
            "origin_country": self._origin_country,
            "velocity": self._velocity,
            "baro_altitude": self._baro_altitude,
            "geo_altitude": self._geo_altitude,
            "altitude": self.altitude,
            "longitude": self._longitude,
            "latitude": self._latitude,
            "on_ground": self._on_ground,
        }

    def __str__(self) -> str:
        """Строковое представление объекта"""
        return (
            f"✈ {self._callsign or self._icao24} | {self._origin_country} | "
            f"Высота: {self.altitude if self.altitude else 'н/д'} м | "
            f"Скорость: {self._velocity if self._velocity else 'н/д'} м/с"
        )
