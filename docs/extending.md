# Extending the fixer

What the tool knows lives in two places. [`src/cp2077_save_fixer/known.py`](../src/cp2077_save_fixer/known.py) holds the game
versions whose saves it reads (`GAMES`) and the bodies whose torso entries it recognises (`BODIES`). The faults it finds and
fixes are one module each in [`src/cp2077_save_fixer/faults/`](../src/cp2077_save_fixer/faults/), listed once in its
`__init__.py` (`FAULTS`). The rest of the code reads those lists when it runs and never names a version, a body, a hash or a
fault. `tests/test_known.py` holds every game version and body to the same rules, and declares one of each of its own that
work end to end without touching `known.py`; `tests/test_faults.py` does the same for faults (a contract test over every
listed fault, and a fault declared in the test file alone).

Easy to extend does not mean easy to widen what gets written into strangers' saves. Each recipe below says what evidence
an entry needs **before** it ships: a save of that kind measured, and a fixed one loaded in game.

## A save a player sent

New save breaks are found from players' reports: GitHub issues opened with the `broken save` form, and the Nexus page's
Bugs tab. The tool asks for them in its own output, and the README, the Nexus page and the release readme ask too.
GitHub issues arrive as notifications. Nexus itself sends none: no notification email, and no API route to a mod's bug
reports or to the account's site notifications (checked 11 Dec 2026). A browser extension on the maintainer's machine reads the
Posts and Bugs tabs while the browser is open and passes new items on (first delivery 16 Dec 2026, comments only so far).
A reported save is fixed by making its fix part of the tool, never by editing that one save:

1. Read it from a scratch copy, read only: `cp2077-save-fixer check <copy>` gives the tool's view; the customization
   node's sections and entries say what differs from a known shape.
