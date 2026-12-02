# cp2077-save-fixer 0.3.0

## For players

- **Two new faults, three in all.** One run checks a save for each, and one fixed copy has every fixable fault fixed.
  - **The "modded" tag.** Game 2.5 marks a save made with mods with an icon and a warning, and the mark stays after the
    mods are gone. The fix clears it, the way NMST Modded Save Cleaner does (Nexus 36665). It comes back if the game saves
    again with mods still installed. Checked in game: the fixed saves load and show no icon in the load menu.
  - **A weather from a removed mod.** A save made during a weather that a mod added (seen with Nova City 2, Nexus 12490)
    crashes on load once the mod is removed. The fix sets the save's weather to one the base game has, so it loads, in
    sunny weather. Checked in game: the crashing save loads after the fix. If you still have the weather mod installed,
    you do not need this fix.
- **Game 2.31 saves** are now checked and fixed for the modded tag and the weather. The invisible-torso fix stays for game
  2.5 saves of a female V.
- The save report names the save's current weather.
- A fault that does not cover a save (the torso fault on a male V or on game 2.31) now reads "not checked", with the
  reason, and a save with nothing wrong reads "healthy" instead of "refused".
- Still never changes a save: the fix is a new ManualSave beside it. Saves it does not fully recognise are refused, with
  the reason. A save that is still broken after the fix (above all one that still crashes on load) is wanted: see the
  readme for where to send it.

## For developers

- Faults are one module each in `src/cp2077_save_fixer/faults/` (`docs/extending.md`, "A new fault").
- `weather_node.py` parses the WeatherWorldState node; `weather_states.py` holds the base game's 15 weather states, read
  from the game's own files with WolvenKit (`docs/research/save-format-2026-11-30/weather-states.md`).
- `known.py`'s `Game` can refuse a single fault for one game version (`refuse`).
- The controlled tests behind the weather fault: `docs/research/controlled-tests.md`.
