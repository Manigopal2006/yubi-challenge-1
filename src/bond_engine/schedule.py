from calendar import monthrange
from datetime import date, timedelta


def add_months(d: date, months: int, eom: bool = False) -> date:
    index = d.year * 12 + d.month - 1 + months
    year, month0 = divmod(index, 12)
    month = month0 + 1
    last = monthrange(year, month)[1]
    day = last if eom and d.day == monthrange(d.year, d.month)[1] else min(d.day, last)
    return date(year, month, day)


def is_month_end(d: date) -> bool:
    return d.day == monthrange(d.year, d.month)[1]


def adjust(d: date, convention: str, calendar: str = "WEEKEND") -> date:
    if convention == "NONE":
        return d
    if convention not in {"FOLLOWING", "MODIFIED_FOLLOWING", "PRECEDING"}:
        raise ValueError(f"unsupported business-day convention: {convention}")
    if calendar != "WEEKEND":
        raise ValueError(f"unsupported calendar: {calendar}")
    if d.weekday() < 5:
        return d
    step = -1 if convention == "PRECEDING" else 1
    moved = d
    while moved.weekday() >= 5:
        moved += timedelta(days=step)
    if convention == "MODIFIED_FOLLOWING" and moved.month != d.month:
        return adjust(d, "PRECEDING", calendar)
    return moved


def schedule(issue: date, maturity: date, frequency: int, eom: bool, stub: str) -> list[date]:
    if frequency not in (1, 2, 4, 12):
        raise ValueError("frequency must be one of 1, 2, 4, 12")
    if maturity <= issue:
        raise ValueError("maturity must be after issue date")
    months = 12 // frequency
    if stub not in {"SHORT_FRONT", "LONG_FRONT", "SHORT_BACK", "LONG_BACK"}:
        raise ValueError(f"unsupported stub rule: {stub}")
    dates = [maturity]
    cursor = maturity
    while True:
        prior = add_months(cursor, -months, eom)
        if prior <= issue:
            break
        dates.append(prior)
        cursor = prior
    dates.append(issue)
    dates.sort()
    if len(dates) >= 3:
        front_stub = (dates[1] - dates[0]).days != (add_months(dates[0], months, eom) - dates[0]).days
        back_stub = (dates[-1] - dates[-2]).days != (dates[-1] - add_months(dates[-1], -months, eom)).days
        if stub == "LONG_FRONT" and front_stub:
            del dates[1]
        if stub == "LONG_BACK" and back_stub:
            del dates[-2]
    return dates