2. Name what differs: a game version, a body, an FPP_Body option, or a broken shape the rules do not know.
3. Look for a fix that already exists, on Nexus itself: its public API's mod search needs no key and sorts by newest
   (`POST https://api.nexusmods.com/v3/mods/search`, body
   `{"query": "torso", "filters": {"games": ["cyberpunk2077"]}, "sort": {"field": "new"}}`; it matches words of mod
   names, so try the symptom's words one at a time, and `save`). `GET /v3/games/cyberpunk2077/mods/<id>` returns a
   mod's description, also without a key. A web search engine is not enough: Nexus pages refuse automated fetches,
   and search results for a symptom put older pages first. On 30 Nov 2026 the single word `torso` returned 36271
   first. Another author's fix for the torso fault
   (Nexus 36271) was published a month before this tool and was not found until after the release
   (`docs/research/save-break-search-2026-11-30/README.md`). Record what was found in `docs/research/`, with what it
   says causes the fault (D24 (a), 30 Nov 2026).
4. Write the failing test first, building a synthetic save of that shape with `tests/synth.py`. The player's save is
   never committed.
5. Make it pass with an entry in `known.py` (the recipes below), a rule in the fault it belongs to
   (`faults/torso.py`'s `diagnose`, say), or, for a different kind of break, a new fault (below).
6. Fix the player's save with the new build, ask them to load it, and record the shape in `docs/findings.md` once it
   loads with the fault gone.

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
takes the unknown versions from the list. The line was removed again then (D12 (a), 30 Nov 2026), and put back on 2 Dec 2026
(D55 (a)) with a `refuse` entry: a game can list faults it is not known for (`Game.refuse`, fault name to reason), and
`fixer.diagnose_all` gives just those the verdict `not checked`, per fault, for its saves (2 Dec 2026, D57 (a): the fault
does not cover the save, which is not the same as a save it cannot read). 2.31 leaves the torso fault not checked that way
and runs the others. A new version whose container reads but whose faults are only partly measured is added the same way.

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

An option seen only in a healthy save goes into `healthy_extras` instead: the save is then called healthy when its whole
first-person torso is there, and a broken save holding the option is still refused until one is measured.

## A new fault

A fault is a different kind of break (the invisible torso, the modded tag), not a new shape of one that exists. It is **one
new module and one entry in the list**:

1. `src/cp2077_save_fixer/faults/<name>.py` declares a `Fault` (`faults/base.py`): `name` (short, unique), `title` (as a player
   reads it in the output), `blurb` (for the tool's introduction), `after_fix` (what to look for in game), `diagnose`, `fix`
   and `meta_keys`. `diagnose(save, metadata)` returns a `Verdict` with a state of `healthy`, `broken` (fixable), `refused`
   (the fault covers the save but meets a shape it does not know), `not checked` (the fault does not cover this save: a body or
   game version it is not known for) or `not applicable`, the last three with the reason in a player's words; it never raises, and a
   shape-specific refusal is a `refused` verdict, so it refuses only this fault. A save's overall state is `broken` if any fault
   is broken, else `refused` if any is refused, else `healthy` if at least one fault found it healthy (a fault not checked or
   not applicable does not count against it; the summary names it, "healthy (first-person torso not checked)"), else
   `not checked`. `fix` treats not checked like healthy for that fault: nothing to fix there. `fix(save, metadata, verdict)` returns an `Edit`: new bytes for
   whole nodes by node index, new values for metadata keys, and the line the tool prints. `meta_keys` lists the metadata keys
   the fix may change; a fix touching another is refused before anything is written.
2. `src/cp2077_save_fixer/faults/__init__.py`: the import, and the module's fault in `FAULTS`.
3. Its tests, a new file such as `tests/test_<name>.py`: build the saves with `tests/synth.py` (add a node to it only if the
   fault needs one), write them first and show them failing.

Nothing else. The check, the fix, the guided list, the save report and the command line's text all loop over `FAULTS`; the
written save is verified against the original node by node and key by key from the `Edit`s, whatever the fault. A trial
third fault was added this way on 1 Dec 2026 (one module, its import and list line): the only existing tests that failed were
four that had hard-coded the list of faults, and they were fixed to ask the list.

Evidence before it ships, as for every recipe here: a save of that kind measured, and a fixed one loaded in game. Then update
`README.md`, `docs/nexus-page.md` and `docs/release-readme.txt` (which name the faults by hand), and `docs/credits.md` for whoever
found the fault or its fix first.

## A new refusal

A check on the save goes into `fixer.parse_container` (the container), `fixer._load` (the folder and metadata) or, for one
fault, that fault's `diagnose` (the torso groups, the modded tag's node), raising `Refused` with a message that says why in a
player's words. A refusal that belongs to one fault refuses only that fault. Write its test
first, in `tests/test_fixer.py`, building the save with `tests/synth.py`: real saves are never committed.

## Checks

```
uv run pytest
uv run ruff check
uv run ruff format --check
```

Run `scripts/install-hooks.sh` once per clone: it makes `.git/hooks/pre-push` run `scripts/check.sh` (ruff and pytest). An existing
pre-push hook is kept as `pre-push.gate` and still runs first, with the same arguments and stdin; a refusal from either stops
the push. Worktrees share the clone's hooks folder, so one install covers them.

Where a secret-scan kit is configured (`git config hooks.secretScanDir`), the script installs that kit's current gate as the
hook instead, with no copy beside it, and the gate runs `scripts/check.sh` through `git config hooks.extraprepush`.

Two checks also run outside the clone, and report rather than stop anything. Every push to Gitea runs `scripts/check.sh` on a
shared runner (`.gitea/workflows/checks.yml`; GitHub ignores that folder). A weekly job seeds faults with cosmic-ray and reports
each one no test caught: in `node_diff.py` and `known.py` whole (`mutation.toml`), and in the rest of the package on the lines
changed since its last run (`mutation-changed.toml`). A surviving fault gets a test that catches it, or is named as equivalent.

### What the read-back checks prove

`fixer.verify_folders(source, fixed)` (also `python scripts/verify_pair.py <source> <fixed>`) re-reads a fixed folder from disk
with the tool's own reader. It checks that sav.dat parses, that the node count, names and tree equal the source's, that every
node but the edited ones is byte-identical after decompression, and that the metadata's `fileSize` is the size of sav.dat on
disk and its `name` and `isModded` are the intended ones. `fix_folder` runs it on its staged output and removes the output and
raises `Refused` when it fails. `tests/test_round_trip.py` sweeps the same properties over synthetic saves (rebuild with no
change, one-node edits, every combination of the three faults).

These checks prove that the tool's writer agrees with its own reader. They cannot prove that the game accepts the save: the
0.3.0 output passed the equivalent checks and still crashed in game (docs/findings.md).
