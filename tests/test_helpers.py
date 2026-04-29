import pytest
from src.models.aeroplane import Aeroplane
from src.utils.helpers import (
    filter_by_country,
    filter_by_altitude_range,
    get_top_by_altitude,
    format_aeroplane_table,
)


@pytest.fixture
def sample_aeroplanes():
    """Фикстура с тестовыми самолетами"""
    return [
        Aeroplane(
            icao24="abc123",
            callsign="AAL123",
            origin_country="USA",
            velocity=250.0,
            baro_altitude=None,
            geo_altitude=10000.0,
            longitude=30.0,
            latitude=50.0,
            on_ground=False,
        ),
        Aeroplane(
            icao24="def456",
            callsign="BAW456",
            origin_country="UK",
            velocity=230.0,
            baro_altitude=None,
            geo_altitude=8000.0,
            longitude=31.0,
            latitude=51.0,
            on_ground=False,
        ),
        Aeroplane(
            icao24="ghi789",
            callsign="SAS789",
            origin_country="Sweden",
            velocity=200.0,
            baro_altitude=None,
            geo_altitude=5000.0,
            longitude=32.0,
            latitude=52.0,
            on_ground=False,
        ),
        Aeroplane(
            icao24="jkl001",
            callsign="LUF001",
            origin_country="Germany",
            velocity=0.0,
            baro_altitude=None,
            geo_altitude=None,
            longitude=33.0,
            latitude=53.0,
            on_ground=True,
        ),
        Aeroplane(
            icao24="mno002",
            callsign="AFR002",
            origin_country="France",
            velocity=270.0,
            baro_altitude=None,
            geo_altitude=12000.0,
            longitude=34.0,
            latitude=54.0,
            on_ground=False,
        ),
    ]


class TestFilterByCountry:
    def test_filter_with_valid_countries(self, sample_aeroplanes):
        """Фильтрация по существующим странам"""
        result = filter_by_country(sample_aeroplanes, ["USA", "UK"])
        assert len(result) == 2
        assert all(a._origin_country in ["USA", "UK"] for a in result)

    def test_filter_with_empty_countries(self, sample_aeroplanes):
        """Пустой список стран возвращает всех"""
        result = filter_by_country(sample_aeroplanes, [])
        assert result == sample_aeroplanes

    def test_filter_with_no_matches(self, sample_aeroplanes):
        """Страны без совпадений"""
        result = filter_by_country(sample_aeroplanes, ["Japan"])
        assert len(result) == 0


class TestFilterByAltitudeRange:
    def test_filter_both_bounds(self, sample_aeroplanes):
        """Фильтрация по диапазону высот"""
        result = filter_by_altitude_range(sample_aeroplanes, 6000, 11000)
        assert len(result) == 2
        assert all(6000 <= a.altitude <= 11000 for a in result)

    def test_filter_min_only(self, sample_aeroplanes):
        """Только минимальная высота"""
        result = filter_by_altitude_range(sample_aeroplanes, 9000, None)
        assert len(result) == 2
        assert all(a.altitude >= 9000 for a in result)

    def test_filter_max_only(self, sample_aeroplanes):
        """Только максимальная высота"""
        result = filter_by_altitude_range(sample_aeroplanes, None, 6000)
        assert len(result) == 1
        assert result[0].callsign == "SAS789"

    def test_filter_excludes_none_altitude(self, sample_aeroplanes):
        """Исключает самолеты с None высотой"""
        result = filter_by_altitude_range(sample_aeroplanes, 0, 20000)
        assert len(result) == 4
        assert all(a.altitude is not None for a in result)


class TestGetTopByAltitude:
    def test_get_top_3(self, sample_aeroplanes):
        """Топ 3 по высоте"""
        result = get_top_by_altitude(sample_aeroplanes, 3)
        assert len(result) == 3
        altitudes = [a.altitude for a in result]
        assert altitudes == [12000, 10000, 8000]

    def test_get_top_more_than_available(self, sample_aeroplanes):
        """Больше чем доступно"""
        result = get_top_by_altitude(sample_aeroplanes, 10)
        assert len(result) == 4

    def test_get_top_zero(self, sample_aeroplanes):
        """Ноль самолетов"""
        result = get_top_by_altitude(sample_aeroplanes, 0)
        assert len(result) == 0

    def test_get_top_empty_list(self):
        """Пустой список"""
        result = get_top_by_altitude([], 5)
        assert len(result) == 0


class TestFormatAeroplaneTable:
    def test_format_with_data(self, sample_aeroplanes):
        """Форматирование с данными"""
        result = format_aeroplane_table(sample_aeroplanes)
        assert "Самолеты не найдены" not in result
        assert "Всего самолетов: 5" in result
        assert "AAL123" in result
        assert "BAW456" in result
        assert "SAS789" in result
        assert "LUF001" in result
        assert "AFR002" in result

    def test_format_empty_list(self):
        """Пустой список"""
        result = format_aeroplane_table([])
        assert result == "Самолеты не найдены"

    def test_format_with_none_values(self):
        """Самолет с None значениями"""
        aeroplane = Aeroplane(
            icao24="test123",
            callsign=None,
            origin_country="Test",
            velocity=None,
            baro_altitude=None,
            geo_altitude=None,
            longitude=None,
            latitude=None,
            on_ground=True,
        )
        result = format_aeroplane_table([aeroplane])
        assert "Н/Д" in result
        assert "Да" in result
