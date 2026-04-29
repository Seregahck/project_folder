"""Тесты для API классов"""

import pytest
from unittest.mock import Mock, patch
import requests
from src.api import AeroplanesAPI


@pytest.fixture
def api():
    """Фикстура для создания экземпляра API"""
    with patch('requests.Session') as mock_session:
        # Настройка мок-сессии
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"boundingbox": ["50.0", "60.0", "30.0", "40.0"]}
        ]

        mock_session_instance = Mock()
        mock_session_instance.get.return_value = mock_response
        mock_session.return_value = mock_session_instance

        api_instance = AeroplanesAPI()
        api_instance._session = mock_session_instance
        api_instance._is_connected = True

        yield api_instance


class TestAeroplanesAPI:
    def test_init(self):
        """Тест инициализации API"""
        api = AeroplanesAPI()
        assert api._nominatim_url == "https://nominatim.openstreetmap.org/search"
        assert api._opensky_url == "https://opensky-network.org/api/states/all"
        assert api._session is None
        assert api._is_connected is False

    @patch('requests.Session')
    def test_connect_success(self, mock_session):
        """Тест успешного подключения к API"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_session_instance = Mock()
        mock_session_instance.get.return_value = mock_response
        mock_session.return_value = mock_session_instance

        api = AeroplanesAPI()
        api._connect()

        assert api._is_connected is True
        assert api._session is not None

    @patch('requests.Session')
    def test_connect_failure(self, mock_session):
        """Тест ошибки подключения к API"""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_session_instance = Mock()
        mock_session_instance.get.return_value = mock_response
        mock_session.return_value = mock_session_instance

        api = AeroplanesAPI()

        with pytest.raises(ConnectionError, match="Ошибка подключения к API"):
            api._connect()

        assert api._is_connected is False

    @patch('requests.Session')
    def test_get_session_creates_connection(self, mock_session):
        """Тест получения сессии с созданием подключения"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_session_instance = Mock()
        mock_session_instance.get.return_value = mock_response
        mock_session.return_value = mock_session_instance

        api = AeroplanesAPI()
        session = api._get_session()

        assert session is not None
        assert api._is_connected is True

    def test_get_country_coordinates_success(self, api):
        """Тест успешного получения координат страны"""
        with patch.object(api._session, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = [
                {"boundingbox": ["50.0", "60.0", "30.0", "40.0"]}
            ]
            mock_get.return_value = mock_response

            result = api._get_country_coordinates("Russia")

            assert result == ["50.0", "60.0", "30.0", "40.0"]
            mock_get.assert_called_once()

    def test_get_country_coordinates_not_found(self, api):
        """Тест когда страна не найдена"""
        with patch.object(api._session, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = []
            mock_get.return_value = mock_response

            result = api._get_country_coordinates("InvalidCountry")

            assert result is None

    def test_get_country_coordinates_error(self, api):
        """Тест ошибки при получении координат"""
        with patch.object(api._session, 'get') as mock_get:
            mock_get.side_effect = Exception("Network error")

            result = api._get_country_coordinates("Russia")

            assert result is None

    def test_get_aeroplanes_in_area_success(self, api):
        """Тест успешного получения самолетов в области"""
        bounding_box = ["50.0", "60.0", "30.0", "40.0"]

        mock_states = [
            [
                "abc123",
                "AAL123",
                "USA",
                None,
                None,
                30.0,
                50.0,
                10000.0,
                False,
                250.0,
                None,
                None,
                None,
                10000.0,
            ],
            [
                "def456",
                "BAW456",
                "UK",
                None,
                None,
                31.0,
                51.0,
                8000.0,
                False,
                230.0,
                None,
                None,
                None,
                8000.0,
            ],
        ]

        with patch.object(api._session, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = {"states": mock_states}
            mock_get.return_value = mock_response

            result = api._get_aeroplanes_in_area(bounding_box)

            assert len(result) == 2
            assert result[0]["icao24"] == "abc123"
            assert result[0]["callsign"] == "AAL123"
            assert result[0]["origin_country"] == "USA"
            assert result[1]["icao24"] == "def456"

    def test_get_aeroplanes_in_area_empty_response(self, api):
        """Тест пустого ответа от API"""
        bounding_box = ["50.0", "60.0", "30.0", "40.0"]

        with patch.object(api._session, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = {"states": []}
            mock_get.return_value = mock_response

            result = api._get_aeroplanes_in_area(bounding_box)

            assert result == []

    def test_get_aeroplanes_in_area_invalid_coordinates(self, api):
        """Тест с некорректными координатами"""
        bounding_box = ["invalid", "60.0", "30.0", "40.0"]

        result = api._get_aeroplanes_in_area(bounding_box)

        assert result == []

    def test_get_aeroplanes_in_area_error(self, api):
        """Тест ошибки при получении самолетов"""
        bounding_box = ["50.0", "60.0", "30.0", "40.0"]

        with patch.object(api._session, 'get') as mock_get:
            mock_get.side_effect = Exception("API Error")

            result = api._get_aeroplanes_in_area(bounding_box)

            assert result == []

    def test_get_aeroplanes_by_country_no_coordinates(self, api):
        """Тест когда координаты страны не найдены"""
        with patch.object(api, '_get_country_coordinates', return_value=None):
            result = api.get_aeroplanes_by_country("InvalidCountry")

            assert result == []

    def test_close(self, api):
        """Тест закрытия сессии"""
        api.close()

        assert api._session is None
        assert api._is_connected is False

    @patch('requests.Session')
    def test_connect_with_request_exception(self, mock_session):
        """Тест исключения при подключении"""
        mock_session_instance = Mock()
        mock_session_instance.get.side_effect = requests.RequestException(
            "Connection failed"
        )
        mock_session.return_value = mock_session_instance

        api = AeroplanesAPI()

        with pytest.raises(ConnectionError, match="Не удалось подключиться к API"):
            api._connect()

        assert api._is_connected is False

    def test_get_aeroplanes_in_area_with_partial_state_data(self, api):
        """Тест с частичными данными о самолете"""
        bounding_box = ["50.0", "60.0", "30.0", "40.0"]

        # State с недостаточным количеством элементов
        mock_states = [
            ["abc123"],  # Только ICAO24
            ["def456", "TEST123", "Test"],  # Частичные данные
        ]

        with patch.object(api._session, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = {"states": mock_states}
            mock_get.return_value = mock_response

            result = api._get_aeroplanes_in_area(bounding_box)

            # Должны быть добавлены только валидные записи
            assert len(result) == 0  # или 1 в зависимости от логики

    def test_get_aeroplanes_by_country_empty_name(self, api):
        """Тест с пустым названием страны"""
        result = api.get_aeroplanes_by_country("")

        # Должен вернуть пустой список, не вызывая ошибок
        assert result == []
