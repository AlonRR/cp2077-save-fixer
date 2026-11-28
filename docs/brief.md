# Brief: a Cyberpunk 2077 save fixer

## Goal

Turn the save repair worked out in `cp2077-2.5-port` on 28 Nov 2026 into a standalone tool other players can use: it fixes saves in
which V's torso is invisible after a body-replacer mod (here Gymfiend/VTK) was removed. Approval: the user's D115 (a), 28 Nov 2026,
"a standalone fixer in its own repo and session, released only after you've tried it", on their idea "maybe we can make this a mod.
a save fixer script."

## In scope

- Port `scripts/save-reader.py` and its tests from `cp2077-2.5-port` (Gitea `alon/cp2077-2.5-port`, commit a38acb7 or later;
  `tests/test_save_reader.py`) into this repo as the tool's core, with a packaging fit for players (decide: a Python script with a
  `uv`/`pyproject.toml` setup, or a frozen exe; ask the user).
- Make it safe for strangers' saves: it must refuse any shape it does not know, never write in place, and say what it did.
- Test on more saves than the two shapes seen so far (below). Ask the user for saves or test cases; never fetch saves from the web
  without the user's approval of each download.
- A Nexus page text and a README for users, drafted for the user to publish.

## Out of scope

- Publishing anything (Nexus upload, a public GitHub push): that is the user's action.
- An in-game (CET/redscript) version: D115 (b) was not chosen; it may come later.
- The mod collections and the install in `cp2077-2.5-port`: that session owns them.

## Done when

- The tool fixes the known shapes, refuses unknown ones, and has tests (synthetic saves, no real save committed) that failed first.
- The user has run it on a broken save of their own and seen the torso in game.
- A release package and a draft Nexus description exist for the user to publish.

## Constraints

- Repo rules: `CLAUDE.md` here. Publish status `maybe` (`.repo-status`).
- Saves hold personal data: none in git, none on a published page.
- The test-first commit hook should be switched on for this repo (the machine's admin session, as for every repo).

## Facts so far (all measured in `cp2077-2.5-port`, 28 Nov 2026; see its `docs/findings.md`, sections "The invisible torso" onwards)

- **The format** (game 2.5, saveVersion 277): `sav.dat` starts `VASC`; an `FZLC` table lists chunks (file offset, compressed size
  incl. the 8-byte header, decompressed size, 0x40000 except the last); each chunk is `4ZLX` + uint32 size + an LZ4 block; laid end
  to end they form the data, addressed from the first chunk's file offset. The file ends with the node table offset and `ENOD`; the
  table (`EDON`, packed count, per node: packed-length ASCII name, next, child, offset, size as int32) is byte-for-byte re-creatable.
- **The node** `CharacetrCustomization_Appearances` (the game's spelling): a 15-byte header (its node index, flags, a count), then
  three counted lists of sections (packed-ASCII name, int32 n entries of uint64 hash + appearance name + option name + 8 flag bytes,
  then int32 m name pairs with 8 bytes each). The third list holds `FPP_Body`, `TPP_Body`, `character_creation`, ...
- **The fault:** a working female save's `FPP_Body` is `t0_000_pwa_fpp__<tone> | fpp_body_color` (hash cf10e7ea3b92f2b8, flags
  01000000 01000000), `t0_000_pwa_fpp__<tone> | fpp_body_color_censored` (fa87785195e2e894, 01000000 00000000), `female_001 |
  underpants`. Broken saves lack the two first-person entries; some hold the third-person torso (`body_color`,
  `body_color_censored`) in `FPP_Body` instead. Hashes depend on the option, not the tone; the tone is taken from `TPP_Body`.
- **What works:** replace any third-person torso entries in `FPP_Body` with the first-person pair; adding the pair beside them made a
  save that crashed on load (`Cyberpunk2077.exe+0x328c1c`, write at 0x0). Metadata `name` and `fileSize` must match. Seen working in
  game: two shapes (fpp pair + underpants; fpp pair + tattoo + scars + underpants), on 18 saves of one playthrough, female only.
- **Unknown:** male V (`pma`) saves with the same fault; other body mods; whether the two header fields that vary per save (bytes
  13 to 22 of `sav.dat`) ever matter (they were left untouched and the saves loaded).

## Report to

`cp2077-2.5-port`'s session (bus address `<machine>/cp2077-2.5-port`), on the bus as kind `fyi` when the tool is released or if you need its saves.
Your bus address: `<machine>/cp2077-2.5-port.save-fixer` (set by the launcher; `agent-msg-bus whoami` shows it).

Your open list starts empty: list only the IDs you issue.
