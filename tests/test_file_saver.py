"""Тесты для классов работы с файлами"""

import unittest
import os
import json
from models.aeroplane import Aeroplane
from storage.file_saver import JSONSaver


class TestJSONSaver(unittest.TestCase):
    """Тестовый класс для JSONSaver"""

    def setUp(self):
        """Подготовка тестовых данных"""
        self.test_filename = "test_aeroplanes.json"
        self.saver = JSONSaver(self.test_filename)
        self.aeroplane = Aeroplane(
            icao24="TEST123",
            callsign="TEST",
            origin_country="TestCountry",
            velocity=100.0,
            baro_altitude=5000,
            geo_altitude=5100,
            longitude=0,
            latitude=0,
            on_ground=False
        )

    def tearDown(self):
        """Очистка после тестов"""
        if os.path.exists(self.test_filename):
            os.remove(self.test_filename)

    def test_add_and_get(self):
        """Тест добавления и получения"""
        self.saver.add_aeroplane(self.aeroplane)
        aeroplanes = self.saver.get_all()
        self.assertEqual(len(aeroplanes), 1)
        self.assertEqual(aeroplanes[0].icao24, "TEST123")

    def test_no_duplicates(self):
        """Тест отсутствия дубликатов"""
        self.saver.add_aeroplane(self.aeroplane)
        self.saver.add_aeroplane(self.aeroplane)
        aeroplanes = self.saver.get_all()
        self.assertEqual(len(aeroplanes), 1)

    def test_delete(self):
        """Тест удаления"""
        self.saver.add_aeroplane(self.aeroplane)
        self.saver.delete_aeroplane(self.aeroplane)
        aeroplanes = self.saver.get_all()
        self.assertEqual(len(aeroplanes), 0)

    def test_delete_all(self):
        """Тест очистки всех данных"""
        self.saver.add_aeroplane(self.aeroplane)
        self.saver.delete_all()
        aeroplanes = self.saver.get_all()
        self.assertEqual(len(aeroplanes), 0)

    def test_get_by_criteria(self):
        """Тест получения по критериям"""
        self.saver.add_aeroplane(self.aeroplane)
        result = self.saver.get_aeroplanes(origin_country="TestCountry")
        self.assertEqual(len(result), 1)
        result_empty = self.saver.get_aeroplanes(origin_country="Nonexistent")
        self.assertEqual(len(result_empty), 0)

    def test_file_not_overwritten(self):
        """Тест что файл не перезаписывается при каждом запуске"""
        self.saver.add_aeroplane(self.aeroplane)

        # Создаем новый экземпляр и добавляем еще один самолет
        saver2 = JSONSaver(self.test_filename)
        aeroplane2 = Aeroplane(
            icao24="TEST456",
            callsign="TEST2",
            origin_country="TestCountry2",
            velocity=200.0,
            baro_altitude=6000,
            geo_altitude=None,
            longitude=10,
            latitude=10,
            on_ground=True
        )
        saver2.add_aeroplane(aeroplane2)

        aeroplanes = self.saver.get_all()
        self.assertEqual(len(aeroplanes), 2)


if __name__ == "__main__":
    unittest.main()
