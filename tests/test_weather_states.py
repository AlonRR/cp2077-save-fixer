"""The base game's weather list: the two points the saves pin down, and the length the doc states."""

from cp2077_save_fixer.weather_states import WEATHER_STATES


def test_index_zero_is_sunny():
    assert WEATHER_STATES[0] == "24h_weather_sunny"


def test_index_13_is_q306_rainy_night():
    assert WEATHER_STATES[13] == "q306_rainy_night"


def test_length_matches_the_doc():
    assert len(WEATHER_STATES) == 15
    assert len(set(WEATHER_STATES)) == 15
