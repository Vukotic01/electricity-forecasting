"""Local calendar day boundaries, aware that a day can be 23, 24 or 25 hours long."""

from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo


def local_day_bounds(local_date: date, tz_name: str) -> tuple[datetime, datetime]:
    """Return the UTC [start, end) instants spanning one local calendar day."""
    tz = ZoneInfo(tz_name)
    next_date = local_date + timedelta(days=1)
    start_local = datetime(local_date.year, local_date.month, local_date.day, tzinfo=tz)
    end_local = datetime(next_date.year, next_date.month, next_date.day, tzinfo=tz)
    return start_local.astimezone(UTC), end_local.astimezone(UTC)


def local_day_length_hours(local_date: date, tz_name: str) -> int:
    """Return 23, 24 or 25: the number of hours in one local calendar day."""
    start, end = local_day_bounds(local_date, tz_name)
    return int((end - start).total_seconds() // 3600)


def local_day_hours(local_date: date, tz_name: str) -> list[datetime]:
    """Return the UTC timestamp of every hour in one local calendar day."""
    start, end = local_day_bounds(local_date, tz_name)
    hours = int((end - start).total_seconds() // 3600)
    return [start + timedelta(hours=i) for i in range(hours)]
