"""Вспомогательные функции для работы с данными"""

from typing import List, Optional
from models.aeroplane import Aeroplane


def filter_by_country(aeroplanes: List[Aeroplane], countries: List[str]) -> List[Aeroplane]:
    """
    Фильтрация самолетов по стране регистрации.

    Args:
        aeroplanes: Список самолетов
        countries: Список стран для фильтрации

    Returns:
        List[Aeroplane]: Отфильтрованный список
    """
    if not countries:
        return aeroplanes
    return [a for a in aeroplanes if a.origin_country in countries]


def filter_by_altitude_range(
        aeroplanes: List[Aeroplane],
        min_alt: Optional[float],
        max_alt: Optional[float]
) -> List[Aeroplane]:
    """
    Фильтрация самолетов по диапазону высот.

    Args:
        aeroplanes: Список самолетов
        min_alt: Минимальная высота
        max_alt: Максимальная высота

    Returns:
        List[Aeroplane]: Отфильтрованный список
    """
    result = []
    for a in aeroplanes:
        alt = a.altitude
        if alt is None:
            continue
        if min_alt is not None and alt < min_alt:
            continue
        if max_alt is not None and alt > max_alt:
            continue
        result.append(a)
    return result


def get_top_by_altitude(aeroplanes: List[Aeroplane], n: int) -> List[Aeroplane]:
    """
    Получение топ N самолетов по высоте.

    Args:
        aeroplanes: Список самолетов
        n: Количество самолетов для вывода

    Returns:
        List[Aeroplane]: Топ N самолетов
    """
    valid = [a for a in aeroplanes if a.altitude is not None]
    sorted_aeroplanes = sorted(valid, key=lambda x: x.altitude, reverse=True)
    return sorted_aeroplanes[:n]


def format_aeroplane_table(aeroplanes: List[Aeroplane]) -> str:
    """
    Форматирование списка самолетов в виде таблицы.

    Args:
        aeroplanes: Список самолетов

    Returns:
        str: Отформатированная строка таблицы
    """
    if not aeroplanes:
        return "Самолеты не найдены"

    lines = []
    lines.append("=" * 90)
    lines.append(
        f"{'Позывной':<15} {'Страна регистрации':<30} {'Высота (м)':<12} {'Скорость (м/с)':<12} {'На земле':<10}")
    lines.append("-" * 90)

    for a in aeroplanes:
        callsign = a.callsign if a.callsign else "Н/Д"
        if len(callsign) > 14:
            callsign = callsign[:11] + "..."

        origin = a.origin_country if len(a.origin_country) <= 29 else a.origin_country[:26] + "..."
        altitude = f"{a.altitude:.0f}" if a.altitude is not None else "Н/Д"
        velocity = f"{a.velocity:.0f}" if a.velocity is not None else "Н/Д"
        on_ground = "Да" if a.on_ground else "Нет"

        lines.append(f"{callsign:<15} {origin:<30} {altitude:<12} {velocity:<12} {on_ground:<10}")

    lines.append("=" * 90)
    lines.append(f"Всего самолетов: {len(aeroplanes)}")

    return "\n".join(lines)
