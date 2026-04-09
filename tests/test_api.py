"""Тесты для API классов"""

import unittest
from unittest.mock import patch, Mock
from api import AeroplanesAPI


class TestAeroplanesAPI(unittest.TestCase):
    """Тестовый класс для AeroplanesAPI"""

    def setUp(self):
        """Подготовка тестовых данных"""
        self.api = AeroplanesAPI()

    @patch('api.requests.Session.get')
    def test_get_country_coordinates_success(self, mock_get):
        """Тест успешного получения координат страны"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [{'boundingbox': ['50', '60', '30', '40']}]
        mock_get.return_value = mock_response

        result = self.api._get_country_coordinates("TestCountry")
        self.assertEqual(result, ['50', '60', '30', '40'])

    @patch('api.requests.Session.get')
    def test_get_country_coordinates_not_found(self, mock_get):
        """Тест когда страна не найдена"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = []
        mock_get.return_value = mock_response

        result = self.api._get_country_coordinates("NonexistentCountry")
        self.assertIsNone(result)

    @patch('api.requests.Session.get')
    def test_connection_error_handling(self, mock_get):
        """Тест обработки ошибки подключения"""
        mock_get.side_effect = Exception("Connection error")

        with self.assertRaises(ConnectionError):
            self.api._connect()

    def test_abstract_methods_exist(self):
        """Тест наличия абстрактных методов"""
        self.assertTrue(hasattr(AeroplanesAPI, 'get_aeroplanes_by_country'))
        self.assertTrue(callable(getattr(AeroplanesAPI, 'get_aeroplanes_by_country')))


if __name__ == "__main__":
    unittest.main()
