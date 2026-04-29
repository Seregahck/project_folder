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
            on_ground=False,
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
            on_ground=False,
        )

    def test_creation(self):
        """Тест создания объекта"""
        self.assertEqual(self.aeroplane1._icao24, "ABC123")
        self.assertEqual(self.aeroplane1._callsign, "FL123")
        self.assertEqual(self.aeroplane1._origin_country, "Russia")
        self.assertEqual(self.aeroplane1._velocity, 250.5)
        self.assertEqual(self.aeroplane1.altitude, 10200)

    def test_validation_raises_error(self):
        """Тест валидации"""
        # Пустой icao24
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
                on_ground=False,
            )

        # Пустая страна
        with self.assertRaises(ValueError):
            Aeroplane(
                icao24="ABC123",
                callsign="FL123",
                origin_country="",
                velocity=250.5,
                baro_altitude=10000,
                geo_altitude=10200,
                longitude=37.5,
                latitude=55.5,
                on_ground=False,
            )

    def test_comparison_methods(self):
        """Тест методов сравнения"""
        # Сравнение по высоте
        self.assertLess(self.aeroplane1, self.aeroplane2)
        self.assertGreater(self.aeroplane2, self.aeroplane1)

        # Сравнение с None высотой
        plane_no_alt = Aeroplane(
            icao24="TEST2",
            callsign="TEST",
            origin_country="Test",
            velocity=100,
            baro_altitude=None,
            geo_altitude=None,
            longitude=0,
            latitude=0,
            on_ground=False,
        )

        self.assertGreater(self.aeroplane1, plane_no_alt)

        # Сравнение на равенство по ICAO24
        plane_equal = Aeroplane(
            icao24="ABC123",
            callsign="OTHER",
            origin_country="Other",
            velocity=100,
            baro_altitude=5000,
            geo_altitude=None,
            longitude=0,
            latitude=0,
            on_ground=False,
        )

        self.assertEqual(self.aeroplane1, plane_equal)

    def test_properties(self):
        """Тест всех property методов"""
        self.assertEqual(self.aeroplane1.callsign, "FL123")
        self.assertEqual(self.aeroplane1.velocity, 250.5)
        self.assertEqual(self.aeroplane1.baro_altitude, 10000)
        self.assertEqual(self.aeroplane1.geo_altitude, 10200)
        self.assertEqual(self.aeroplane1.longitude, 37.5)
        self.assertEqual(self.aeroplane1.latitude, 55.5)
        self.assertFalse(self.aeroplane1.on_ground)

        # Тест get_callsign (строка 135)
        self.assertEqual(self.aeroplane1.get_callsign, "FL123")

        # Тест get_origin_country (строка 145) - используем _origin_country
        self.assertEqual(self.aeroplane1._origin_country, "Russia")

    def test_altitude_priority(self):
        """Тест приоритета высоты"""
        # Приоритет geo_altitude
        self.assertEqual(self.aeroplane1.altitude, 10200)
        # Используем baro когда geo None
        self.assertEqual(self.aeroplane2.altitude, 12000)

        # Оба None
        plane_no_alt = Aeroplane(
            icao24="TEST",
            callsign="TEST",
            origin_country="Test",
            velocity=100,
            baro_altitude=None,
            geo_altitude=None,
            longitude=0,
            latitude=0,
            on_ground=False,
        )
        self.assertIsNone(plane_no_alt.altitude)

    def test_to_dict(self):
        """Тест преобразования в словарь"""
        aeroplane_dict = self.aeroplane1.to_dict()
        self.assertEqual(aeroplane_dict['icao24'], "ABC123")
        self.assertEqual(aeroplane_dict['callsign'], "FL123")
        self.assertEqual(aeroplane_dict['origin_country'], "Russia")
        self.assertEqual(aeroplane_dict['velocity'], 250.5)
        self.assertEqual(aeroplane_dict['baro_altitude'], 10000)
        self.assertEqual(aeroplane_dict['geo_altitude'], 10200)
        self.assertEqual(aeroplane_dict['altitude'], 10200)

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
            'on_ground': False,
        }
        aeroplane = Aeroplane.from_dict(data)
        self.assertEqual(aeroplane._icao24, "XYZ789")
        self.assertEqual(aeroplane._origin_country, "Canada")

        # Тест с отсутствующими полями
        data2 = {'icao24': 'TEST456'}
        aeroplane2 = Aeroplane.from_dict(data2)
        self.assertEqual(aeroplane2._icao24, "TEST456")
        self.assertEqual(aeroplane2._origin_country, "Unknown")

    def test_cast_to_object_list(self):
        """Тест преобразования списка словарей в список объектов"""
        data_list = [
            {
                'icao24': 'TEST1',
                'callsign': 'FL1',
                'origin_country': 'Country1',
                'velocity': 100,
                'baro_altitude': 5000,
                'geo_altitude': None,
                'longitude': 10,
                'latitude': 20,
                'on_ground': False,
            },
            {
                'icao24': 'TEST2',
                'callsign': 'FL2',
                'origin_country': 'Country2',
                'velocity': 200,
                'baro_altitude': 6000,
                'geo_altitude': None,
                'longitude': 30,
                'latitude': 40,
                'on_ground': True,
            },
        ]

        aeroplanes = Aeroplane.cast_to_object_list(data_list)
        self.assertEqual(len(aeroplanes), 2)
        self.assertEqual(aeroplanes[0]._icao24, "TEST1")
        self.assertEqual(aeroplanes[1]._icao24, "TEST2")

    def test_string_representation(self):
        """Тест строкового представления"""
        str_repr = str(self.aeroplane1)
        self.assertIn("FL123", str_repr)
        self.assertIn("Russia", str_repr)
        self.assertIn("10200", str_repr)

        # Тест с None callsign
        plane_no_callsign = Aeroplane(
            icao24="TEST",
            callsign=None,
            origin_country="Test",
            velocity=100,
            baro_altitude=5000,
            geo_altitude=None,
            longitude=0,
            latitude=0,
            on_ground=False,
        )
        str_repr2 = str(plane_no_callsign)
        self.assertIn("TEST", str_repr2)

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
                on_ground=False,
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
                on_ground=False,
            )

        def test_creation(self):
            """Тест создания объекта"""
            self.assertEqual(self.aeroplane1._icao24, "ABC123")
            self.assertEqual(self.aeroplane1._callsign, "FL123")
            self.assertEqual(self.aeroplane1._origin_country, "Russia")
            self.assertEqual(self.aeroplane1._velocity, 250.5)
            self.assertEqual(self.aeroplane1.altitude, 10200)

        def test_validation_raises_error(self):
            """Тест валидации"""
            # Пустой icao24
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
                    on_ground=False,
                )

            # Пустая страна
            with self.assertRaises(ValueError):
                Aeroplane(
                    icao24="ABC123",
                    callsign="FL123",
                    origin_country="",
                    velocity=250.5,
                    baro_altitude=10000,
                    geo_altitude=10200,
                    longitude=37.5,
                    latitude=55.5,
                    on_ground=False,
                )

        def test_comparison_methods(self):
            """Тест методов сравнения"""
            # Сравнение по высоте
            self.assertLess(self.aeroplane1, self.aeroplane2)
            self.assertGreater(self.aeroplane2, self.aeroplane1)

            # Сравнение с None высотой
            plane_no_alt = Aeroplane(
                icao24="TEST2",
                callsign="TEST",
                origin_country="Test",
                velocity=100,
                baro_altitude=None,
                geo_altitude=None,
                longitude=0,
                latitude=0,
                on_ground=False,
            )

            self.assertGreater(self.aeroplane1, plane_no_alt)

            # Сравнение на равенство по ICAO24
            plane_equal = Aeroplane(
                icao24="ABC123",
                callsign="OTHER",
                origin_country="Other",
                velocity=100,
                baro_altitude=5000,
                geo_altitude=None,
                longitude=0,
                latitude=0,
                on_ground=False,
            )

            self.assertEqual(self.aeroplane1, plane_equal)

        def test_properties(self):
            """Тест всех property методов"""
            self.assertEqual(self.aeroplane1.callsign, "FL123")
            self.assertEqual(self.aeroplane1.velocity, 250.5)
            self.assertEqual(self.aeroplane1.baro_altitude, 10000)
            self.assertEqual(self.aeroplane1.geo_altitude, 10200)
            self.assertEqual(self.aeroplane1.longitude, 37.5)
            self.assertEqual(self.aeroplane1.latitude, 55.5)
            self.assertFalse(self.aeroplane1.on_ground)

            # Тест get_callsign (строка 135)
            self.assertEqual(self.aeroplane1.get_callsign, "FL123")

        def test_altitude_priority(self):
            """Тест приоритета высоты"""
            # Приоритет geo_altitude
            self.assertEqual(self.aeroplane1.altitude, 10200)
            # Используем baro когда geo None
            self.assertEqual(self.aeroplane2.altitude, 12000)

            # Оба None
            plane_no_alt = Aeroplane(
                icao24="TEST",
                callsign="TEST",
                origin_country="Test",
                velocity=100,
                baro_altitude=None,
                geo_altitude=None,
                longitude=0,
                latitude=0,
                on_ground=False,
            )
            self.assertIsNone(plane_no_alt.altitude)

        def test_to_dict(self):
            """Тест преобразования в словарь"""
            aeroplane_dict = self.aeroplane1.to_dict()
            self.assertEqual(aeroplane_dict['icao24'], "ABC123")
            self.assertEqual(aeroplane_dict['callsign'], "FL123")
            self.assertEqual(aeroplane_dict['origin_country'], "Russia")
            self.assertEqual(aeroplane_dict['velocity'], 250.5)
            self.assertEqual(aeroplane_dict['baro_altitude'], 10000)
            self.assertEqual(aeroplane_dict['geo_altitude'], 10200)
            self.assertEqual(aeroplane_dict['altitude'], 10200)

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
                'on_ground': False,
            }
            aeroplane = Aeroplane.from_dict(data)
            self.assertEqual(aeroplane._icao24, "XYZ789")
            self.assertEqual(aeroplane._origin_country, "Canada")

            # Тест с отсутствующими полями
            data2 = {'icao24': 'TEST456'}
            aeroplane2 = Aeroplane.from_dict(data2)
            self.assertEqual(aeroplane2._icao24, "TEST456")
            self.assertEqual(aeroplane2._origin_country, "Unknown")

        def test_cast_to_object_list(self):
            """Тест преобразования списка словарей в список объектов"""
            data_list = [
                {
                    'icao24': 'TEST1',
                    'callsign': 'FL1',
                    'origin_country': 'Country1',
                    'velocity': 100,
                    'baro_altitude': 5000,
                    'geo_altitude': None,
                    'longitude': 10,
                    'latitude': 20,
                    'on_ground': False,
                },
                {
                    'icao24': 'TEST2',
                    'callsign': 'FL2',
                    'origin_country': 'Country2',
                    'velocity': 200,
                    'baro_altitude': 6000,
                    'geo_altitude': None,
                    'longitude': 30,
                    'latitude': 40,
                    'on_ground': True,
                },
            ]

            aeroplanes = Aeroplane.cast_to_object_list(data_list)
            self.assertEqual(len(aeroplanes), 2)
            self.assertEqual(aeroplanes[0]._icao24, "TEST1")
            self.assertEqual(aeroplanes[1]._icao24, "TEST2")

        def test_string_representation(self):
            """Тест строкового представления"""
            str_repr = str(self.aeroplane1)
            self.assertIn("FL123", str_repr)
            self.assertIn("Russia", str_repr)
            self.assertIn("10200", str_repr)

            # Тест с None callsign
            plane_no_callsign = Aeroplane(
                icao24="TEST",
                callsign=None,
                origin_country="Test",
                velocity=100,
                baro_altitude=5000,
                geo_altitude=None,
                longitude=0,
                latitude=0,
                on_ground=False,
            )
            str_repr2 = str(plane_no_callsign)
            self.assertIn("TEST", str_repr2)

        def test_float_validation(self):
            """Тест валидации чисел"""
            # Некорректная долгота (больше 180) - валидация преобразует в None
            plane = Aeroplane(
                icao24="TEST",
                callsign="TEST",
                origin_country="Test",
                velocity=100,
                baro_altitude=5000,
                geo_altitude=None,
                longitude=200,  # Больше 180
                latitude=0,
                on_ground=False,
            )
            # Долгота должна стать None, так как значение некорректно
            self.assertIsNone(plane.longitude)

            # Некорректная широта (меньше -90)
            plane2 = Aeroplane(
                icao24="TEST",
                callsign="TEST",
                origin_country="Test",
                velocity=100,
                baro_altitude=5000,
                geo_altitude=None,
                longitude=0,
                latitude=-100,  # Меньше -90
                on_ground=False,
            )
            # Широта должна стать None
            self.assertIsNone(plane2.latitude)

            # Отрицательная скорость - должна стать None (не обязательное поле)
            plane3 = Aeroplane(
                icao24="TEST",
                callsign="TEST",
                origin_country="Test",
                velocity=-50,  # Отрицательная скорость
                baro_altitude=5000,
                geo_altitude=None,
                longitude=0,
                latitude=0,
                on_ground=False,
            )
            # Скорость должна стать None, так как значение некорректно
            self.assertIsNone(plane3.velocity)

            # Барометрическая высота меньше -1000
            plane4 = Aeroplane(
                icao24="TEST",
                callsign="TEST",
                origin_country="Test",
                velocity=100,
                baro_altitude=-2000,  # Меньше -1000
                geo_altitude=None,
                longitude=0,
                latitude=0,
                on_ground=False,
            )
            # Высота должна стать None
            self.assertIsNone(plane4.baro_altitude)

        def test_slots(self):
            """Тест использования __slots__"""
            with self.assertRaises(AttributeError):
                self.aeroplane1.new_attribute = "test"

    if __name__ == "__main__":
        unittest.main()
