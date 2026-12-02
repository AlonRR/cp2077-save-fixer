"""The base game's open-world weather states, in order: the list a save's weather state index points into.

Read from the game's own `weatherStates` array in `base/weather/24h_basic/cp2077_master_env_ep1_v006.env`
(game 2.5), 15 entries. Index 0 is `24h_weather_sunny` and 13 is `q306_rainy_night`, the two points the saves pin
down. How it was read and what stays unknown: `docs/research/save-format-2026-11-30/weather-states.md`.
An index of 15 or more is not a base-game state.
"""

WEATHER_STATES: tuple[str, ...] = (
    "24h_weather_sunny",
    "24h_weather_rain",
    "24h_weather_fog",
    "24h_weather_pollution",
    "24h_weather_toxic_rain",
    "24h_weather_sandstorm",
    "24h_weather_light_clouds",
    "24h_weather_cloudy",
    "24h_weather_heavy_clouds",
    "q302_squat_morning",
    "q302_deeb_blue",
    "sa_courier_clouds",
    "q306_epilogue_cloudy_morning",
    "q306_rainy_night",
    "q302_light_rain",
)
