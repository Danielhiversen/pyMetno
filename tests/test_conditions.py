"""Mapping of met.no symbol codes to conditions."""

import pytest

from metno import CONDITIONS


@pytest.mark.parametrize(
    ("symbol", "condition"),
    [
        ("cloudy", "cloudy"),
        ("lightrainshowers_day", "rainy"),
        ("lightrainshowers_night", "rainy"),
        ("lightrainshowers_polartwilight", "rainy"),
        ("lightsleetshowers_polartwilight", "snowy-rainy"),
        ("partlycloudy_polartwilight", "partlycloudy"),
        ("clearsky_day", "sunny"),
        ("clearsky_night", "clear-night"),
    ],
)
def test_symbol_variants(symbol: str, condition: str) -> None:
    assert CONDITIONS[symbol] == condition
