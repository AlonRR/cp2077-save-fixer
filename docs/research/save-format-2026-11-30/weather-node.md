# `WorldStateSystem/WeatherWorldState`: the node's layout (game 2.5 / 2.31)

Decoded 2 Dec 2026 from every save we have: 100 saves with the node (82 in the game's saves folder, 18 controlled-test
saves). The parser `src/cp2077_save_fixer/weather_node.py` reads **100 of 100** and refuses none; `tests/test_weather_node.py`
holds its tests on synthetic bytes. Sizes seen: 120 to 144 bytes (14 sizes). Nothing here is a save's bytes beyond field
examples.

## Layout (little endian)

The first 57 bytes are fixed, so a field's offset does not move with the sources' name lengths. Only the sources do.

| Offset | Type | Field | Evidence (100 saves) |
|---|---|---|---|
| 0 | u32 | the node's own index | 61 distinct values, 98 to 1152 |
| 4 | f32 | a float, 0 to about 9.x, wraps | 68 saves round to 0, the rest 1 to 9; meaning unknown |
| 8 | i32 | progress counter | -4 to 18, 17 distinct values; grows with the story (`local-saves.md` Q3); meaning unknown |
| 12 | u8 | flag | 1 in 90, 0 in 10; meaning unknown |
| 13 | f32 f32 | a pair | 0 0 in 92; 1.0 1.0 in 5; 0 0.76, 0.26 0.13 (W2 holds 0.26 0.13, W3 0.75 0.37), so a value that moves; meaning unknown |
| 21 | 8 x f32 | eight floats | look like two vectors or a position and a rotation; unknown |
| **53** | **u32** | **state index (candidate)** | see below |
| 57 | sources | no count stored; parsed until 4 bytes remain | exactly 2 sources in all 100 |
| end-4 | u32 | trailer | 1 in 60, 0 in 40; meaning unknown |

Each **source** (20 bytes after its name): the name as the save's packed-int length, negative for ASCII (`0x94` is 20
characters, `RuntimeSystemWeather`; a name of 64 or more characters continues the length, which the parser reads), the
ASCII bytes, then

| Field | Type | Values |
|---|---|---|
| first | u32 | 0 in 92 first sources and 97 second ones; 7 in 8 first, 6 or 7 in 3 second |
| weight | f32 | first source always 1.0 (the current), second 0.0 in 94, 1.0 in 6 |
| blend | f32 | 0.x to 13; moves between saves |
| priority | f32 | 0.16 for `RuntimeSystemWeather` (all 131 of them); 0.001, 0.5, 1, 5, 10, 30, 100, 120, 180, 400 for quest names |
| tail | u32 | first source 0, 1, 2, 5, 6, 7, 8, 17; second source 0 or 1 |

Source names seen: `RuntimeSystemWeather` (131 of the 200 sources) and 30 other distinct names, quest or mission ones
(`q003_meeting_militech`, `sq026_04_hiromi`, `ue_metro`, ...) and `None` in three saves. That matches the
`questPlayEnv_SetWeather` `source`, as `local-saves.md` Q3 noted. The node size varies with the names only (143 bytes with
`RuntimeSystemWeather` twice; 120 to 144 overall).

## The state index at byte 53

- **Fixed offset in every layout.** The earlier worry that "the offset does not fit" other layouts does not hold: it was the
  source name that changed length, not the header. Byte 53 is the u32 right before the first source's name in all 100 saves,
  including the 120 to 140-byte ones, so a fault can read it with `weather_node.parse(...).state_index`, or by
  `struct.unpack_from("<I", node, 53)`, for any save of this game version. A future layout change is caught by the parser
  raising, not by a wrong read.
- **Ground truth: five saves only**, from `controlled-tests.md` (the weather named by the game's own call at save time):

| Save | Weather state when saved | Index at 53 |
|---|---|---|
| W1, W1b, N1, N1b | `24h_weather_sunny` | 0 |
| W2, W3 | `q306_rainy_night` | 13 |
| N2 | `24h_weather_mist` (Nova City 2) | 44 |

  Same state, same value (W2 and W3, a save and its re-save; W1, W1b, N1, N1b). A different state, a different value. Both
  non-zero values are saves with `RuntimeSystemWeather` as source and a **tail of 0**; no other save has a runtime source with tail 0.
  Index 44 is past what a vanilla list of the 24h states would need, which fits a list extended by Nova City 2; that save is
  the one that crashes without the mod. That the field is a position in the weather list is still a hypothesis: nothing was
  read from the game's list.
- **Not the state index: the first source's tail.** The same state (`24h_weather_sunny`) has tail 2 in W1/N1 and 6 in E1, so
  it is not a state id. It is 0 in the three saves with a non-zero index, 1 to 17 otherwise (unknown).

### Candidate state index per save (names only)

All 100 parsed. By value, with the first source; the weather state of the saves not in the ground-truth table above is not
known.

| Index | First source | Saves |
|---|---|---|
| 0 | `RuntimeSystemWeather` | 47: AutoSave-0 to -4, -13 to -19; ManualSave-7, -15, -23, -25, -26, -27, -30, -36, -38, -40, -42, -44 to -49; QuickSave-0, -1, -9; controlled-test W1, W1b, N1, N1b, E1 to E3 and copies |
| 0 | a quest name | 20: ManualSave-0, -1, -5, -14, -17, -18, -24, -28, -32 to -35; QuickSave-3 to -8; PointOfNoReturnSave-0 |
| 1 | a quest name | 5: ManualSave-2, -6, -8, -29; QuickSave-2 |
| 2 | `RuntimeSystemWeather` | ManualSave-13 |
| 2 | `sq004_camp_drive` | ManualSave-31 |
| 4 | `sq025_insurgence` | ManualSave-16 |
| 6 | `RuntimeSystemWeather` | 16: AutoSave-5 to -12; ManualSave-3, -12, -4, -19, -37, -39, -43; Corpo-1 |
| 6 | `q110_vdb_market_area` | ManualSave-20, -21, -22 |
| 7 | `RuntimeSystemWeather` | ManualSave-11 |
| 8 | `RuntimeSystemWeather` | corpoConvert-1, ManualSave-10, NomadAllRomance-1 |
| 13 | `RuntimeSystemWeather` | controlled-test W2, W3 |
| 44 | `RuntimeSystemWeather` | controlled-test N2 |

## What stays unknown

- Whether 6, 7 and 8 (28 saves, runtime source) are other vanilla states (rain, fog, ...) or something else: no weather name
  was recorded for those saves. A save whose weather is read from the game at save time, one per vanilla state, would settle it.
- What index a quest-source save's value means (0 to 6 across 31 names): it may index the quest's own weather list.
- Whether the index is the position in a list that a weather mod extends (13 vs 44 suggest it); the game's list was not read.
- Fields at 4, 8, 12, 13, 21 (floats), the sources' `first`, `blend`, `tail` and the trailer: only value ranges known.
- Only game 2.5 / 2.31 saves; no save of another game version was in the set.
