# Extending the fixer

What the tool knows lives in one file, [`src/cp2077_save_fixer/known.py`](../src/cp2077_save_fixer/known.py): the game
versions whose saves it reads (`GAMES`) and the bodies whose torso entries it recognises (`BODIES`). The rest of the code
reads those lists when it runs and never names a version, a body or a hash. `tests/test_known.py` holds every entry to the
same rules, and declares a game version and a body of its own that work end to end without touching `known.py`.

Easy to extend does not mean easy to widen what gets written into strangers' saves. Each recipe below says what evidence
an entry needs **before** it ships: a save of that kind measured, and a fixed one loaded in game.

## A new game version

1. Measure real saves of that version: read them with a scratch copy of `GAMES` that holds the new version (the
   tool's own `check` refuses the version until then), and confirm the container reads (`fixer.read_save`) and the
   torso groups diagnose.
2. Add one line to `GAMES`: `Game(<saveVersion>, "<game version>")`.
3. Fix a broken save of that version, load it in game, and record both in `docs/findings.md`.
4. Update what players read, which names the versions by hand: `README.md`, `docs/nexus-page.md` and
   `docs/release-readme.txt` (inside the release zip, so rebuild it).

No other code changes. If the container itself differs (the chunk table not at offset 25, another chunk size), that is
a new layout, not an entry: `fixer.read_save` and `save_reader.rebuild` need the difference first, with a test.

Trial, 30 Nov 2026: adding `Game(269, "2.31")` was the only code change needed for game 2.31 saves to read, diagnose and
fix (36 real 2.31 saves read: 6 healthy female, 30 male; none broken). One test had listed 269 as unknown by hand; it now
takes the unknown versions from the list. The line was removed again: no broken 2.31 save has been seen or loaded.

## A new body

A body is one `Body` entry and one line in `BODIES`:

- `marks`: a regex its appearance names match and no other body's do (`_pwa_` for the female body);
- `tpp_torso`, `fpp_torso`: its third- and first-person torso pairs as real saves hold them (option, hash, appearance
  name before the skin tone, flag bytes);
- `underpants`, `extras`: the entry its FPP_Body ends with, and the other FPP_Body options kept as they are;
- `gender`: the metadata's `bodyGender` for it.

This only works for a body whose fault has the female body's shape: FPP_Body lacking its first-person pair, holding
nothing, other options, or a copy of the third-person pair instead. **The male body does not fit**: a healthy male
FPP_Body already holds `body_color` and `body_color_censored`, the names a broken female one holds. So the male body is
declared with `refuse` set, and fixing it needs new rules in `fixer.diagnose`, from a broken male save, not an entry.

Evidence before it ships: healthy and broken saves of that body measured, and a fixed one loaded in game. Then update
`README.md`, `docs/nexus-page.md` and `docs/release-readme.txt`, which say which bodies are fixed.

## A new option in FPP_Body

An option a broken save holds besides the torso (a new tattoo kind, say) goes into that body's `extras` regex.
Evidence: a real save holding it, with the fix loaded in game. Tattoo and scars numbers never seen are kept already
(D2 (a), 29 Nov 2026).

## A new refusal

A check on the save goes into `fixer.read_save` (the container), `fixer._load` (the folder and metadata) or
`fixer.diagnose` (the torso groups), raising `Refused` with a message that says why in a player's words. Write its test
first, in `tests/test_fixer.py`, building the save with `tests/synth.py`: real saves are never committed.

## Checks

```
uv run pytest
uv run ruff check
uv run ruff format --check
```
