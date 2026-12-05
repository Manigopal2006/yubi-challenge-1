from datetime import date
from decimal import Decimal


def year_fraction(start: date, end: date, convention: str, frequency: int = 2) -> Decimal:
    if end < start:
        return -year_fraction(end, start, convention, frequency)
    days = (end - start).days
    if convention == "ACT/360":
        return Decimal(days) / Decimal(360)
    if convention == "ACT/365F":
        return Decimal(days) / Decimal(365)
    if convention == "30E/360":
        d1, d2 = min(start.day, 30), min(end.day, 30)
        return Decimal(360 * (end.year-start.year) + 30 * (end.month-start.month) + d2-d1) / Decimal(360)
    if convention == "30/360-US":
        d1, d2 = start.day, end.day
        if d1 == 31 or (start.month == 2 and d1 == (date(start.year, 3, 1)-date(start.year, 2, 1)).days):
            d1 = 30
        if d2 == 31 and d1 == 30:
            d2 = 30
        if start.month == 2 and end.month == 2 and end.day == (date(end.year, 3, 1)-date(end.year, 2, 1)).days:
            d2 = 30
        return Decimal(360 * (end.year-start.year) + 30 * (end.month-start.month) + d2-d1) / Decimal(360)
    if convention == "ACT/ACT-ICMA":
        return Decimal(days) / Decimal(365 if start.year == end.year and (start.year % 4) else 366) if frequency == 1 else Decimal(days) / Decimal(365 if not (start.year % 4 == 0 and (start.year % 100 != 0 or start.year % 400 == 0)) else 366)
    if convention == "ACT/ACT":
        total = Decimal(0)
        cursor = start
        while cursor < end:
            year_end = date(cursor.year + 1, 1, 1)
            stop = min(end, year_end)
            leap = cursor.year % 4 == 0 and (cursor.year % 100 != 0 or cursor.year % 400 == 0)
            total += Decimal((stop-cursor).days) / Decimal(366 if leap else 365)
            cursor = stop
        return total
    raise ValueError(f"unsupported day-count convention: {convention}")
