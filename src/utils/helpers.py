from typing import List, Optional

from src.models.aeroplane import Aeroplane


def filter_by_country(
    aeroplanes: List[Aeroplane], countries: List[str]
) -> List[Aeroplane]:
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
    return [a for a in aeroplanes if a._origin_country in countries]


def filter_by_altitude_range(
    aeroplanes: List[Aeroplane], min_alt: Optional[float], max_alt: Optional[float]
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
    sorted_aeroplanes = sorted(
        valid, key=lambda x: x.altitude if x.altitude is not None else 0, reverse=True
    )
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
        f"{'Позывной':<15} {'Страна регистрации':<30} {'Высота (м)':<12} {'Скорость (м/с)':<12} {'На земле':<10}"
    )
    lines.append("-" * 90)

    for a in aeroplanes:
        # Получаем callsign, сразу преобразуем в строку
        callsign_raw = a.callsign
        if callsign_raw is None:
            callsign_display = "Н/Д"
        else:
            # Создаем обычную строковую переменную
            callsign_str = str(callsign_raw)
            if len(callsign_str) > 14:
                callsign_display = callsign_str[:11] + "..."
            else:
                callsign_display = callsign_str

        # Получаем страну
        origin_display = str(a._origin_country)
        if len(origin_display) > 29:
            origin_display = origin_display[:26] + "..."

        # Получаем высоту
        if a.altitude is not None:
            altitude_display = f"{float(a.altitude):.0f}"
        else:
            altitude_display = "Н/Д"

        # Получаем скорость
        if a.velocity is not None:
            velocity_display = f"{float(a.velocity):.0f}"
        else:
            velocity_display = "Н/Д"

        # Получаем статус
        on_ground_display = "Да" if a.on_ground else "Нет"

        # Формируем строку
        line = f"{callsign_display:<15} {origin_display:<30} {altitude_display:<12} {velocity_display:<12} {on_ground_display:<10}"
        lines.append(line)

    lines.append("=" * 90)
    lines.append(f"Всего самолетов: {len(aeroplanes)}")

    return "\n".join(lines)
