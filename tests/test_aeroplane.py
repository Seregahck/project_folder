"""Тесты для класса Aeroplane"""

import unittest
from src.models.aeroplane import Aeroplane


class TestAeroplane(unittest.TestCase):
    """Тестовый класс для Aeroplane"""

    def setUp(self):
        """Подготовка тестовых данных"""
        self.aeroplane1 = Aeroplane(
            icao24="ABC123",
            callsign="FL123",
            origin_country="Russia",
            velocity=250.5,
            baro_altitude=10000,
            geo_altitude=10200,
            longitude=37.5,
            latitude=55.5,
            on_ground=False
        )

        self.aeroplane2 = Aeroplane(
            icao24="DEF456",
            callsign="FL456",
            origin_country="USA",
            velocity=300.0,
            baro_altitude=12000,
            geo_altitude=None,
            longitude=-80.0,
            latitude=40.0,
            on_ground=False
        )

    def test_creation(self):
        """Тест создания объекта"""
        self.assertEqual(self.aeroplane1.icao24, "ABC123")
        self.assertEqual(self.aeroplane1.callsign, "FL123")
        self.assertEqual(self.aeroplane1.origin_country, "Russia")
        self.assertEqual(self.aeroplane1.velocity, 250.5)
        self.assertEqual(self.aeroplane1.altitude, 10200)

    def test_validation_raises_error(self):
        """Тест валидации - ожидаем ошибку при пустом ICAO24"""
        with self.assertRaises(ValueError):
            Aeroplane(
                icao24="",
                callsign="FL123",
                origin_country="Russia",
                velocity=250.5,
                baro_altitude=10000,
                geo_altitude=10200,
                longitude=37.5,
                latitude=55.5,
                on_ground=False
            )

    def test_comparison_methods(self):
        """Тест методов сравнения"""
        # Сравнение по высоте
        self.assertLess(self.aeroplane1, self.aeroplane2)
        self.assertGreater(self.aeroplane2, self.aeroplane1)

    def test_to_dict(self):
        """Тест преобразования в словарь"""
        aeroplane_dict = self.aeroplane1.to_dict()
        self.assertEqual(aeroplane_dict['icao24'], "ABC123")
        self.assertEqual(aeroplane_dict['callsign'], "FL123")
        self.assertEqual(aeroplane_dict['origin_country'], "Russia")

    def test_from_dict(self):
        """Тест создания из словаря"""
        data = {
            'icao24': 'XYZ789',
            'callsign': 'FL789',
            'origin_country': 'Canada',
            'velocity': 200.0,
            'baro_altitude': 8000,
            'geo_altitude': None,
            'longitude': -75.0,
            'latitude': 45.0,
            'on_ground': False
        }
        aeroplane = Aeroplane.from_dict(data)
        self.assertEqual(aeroplane.icao24, "XYZ789")
        self.assertEqual(aeroplane.origin_country, "Canada")

    def test_altitude_priority(self):
        """Тест приоритета геометрической высоты"""
        self.assertEqual(self.aeroplane1.altitude, 10200)  # geo_altitude
        self.assertEqual(self.aeroplane2.altitude, 12000)  # baro_altitude

    def test_slots(self):
        """Тест использования __slots__"""
        with self.assertRaises(AttributeError):
            self.aeroplane1.new_attribute = "test"


if __name__ == "__main__":
    unittest.main()
