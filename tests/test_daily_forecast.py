"""Daily high and low temperature."""

import datetime as dt
import time
from zoneinfo import ZoneInfo

import pytest

import metno


@pytest.fixture
def set_zone(monkeypatch: pytest.MonkeyPatch):
    """Change the local time zone, which decides where a day starts."""

    def change(name: str) -> ZoneInfo:
        monkeypatch.setenv("TZ", name)
        time.tzset()
        return ZoneInfo(name)

    yield change
    monkeypatch.undo()
    time.tzset()


def entry(when: str, temperature: float, high: float, low: float, hourly=False) -> dict:
    data = {
        "instant": {"details": {"air_temperature": temperature}},
        "next_6_hours": {
            "details": {"air_temperature_max": high, "air_temperature_min": low}
        },
    }
    if hourly:
        data["next_1_hours"] = {"details": {"precipitation_amount": 0.0}}
    return {"time": when, "data": data}


def high_and_low(zone: ZoneInfo, *entries: dict) -> tuple:
    weather = metno.MetWeatherData({"lat": 60, "lon": 10}, websession=object())
    weather.data = {"properties": {"timeseries": list(entries)}}
    forecast = weather.get_weather(dt.datetime(2027, 1, 3, 12, tzinfo=zone))
    return forecast["temperature"], forecast["templow"]


def test_extremes_between_six_hour_entries(set_zone) -> None:
    assert high_and_low(
        set_zone("Asia/Kolkata"),
        entry("2027-01-03T00:00:00Z", 12.4, high=19.1, low=12.1),
        entry("2027-01-03T06:00:00Z", 19.1, high=21.1, low=19.0),
        entry("2027-01-03T12:00:00Z", 19.0, high=19.1, low=15.5),
        # From 23:30, so nearly all of it is the next day
        entry("2027-01-03T18:00:00Z", 15.5, high=15.5, low=9.0),
    ) == (21.1, 12.1)


def test_period_mostly_after_midnight_counts_for_the_next_day(set_zone) -> None:
    assert high_and_low(
        set_zone("Asia/Kolkata"),
        # From 23:30 on the day before
        entry("2027-01-02T18:00:00Z", 15.5, high=15.5, low=9.0),
        entry("2027-01-03T00:00:00Z", 12.4, high=19.1, low=12.1),
        entry("2027-01-03T06:00:00Z", 19.1, high=21.1, low=19.0),
        entry("2027-01-03T12:00:00Z", 19.0, high=19.1, low=15.5),
    ) == (21.1, 9.0)


@pytest.mark.parametrize("zone", ["America/New_York", "America/Sao_Paulo"])
def test_period_up_to_half_after_midnight_counts(set_zone, zone: str) -> None:
    assert high_and_low(
        set_zone(zone),
        entry("2027-01-03T18:00:00Z", 3.0, high=4.5, low=1.0),
        # From 19:00 until 01:00, or from 21:00 until 03:00
        entry("2027-01-04T00:00:00Z", 1.0, high=1.0, low=-4.0),
    ) == (4.5, -4.0)


def test_hourly_entries_use_their_own_temperature(set_zone) -> None:
    assert high_and_low(
        set_zone("Asia/Kolkata"),
        entry("2027-01-03T08:00:00Z", 20.5, high=21.0, low=15.0, hourly=True),
        entry("2027-01-03T09:00:00Z", 20.8, high=21.0, low=14.0, hourly=True),
    ) == (20.8, 20.5)
