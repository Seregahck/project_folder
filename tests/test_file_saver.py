"""Тесты для классов работы с файлами"""

import unittest
import json
import os
import tempfile
import sys
import os.path as path

sys.path.insert(0, path.abspath(path.join(path.dirname(__file__), '..')))

from src.storage.file_saver import JSONSaver
from src.models.aeroplane import Aeroplane


class TestJSONSaver(unittest.TestCase):
    """Тесты для JSONSaver"""

    def setUp(self):
        """Подготовка тестовых данных"""
        # Создаем временный файл для тестов
        self.temp_file = tempfile.NamedTemporaryFile(
            mode='w', suffix='.json', delete=False
        )
        self.temp_file.close()

        # Создаем экземпляр JSONSaver с временным файлом
        self.saver = JSONSaver(self.temp_file.name)

        # Создаем тестовый самолет
        self.aeroplane = Aeroplane(
            icao24="TEST123",
            callsign="FL123",
            origin_country="Test Country",
            velocity=250.5,
            baro_altitude=10000,
            geo_altitude=10200,
            longitude=37.5,
            latitude=55.5,
            on_ground=False,
        )

    def tearDown(self):
        """Очистка после тестов"""
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)

    def test_add_and_get(self):
        """Тест добавления и получения"""
        self.saver.add_aeroplane(self.aeroplane)
        aeroplanes = self.saver.get_all()

        self.assertEqual(len(aeroplanes), 1)
        # Используем _icao24 для доступа к приватному атрибуту
        self.assertEqual(aeroplanes[0]._icao24, "TEST123")
        self.assertEqual(aeroplanes[0].callsign, "FL123")

    def test_delete_not_found(self):
        """Тест удаления несуществующего самолета"""
        result = self.saver.delete_aeroplane(self.aeroplane)
        self.assertFalse(result)

    def test_save_and_load(self):
        """Тест сохранения и загрузки"""
        self.saver.add_aeroplane(self.aeroplane)

        # Создаем новый экземпляр и загружаем данные
        new_saver = JSONSaver(self.temp_file.name)
        aeroplanes = new_saver.get_all()

        self.assertEqual(len(aeroplanes), 1)
        self.assertEqual(aeroplanes[0]._icao24, "TEST123")

    def test_add_multiple(self):
        """Тест добавления нескольких самолетов"""
        aeroplane2 = Aeroplane(
            icao24="TEST456",
            callsign="FL456",
            origin_country="Test Country 2",
            velocity=300.0,
            baro_altitude=12000,
            geo_altitude=None,
            longitude=-80.0,
            latitude=40.0,
            on_ground=False,
        )

        self.saver.add_aeroplane(self.aeroplane)
        self.saver.add_aeroplane(aeroplane2)

        aeroplanes = self.saver.get_all()
        self.assertEqual(len(aeroplanes), 2)

        # Проверяем, что оба самолета есть
        icao_codes = [a._icao24 for a in aeroplanes]
        self.assertIn("TEST123", icao_codes)
        self.assertIn("TEST456", icao_codes)


if __name__ == "__main__":
    unittest.main()
