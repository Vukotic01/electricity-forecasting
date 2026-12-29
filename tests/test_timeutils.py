from datetime import UTC, date, datetime

from forecasting.timeutils import local_day_bounds, local_day_hours, local_day_length_hours

TZ = "Europe/Belgrade"


def test_ordinary_day_has_24_hours():
    assert local_day_length_hours(date(2024, 6, 15), TZ) == 24


def test_spring_forward_day_has_23_hours():
    # Clocks move forward on the last Sunday of March.
    assert local_day_length_hours(date(2024, 3, 31), TZ) == 23


def test_fall_back_day_has_25_hours():
    # Clocks move back on the last Sunday of October.
    assert local_day_length_hours(date(2024, 10, 27), TZ) == 25


def test_bounds_are_utc_and_match_the_known_offset():
    # Belgrade is UTC+2 (CEST) in June.
    start, end = local_day_bounds(date(2024, 6, 15), TZ)
    assert start.tzinfo is UTC
    assert end.tzinfo is UTC
    assert start == datetime(2024, 6, 14, 22, tzinfo=UTC)
    assert end == datetime(2024, 6, 15, 22, tzinfo=UTC)


def test_local_day_hours_count_matches_length():
    assert len(local_day_hours(date(2024, 3, 31), TZ)) == 23
    assert len(local_day_hours(date(2024, 6, 15), TZ)) == 24
    assert len(local_day_hours(date(2024, 10, 27), TZ)) == 25


def test_local_day_hours_are_one_apart_and_utc():
    hours = local_day_hours(date(2024, 10, 27), TZ)
    assert all(h.tzinfo is UTC for h in hours)
    diffs = {(b - a).total_seconds() for a, b in zip(hours, hours[1:], strict=False)}
    assert diffs == {3600.0}
