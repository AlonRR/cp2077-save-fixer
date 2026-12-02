# The base game's weather list (game 2.5)

The `u32` at byte 53 of a save's `WorldStateSystem/WeatherWorldState` node (`weather-node.md`) is read here as an index
into this list. Read 2 Dec 2026. The list is in `src/cp2077_save_fixer/weather_states.py`.

## Where it is

The `weatherStates` array of the world's master environment resource, in the game's archives:

- `base\weather\24h_basic\cp2077_master_env_ep1_v006.env` in `archive\pc\content\basegame_3_nightcity.archive`: 15 states.
- `ep1\weather\cp2077_ep1_master_env_ep1_v005.env` in `archive\pc\ep1\ep1_2_gamedata.archive`: the same 15, same order.
- Older `ep1\weather\cp2077_ep1_master_env_ep1_v001` to `v004.env` hold 11, 11, 12 and 12 states (earlier builds).
  `engine\environments\world_weather_preset.env` holds none.

Each entry is a `worldWeatherState` with `name` (a CName), `environmentAreaParameters` (the `.envparam` of the same
name under `base\weather\24h_basic\`), `effect` (a rain effect for the rainy ones), durations and a probability.

## How it was read

Paths are placeholders: `<game>` is the Cyberpunk 2077 folder, `<tools>` the WolvenKit CLI 9.1.1 folder, `<scratch>` a
new folder outside the game and the repo. `DOTNET_ROOT` and `DOTNET_ROOT_X64` point at a portable .NET 10.

```
<tools>/WolvenKit.CLI.exe archive <game>/archive/pc/content/<each archive>.archive -l -r weather
<tools>/WolvenKit.CLI.exe extract <game>/archive/pc/content/basegame_3_nightcity.archive -o <scratch>/out -r "cp2077_master_env_ep1_v006\.env$"
<tools>/WolvenKit.CLI.exe convert serialize <scratch>/out/base/weather/24h_basic/cp2077_master_env_ep1_v006.env -o <scratch>/json
```

Then `Data.RootChunk.weatherStates[i].Data.name` for i in order. The game folder was only read; nothing was extracted
into it. No extracted file is committed.

## The list (15)

| Index | Name |
|---|---|
| 0 | 24h_weather_sunny |
| 1 | 24h_weather_rain |
| 2 | 24h_weather_fog |
| 3 | 24h_weather_pollution |
| 4 | 24h_weather_toxic_rain |
| 5 | 24h_weather_sandstorm |
| 6 | 24h_weather_light_clouds |
| 7 | 24h_weather_cloudy |
| 8 | 24h_weather_heavy_clouds |
| 9 | q302_squat_morning |
| 10 | q302_deeb_blue |
| 11 | sa_courier_clouds |
| 12 | q306_epilogue_cloudy_morning |
| 13 | q306_rainy_night |
| 14 | q302_light_rain |

## Check against the known points

- Index 0 is `24h_weather_sunny`: matches the sunny saves (index 0).
- Index 13 is `q306_rainy_night`: matches W2 and W3 (13, with and without Enhanced Weather).
- Index 44 (Nova City 2's `24h_weather_mist`) is past the end of 15, so it is no base state: consistent with the crash.

## What stays unknown

- Which `.env` the running game uses for the open world was not traced; v006 (base) and v005 (ep1) agree and are the
  latest versions, so they are taken as the live list.
- Whether the engine appends a mod's states directly after index 14 (so a mod's states would be 15 and up) is not shown
  here; 44 fits a mod that adds many. A save with an index of 15 to 43 is not explained.
- Whether an index past the end is the only way a save crashes, and what the game does at exactly 15, is untested.
