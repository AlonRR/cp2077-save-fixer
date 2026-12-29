# Findings

What this tool's rules rest on, each with how it was measured. Saves read for these were read only; none is in this repo.

## The container (game 2.5, measured 28 Nov 2026)

- `sav.dat` starts `VASC`, then uint32 save version (277 for game 2.5; 269 for 2.31), uint32 game version (2500), 13 bytes that
  vary per save, then `FZLC` at offset 25, a uint32 chunk count and per chunk (file offset, compressed size including the 8-byte
  header, decompressed size).
- Every chunk is 0x40000 bytes decompressed except the last; the chunks are contiguous (each starts where the one before ends), the
  first at file offset 6177 on every save seen, and the last ends exactly where the `EDON` node table starts.
- The file ends with the node table's offset and `ENOD`. The node table re-creates byte for byte from its parsed nodes.
- On 75 local saves (39 of version 277, 36 of 269) a rebuild with nothing changed gave identical data and node table.

## Node names (measured 30 Nov 2026)

Named by parents and name, with the `#k` sibling index dropped (`node_diff`), the 29 healthy game 2.5 saves (version 277)
read here hold 137 distinct node names, 133 of them in every save; a save has 181 to 451 nodes in all, the difference
being repeated nodes such as inventory items. 5 healthy 2.31 saves hold 135; 2.5 adds `PhotoMode_BugFixing` and
`PhotoMode_PresetsBugFixing`. No node name separates the 16 broken saves from the healthy ones: the torso fault is
inside a node every save has. So a map of names and sizes says how a save is laid out, not where a fault is. All these
saves come from one modded install.

Three clean, unmodded saves of a female Streetkid V made by another player on 2.5 (Nexus 38517, downloaded 30 Nov 2026
on the user's A35, kept outside the repo) hold the same 137 node names as three modded saves here: whatever the mods
of this install store in a save, they store inside nodes the game itself writes. The tool calls all three healthy.
Their metadata says `isModded` false; the modded saves here say true.

## The torso groups (`CharacetrCustomization_Appearances`, third list of sections)

| Save | `FPP_Body` options | Seen |
|---|---|---|
| healthy female | `fpp_body_color`, `fpp_body_color_censored`, then optional `body_tattoo_NN`, `body_scars_NN`, then `underpants` | 28 local saves (24 of version 277); most were patched by the earlier script or written by the game after loading a patched save; the ones the game wrote untouched are `01_ca_pale` with no tattoo or scars |
| healthy female, with a body option | `fpp_body_color`, `fpp_body_color_censored`, `fpp_nipples_03`, `underpants`; `TPP_Body` holds `nipples_03` in the same place | 1 (a player's, GitHub issue 1, read 20 Dec 2026) |
| broken female, shape 1 | `underpants` | 1 |
| broken female, shape 2 | `body_scars_02`, `underpants` | 3 |
| broken female, shape 3 | a copy of `TPP_Body`: `body_color`, `body_color_censored`, `body_tattoo_06`, `body_scars_02`, `underpants` | 12 |
| broken female, shape 4 | `fpp_nipples_02`, `underpants`; `TPP_Body` holds its torso pair, `nipples_02`, `body_tattoo_06`, `underpants` | 2 (one player's, GitHub issue 3, read 29 Dec 2026); a fixed copy of one played 665 s with no crash and shows its torso (29 Dec 2026, below) |
| healthy male | a copy of `TPP_Body`: `body_color`, `body_color_censored`, `body_scars_01`, `underpants` | 47 |

- **A healthy male V looks like broken female shape 3.** Its `FPP_Body` holds `body_color` (`t0_000_pma_base__<tone>`, hash
  c09462753272511b) and `body_color_censored` (`t0_000_pma_fpp__<tone>`, hash fa87785195e2e894, the hash the female
  `fpp_body_color_censored` entry has). So the entry hash does not follow the option name alone, and a fixer that replaced
  `body_color` entries in `FPP_Body` would damage every healthy male save. Male saves are refused (by entry names and by the
  metadata's `bodyGender`) until a broken male save is seen.
- The female first-person pair is `t0_000_pwa_fpp__<tone>` with hashes cf10e7ea3b92f2b8 and fa87785195e2e894, flags
  `0100000001000000` and `0100000000000000`, the same in the three skin tones seen (`01_ca_pale`, `01_ca_pale_00_warm_ivory`,
  `04_ca_almond_00_umber`). Only `01_ca_pale` was seen in a save the game wrote untouched; the other two rest on patched saves that
  loaded with the torso back.
- `fpp_nipples_03` is `female_i0_002_fpp__nipple__<tone>`, hash 745895ecd3d7e6c6, beside TPP_Body's `nipples_03`
  (`female_i0_002_base__nipple__<tone>`, hash f9195a5cf3852c4b). So the first-person form has its own name, and a broken save may
  hold the third-person one instead. None was seen, so the option is accepted only beside a whole first-person pair
  (`healthy_extras`) and refused otherwise.
- `fpp_nipples_02` is `female_i0_001_fpp__nipple__<tone>`, the same hash and flags, beside TPP_Body's `nipples_02`. Two
  broken saves held it in its first-person form with the torso pair gone, so it is kept like a tattoo (`extras`).
- Adding the pair beside a third-person torso (both in `FPP_Body`) gave a save that crashed the game on load
  (`Cyberpunk2077.exe+0x328c1c`): the fix replaces the third-person entries, and that doubled shape is refused.

## The fix compared with the earlier script

The 16 broken originals from the first playthrough were fixed by this tool (read only, output to a scratch folder) and compared
with the copies the earlier in-place script made: all 16 `sav.dat` files are byte-identical (28 Nov 2026). Both use the same
restore and rebuild code, so this shows the hardening changed no output byte; it is not independent proof. The independent
evidence is in game: the patched saves of shapes 1 and 3 loaded with the torso back, and on 29 Nov 2026 a shape 2 original
(scars and underpants) fixed by the release exe into a new manual save loaded with the torso back too (T4). All three known
broken shapes have now been seen working after the fix.

Since 30 Nov 2026 the rebuild keeps the bytes between the chunk table and the first chunk as the game wrote them; before, it
zeroed them. 5 of the 16 originals hold 15 to 223 stale nonzero bytes there, apparently rows of an earlier, longer table, which
the game ignores. So those 5 now fix to their source's header, and the other 11, AutoSave-9 among them (the T4 save),
fix to the same bytes as before.

## Adversarial run (30 Nov 2026)

Three agents changed scratch copies of the originals the way mods and save tools change saves, rewriting them the way the game
writes a save rather than flipping bytes, and ran the tool on each copy: 56 body-group cases, 101 node-rewrite and
metadata cases, and 90 container and folder cases (247; counted from the reruns on the fixed code). Hardly anything is documented about what mods write into saves, so almost
every case is inferred.

What they found, and what changed (each with a test):
- **A healthy-looking save was healthy by option name alone.** A first-person pair holding the third-person mesh, a mod's
  mesh, an unknown or swapped hash, other flags or another skin tone than TPP_Body was reported "healthy; nothing to fix".
  The pair is now checked against the known one in TPP_Body's tone, and anything else is refused.
- **Tone checks.** TPP_Body's two torso entries must share one appearance, and an empty skin tone is refused. FPP_Body holding
  any option twice is refused.
- **Crashes instead of refusals:** metadata of the wrong JSON types; a non-ASCII node name; a stale `.<name>.partial`
  staging folder, or a file in its place; a read-only sidecar file, whose read-only bit the copy carried into the staging
  folder, blocking its cleanup; a `--to` under a missing folder; a guided-mode reply like `²`; a save name the console's
  code page cannot print, which failed the run after the save was written.
- **Writes in the wrong place or lost data:** `--to` inside the source folder wrote into the source; a folder inside a
  save folder was dropped from the fixed copy. Both are refused now.
- **The rebuild:** header padding zeroed (above); a save of a single chunk was re-chunked at its own length instead of the
  game's 0x40000.

No real save changed state with these checks: 16 broken, 29 healthy and 52 refused, the same as before.

Still fixed, though never seen in a real save, by the user's decision (D9 (a) and D10 (a), 30 Nov 2026: "The save-fixer should
fix broken saves"). Each leaves everything but FPP_Body byte-identical:
- the node's other lists reordered, added to or emptied;
- its header fields changed;
- male names left in lists 1 and 2;
- the node first, last or enclosed by a parent;
- skin-tone names never seen;
- tattoo or scars numbers never seen, or in another order;
- a stale torso left in `character_creation`.

The case scripts ran from a scratch folder on real saves and are not kept; the tests above hold each finding.

## The modded tag (measured and written 1 Dec 2026)

**What the tag is, and what NMST Modded Save Cleaner's source says** (Nexus 36665, MIT; read through the GitHub API, 1 Dec 2026:
`src/Nmst.SaveCleaner.Core/Saves/ModdedFlag.cs`, `SavFile.cs`, `TagCleaner.cs`, `SaveMetadata.cs`, and its README, "How the tag
works"). It is reported there, not measured here:
- The metadata's `isModded`, which the menus read.
- The `ModdingSystem` node of sav.dat: 5 bytes, a u32 (the node's own index) and a u8 flag, 1 = modded. NMST states that the game
  ORs this flag back into `isModded` on every save, so clearing only the metadata does not last. It names the node absent in
  older patches (nothing to clear).
- NMST's clean writes exactly those two: the flag byte to 0 (it recompresses only the chunk holding it and checks the data differs
  in that byte alone) and `isModded` true to false in the metadata text. It reads or writes no other metadata key; in particular
  not `enabledModioInfo`, which another save editor's source clears (`docs/research/save-format-2026-11-30/prior-art.md`, 4.3).

**What this tool does, resting on that:** the same two changes, in `faults/modded_tag.py`: flag byte to 0, `isModded` to false,
whichever of the two is set, and nothing else. The written save is checked node by node (only the `ModdingSystem` node differs)
and its metadata key by key (only `isModded`, `name`, `fileSize`). `enabledModioInfo` is left alone: NMST does not touch it,
and it is an empty list in all 47 2.5 saves read here, tagged or not, so there is nothing to clear.

**Measured on the saves here (read only, 1 Dec 2026), 83 saves:**

| Game | Saves | `ModdingSystem` node | flag | `isModded` | `enabledModioInfo` |
|---|---|---|---|---|---|
| 2.5 (277), tagged | 44 | one, 5 bytes, no children | 1 | true | `[]` |
| 2.5 (277), clean (Nexus 38517) | 3 | one, 5 bytes | 0 | false | `[]` |
| 2.31 (269), tagged | 19 | one, 5 bytes | 1 | true | absent |
| 2.31 (269), clean | 10 | one, 5 bytes | 0 | false | absent |
| 2.31 (269), flag set, metadata not | 7 | one, 5 bytes | 1 | false | absent |

- Every save has the node, 5 bytes, as NMST says. On every 2.5 save the flag and `isModded` agree.
- **7 saves of 2.31 hold the flag at 1 with `isModded` false.** If the game ORed the flag into `isModded` at every save, these
  could not exist; so the "ORs it back" statement is NMST's report for 2.5 and is not confirmed here. (The older
  measurement, `docs/research/save-format-2026-11-30/local-saves.md` Q2, found no sticky flag in 2.5 and the tag following the
  mod classes in ScriptableSystemsContainer in 2.31.) The tool treats the flag and `isModded` as two independent tags and clears
  whichever is set, so it does not depend on the statement. Since 2 Dec 2026 the tool reads 2.31 saves for this fault too
  ("Game 2.31 saves", below).
- **The tag comes back** if the game saves again with mods still installed: NMST reports it for 2.5 (its companion plugin exists to
  stop new saves being tagged), and the 2.31 saves here follow the mod classes. The fix line says so.

**Applied to real saves** (read only; fixed copies written into a scratch folder with `--to`, never the saves folder): the game's
folder holds 80 saves; 44 are 2.5 and tagged, and each fixed to a copy that differs from its original in the `ModdingSystem` node
(flag 1 to 0) and in `isModded` (true to false) alone (no other node, no other metadata key but `fileSize`, which moves when the
data recompresses, and `name`). 28 of the 44 then check as healthy; 16 are a male V's, whose torso fault the tool refuses, and
their torso groups are byte for byte as before. The 17 originals of the first playthrough (all tagged; 16 torso-broken, 1 torso-
healthy) fix, with the torso fault alone, to the same `sav.dat` bytes as the version before the registry (16 of 16 torso-broken;
the 17th has no torso fault), and, with both faults, to a save differing from that one in the `ModdingSystem` node only.

**The report's "Mod classes" line** (the namespaces of dotted class names in ScriptableSystemsContainer), run on the same 83 saves:
0 exceptions; the list is non-empty on 63 of 63 saves with `isModded` true and "none" on 20 of 20 with it false, as
`local-saves.md` found with its own pattern; the longest report link is 1580 characters (the limit is 7000) with 18 namespaces
at most. A first pattern without the boundary rules matched a chance "t.T" in 18 of the untagged saves; the node holds about
240 kB of binary, so a name must be a whole printable run between two other bytes, with a first part of 3 characters or more.

**Not tested in game:** that the game loads a save with the flag and `isModded` cleared and shows no modded icon; that it does
not tag it again on its next save without mods. Both are to be checked before a release carries this fault. For the first,
two cleared copies were written into the game's saves folder on 1 Dec 2026 (A45): ManualSave-48 (female, from
ManualSave-47) and ManualSave-49 (male, from AutoSave-4); each differs from its original in the `ModdingSystem` node and in
`isModded`, `name` and `fileSize` only. The port session loaded both with its mods on and saved once from each (T46,
1 Dec 2026): both loaded, and both new saves are tagged again (`isModded` true, flag 1), as NMST reports for 2.5 and as the
fix's output warns. The load menu (T47, 2 Dec 2026, screenshots by the port session): ManualSave-48, ManualSave-49 and the
tool's fix of N2 show no modded icon; ManualSave-47, AutoSave-2 and AutoSave-4, still tagged, show it. Still open: a save
made from a cleared copy with no mods installed.

## The weather from a removed mod (measured and written 2 Dec 2026)

**The fault.** `WorldStateSystem/WeatherWorldState` holds a u32 at byte 53, the current state's index into the base game's
weather list (15 states, 0 = `24h_weather_sunny`; `docs/research/save-format-2026-11-30/weather-node.md`, `weather-states.md`).
A save made in Nova City 2's own weather held 44 there and crashed on load once the mod was removed; the same save with only
that u32 set to 0 loaded, sunny, and saved again normally (`docs/research/controlled-tests.md`, Test 3). A save made with the
mod but in a base state (index 0) loaded fine without it. Over 100 saves read, the index never exceeds 13 except that one.
The module `faults/weather.py` calls a save broken when the index is 15 or more and the node parses, and its fix sets that u32
to 0 and nothing else; it refuses (this fault only) a save with no such node, several, one with children, or one that does
not parse. The list was read from game 2.5's files, and it judges 2.31 saves too (the game that loads a 2.31 save today is 2.5);
2.31 saves read here never exceeded 8, and the list's version history is in `weather-states.md`.

**Check over every save at hand (read only, 2 Dec 2026, the tool's own `check`):**
- the game's saves folder, 82 saves: weather healthy 46; the other 36 were refused whole by the tool's save-version gate (save
  version 269, game 2.31) before any fault ran, so they had no weather verdict from the tool; since 2 Dec 2026 they have one
  ("Game 2.31 saves", below);
- the port session's controlled tests, 21 saves: weather healthy 20, broken 1 (N2, state 44, as expected).

**N2 fixed with the tool compared with `N2w`** (the copy that loaded in game, made with only the weather edit). Compared node by
node after decompressing, `cp2077-save-fixer fix N2` against `N2w`: of 407 nodes, only `ModdingSystem` differs (N2w keeps the
flag at 1, the tool also cleared N2's modded tag, as N2 is tagged modded). `WorldStateSystem/WeatherWorldState` (143 bytes) is
byte for byte the same as `N2w`'s, and differs from N2's in byte 53 to 56 alone; `WorldStateSystem`, which encloses it, is the
same too.

**Loaded in game (2 Dec 2026, by the port session):** the tool's own fix of N2 (weather 44 -> 0 and the modded tag cleared),
with Nova City 2 removed: it loaded, the game reported `24h_weather_sunny`, it saved again, and its load-menu entry shows
no modded icon. **Not tested:** a save from another weather mod.

## Game 2.31 saves (save version 269)

Measured 2 Dec 2026 on the 36 real saves of save version 269 in the game's saves folder (read only), against the 47 of 277 there.
The tool refused all 36 whole before any fault ran, because its container gate knew only 277. With a scratch copy of the game
list holding 269, every one of the 36 passed `parse_container` (header, chunk table, 4ZLX chunks, node table re-created byte for
byte, every node inside the data). What differs from 277, field by field:

| Part | 2.31 (269) | 2.5 (277) |
|---|---|---|
| `sav.dat` start | `VASC`, save version 269, game version 2310 | `VASC`, 277, 2500 |
| bytes 12 to 24 | 13 bytes, different in every save | the same |
| chunk table | `FZLC` at byte 25, first chunk at 6177, chunks of 262144 bytes, each `4ZLX` | the same |
| end | node table, offset, `ENOD` | the same |
| nodes | 162 to 1153 per save, 134 distinct names; adds `StreamingPrefetchParamsNew` | 181 to 1217, 135 names; adds `PhotoMode_BugFixing`, `PhotoMode_PresetsBugFixing` |
| metadata keys | the 2.5 keys without `enabledModioInfo` | has `enabledModioInfo` |
| `ModdingSystem` | one node, 5 bytes, flag 0 or 1 (36 of 36) | the same |
| `WorldStateSystem/WeatherWorldState` | one node, no children, parses, state index at byte 53 (36 of 36; seen 0, 1, 2, 4, 6, 7, 8) | the same |

So the container and the two nodes the modded tag and the weather read are the same in 2.31, and the one change to the tool is the
entry `Game(269, "2.31")` in `known.py` (the trial of 30 Nov 2026 found the same). Three of the 36 were refused whole
at the time, for a metadata `fileSize` that does not match their `sav.dat` (renamed copies, 81 KB to 87 KB smaller than the
size they claim). They are edited copies and are read now, with a note (see "Saves edited outside the game").

- **The modded tag** reads the same. Of all 36 (the three refused ones parse too), 19 hold flag 1 and `isModded` true, 7 flag 1
  and `isModded` false, 10 neither, as the table under "The modded tag" above says. The 7 count as tagged ("flag or
  `isModded`"). Of the 33 the tool reads, 24 are tagged and 9 are not.
- **The weather** is judged by 2.5's list of 15 (the game that loads a 2.31 save today is 2.5): none of the 36 is past it (highest 8).
- **The torso** is refused for 2.31 as that fault alone (`Game.refuse` in `known.py`): it was only measured on 2.5 female
  saves, so the other two faults still run on a 2.31 save. The user's 2.31 saves are 6 healthy female and 30 male (30 Nov 2026),
  none broken.

**Check over the saves folder, before and after (read only, 2 Dec 2026, 83 saves: 36 of 269, 47 of 277):**

| | before | after |
|---|---|---|
| 269, overall | 36 refused whole | 24 broken, 12 refused (9 only because the torso refuses 2.31, 3 the fileSize) |
| 269, modded tag | no verdict | 24 broken, 9 healthy |
| 269, weather | no verdict | 33 healthy |
| 269, torso | no verdict | 33 refused (2.31) |
| 277 | 44 broken, 2 healthy, 1 refused | unchanged |

**Fix round trip of the 24 broken 2.31 saves** (into a temporary folder, not the saves folder): 24 written, 24 read back, each
with the modded tag healthy, weather healthy, torso refused as before; the innermost differing node against the original is
`ModdingSystem` in all 24 (`node_diff --innermost`), and the metadata differs in `fileSize` and `name` in all 24 and in
`isModded` in 17 (the other 7 had it false already). Nothing else. One was loaded in game (2 Dec 2026, by the port
session, in game 2.5): the tool's fix of ManualSave-31 (2.31, tagged) loaded, reported `24h_weather_fog` (state 2, as
the save holds), saved again, and its load-menu entry, marked "Version 2.31", shows no modded icon.

## Saves edited outside the game: a stale `fileSize` (read 2 Dec 2026)

The three saves refused for a `fileSize` mismatch (Corpo-1, corpoConvert-1, NomadAllRomance-1; game 2.31, all three
folders written within the same millisecond each on 2 Mar 2026) are edited copies of ordinary saves, not saves the game
wrote. The user named them with a mod that gives saves better names (Q56, 2 Dec 2026).
- Each one's metadata is its source's, unchanged: `name` still reads ManualSave-4 (Corpo-1) or ManualSave-10 (the other
  two), and `fileSize` is exactly the source's `sav.dat` size (2627175 and 2566432 bytes).
- Against its source, only 3 of about 460 nodes differ: `PersistencySystem2` (about 85 KB smaller), the quest facts
  table and one more (`MovingPlatformSystem` or `ScriptableSystemsContainer`). Corpo-1 adds two quest facts set to 1,
  corpoConvert-1 and NomadAllRomance-1 the same one fact; those two differ from each other in
  `ScriptableSystemsContainer` alone. A save the game writes differs from an earlier one in hundreds of nodes.
- Read without the size check, all three parse, and every fault reads as on its source: Corpo-1 healthy, the other two
  tagged as modded.

So the size mismatch marks a save rewritten by another tool, not a damaged one. Whether the game minds it is not known.

Decided D60 (a), 2 Dec 2026: such a save is no longer refused. When the metadata's `fileSize` is a whole number that
differs from `sav.dat`, the save is read and diagnosed as usual and carries a note, `edited outside the game: its
metadata's fileSize (X) does not match sav.dat (Y bytes)`, shown under its line in `check` and as a `Note` line in `report`.
It is not a verdict state. A `fileSize` that is missing or not a whole number is still refused (an unknown metadata shape),
and the container parser still refuses a damaged `sav.dat`. `fix` of such a save writes a new save whose metadata
`fileSize` is the true size of the new `sav.dat`, and `fix` of one with nothing to fix exits 3 like any healthy save. Read
now, Corpo-1 is healthy (torso not checked) and the other two are broken (tagged as modded). Checked in game (T63, 4 Dec
2026): ManualSave-50, the fix of corpoConvert-1 (modded tag cleared, true `fileSize`), shows no modded icon in the load
menu and loads, but the game crashed after about 20 s of play (game 2.5). The cause is not known. Candidates: the outside
edit itself (`PersistencySystem2` trimmed by about 85 KB), the script mods the source save ran (its "Mod classes":
EquipmentEx, LizziesBDs, VirtualAtelier), or the fix. Loading the unedited source (ManualSave-10) and the unfixed
corpoConvert-1 in the same install tells them apart: both played for a while with no crash (T65, 4 Dec 2026). So the copy
the tool wrote is the one that crashed, and it differs from corpoConvert-1 only in the `ModdingSystem` node (the flag
cleared) and the metadata's `isModded`, `name` and `fileSize` (`node_diff --innermost`). The modded-tag fix is the
suspect, from a single crash. The earlier in-game checks of that fix (ManualSave-48, -49, the fix of ManualSave-31) loaded
each save and saved once; none was played for minutes. To tell a one-off from a fault: ManualSave-50 played again, and
ManualSave-51, the tool's fix of the unedited ManualSave-10 (4 Dec 2026), played for a few minutes.

**T66 (4 Dec 2026): "crash after ~20sec".** The save was ManualSave-51, the fix of the unedited ManualSave-10 (the
user, Q70, 4 Dec 2026: "I only tested 51"). So by hand each fixed copy crashed once at about 20 s (50 in T63, 51 in T66)
and each source played fine (T65). The fix does three things a player cannot see apart: it rebuilds the container (recompressing
it: rebuilt with the `ModdingSystem` node unchanged, ManualSave-10's `sav.dat` goes from 2566432 to 2495359 bytes, so the
earlier weather test N2w, played about 15 s, went through this too), clears the `ModdingSystem` flag, and sets `isModded`
false, besides re-writing the metadata (`name`, `fileSize`, JSON layout). Four saves written from ManualSave-10 on 4 Dec
2026 take them one at a time, each checked with `node_diff` and `check`:
- ManualSave-52: `sav.dat` byte-identical, metadata re-written (`name`, `fileSize`) only.
- ManualSave-53: container rebuilt with no node changed, metadata as for 52.
- ManualSave-54: flag cleared (the rebuilt `sav.dat` of ManualSave-51), `isModded` still true.
- ManualSave-55: `sav.dat` byte-identical, `isModded` false, flag still set.

**Scripted run a155-m51 (4 Dec 2026, the port session's harness, `out/a155-m51/` in the port repo):** ManualSave-51 was
in play about 180 s with `-Wander` and did not crash (no crash report, 85 freeze checks ok). A mod's welcome popup
(Immersive Night City Fixes) stayed open the whole run, which hand play closes. So either 51 does not crash, or the crash
needs what the harness skipped. Next: 51 again with the popup closed, then ManualSave-50 (the save whose crash is certain).
Runs a155b-m51 and a155c-m51 (same evening, `out/a155b-m51/`, `out/a155c-m51/`): 300 s in play each with `-Wander`, no
crash; in run c the first popup was closed about 72 s after the player appeared and the screen stayed clear for at least
60 s while V moved. So under the harness ManualSave-51 does not crash in 3 runs, though it crashed by hand (Q70). The
harness does not yet reproduce what hand play does: its wander teleports V instead of walking with keys, and it loads by
CONTINUE from a fresh start, not from the load menu. Run a156-m50 (same evening, `out/a156-m50/`): ManualSave-50, which
crashed by hand in T63, ran 300 s with wander, both popups closed and about 110 s of clear screen, with no crash. So 0 of
4 scripted runs crashed, against 2 of 2 hand runs; the harness is not yet a stand-in for hand play on this crash.
The hand run of 51 (the user, Q71, 4 Dec 2026): loaded through the main menu's Load Game, then drove straight, and it
crashed. The harness wanders by teleport and never drove, so the next runs drive (held W through key input).

**Scripted run a157c-m51 (5 Dec 2026, the port session's harness, A157 there; `out/a157c-m51/` in the port repo):
ManualSave-51 crashed, reproduced on the third driving run.** Loaded by CONTINUE (not Load Game). V spawns on a
motorbike, in combat (minimap "COMBAT"). W was held 3 s and the bike rolled about 67 m into grass. Health fell from 159
to 128, 34 and 0 over about 20 s (death effect on screen), and the game crashed one second after health reached 0
(report Cyberpunk2077-20261205-110927-87656-19548): `EXCEPTION_ACCESS_VIOLATION`, a DEP violation at `0x100000000`,
Codeware.dll among the stack's modules, no fault module resolved. In run a157b V also lost health on the bike, and
getting off (F) brought a reload of the save with no crash; the four wander runs teleported V away from the attack.
The user confirmed from the run's screenshots (5 Dec 2026, in the port session) that V is on the bike when the save loads
and was killed just before the crash. So the crash comes at V's death in this save, and "about 20 s" is how long the attack takes to kill V. Not yet known:
whether the unfixed ManualSave-10 crashes the same way at death (if it does, the crash is not the fixer's), and which of
52 to 55 crash. Those runs follow in the same harness.
Runs a157c-m52 and a157c-m53 (5 Dec 2026, same harness, `out/a157c-m52/` and `out/a157c-m53/`):
- ManualSave-52 (metadata re-written only): V on the bike, not in combat. W held 3 s rode it into a trailer; no death,
  no crash.
- ManualSave-53 (container rebuilt, no node changed): V on the bike, in combat as in 51. Autodrive (G held 5 s) moved V
  about 29 m; health reached 0 and the normal FLATLINED screen came up, and the game stayed up for the rest of the
  10-minute stay. So the rebuild alone did not crash at death, in one run. Its method differed slightly from 51's (no W
  hold and no V tap before the death).
- ManualSave-10 (unfixed, run a157c-m10): V not in combat and did not die. W hold, V tap, then autodrive went about
  1.5 km in 2 min, and the game stayed up for the full 10 minutes. So the control has no death to compare with.
Whether V is attacked at the spawn differs between runs of saves made from the same source (yes in 51 and 53, no in 52
and 10), so it may be chance rather than the save. Only 51 and 53 have a death so far: 51 crashed, 53 did not. Next in the
port session: 54 and 55, driven by the user's hand on a timer (their call, so not scripted inputs), then 51 again with
53's scripted inputs.
Runs a157c-m54, -m55 and -m51r (5 Dec 2026, all driven by the user's hand, not scripted):
- ManualSave-54: played about 6 min and closed by the user; no crash report, no combat or death reported.
- ManualSave-55: driven for the 3.5-min stay; no crash.
- ManualSave-51 again: driven by hand, not with 53's inputs; the last frame shows V on foot in combat at 190 health.
  Full 3.5-min stay, no crash, but V did not die, so it does not test the death. From this run the game was started
  through Steam instead of its exe.
So by 5 Dec the only scripted crash is 51's first run, 1 s after V's death; 53 died without a crash. Whether 51 crashes
at every death, and whether an unfixed save crashes at death, are not yet measured. Next (the user, D72, 5 Dec 2026):
the user gets V killed by hand the same way each time, while the harness loads the save and closes the game on a timer;
ManualSave-51 three times, then 53, then the unfixed 10.
Whether V died before the two hand crashes of 4 Dec (Q73, 5 Dec 2026) is not known; the user does not remember, and
the port session holds no health or screenshot for those times. Its crash reports (Cyberpunk2077-20261204-172917-132532-120632
and -20261204-181410-93448-69040) are both DEP violations at `0x0`, not at `0x100000000` as in a157c-m51. Its position
log shows V just moving off the 51/52 spawn in the last 2 s before the first, and driving at about 80 km/h before the
second.

**Death runs (D72, the port session's A164, 5 Dec 2026, `out/a164-*/` in the port repo):** the user got V killed by
hand; the game was started through Steam and closed on a timer. The time is the first FLATLINED frame; "up" is how long
the game kept running after it.
- ManualSave-51, three runs: up 108 s, 37 s and 52 s; no crash.
- ManualSave-53: up 51 s; no crash.
- ManualSave-10 (unfixed): up 50 s; no crash.
No new crash report since a157c-m51's. So V's death is not a sure trigger: 6 deaths without a crash (with 53's earlier),
against one crash at a death (a157c-m51, the game started from its exe, not through Steam). The crash is now rare under
the harness. Tally on 5 Dec 2026: fixed saves crashed 3 times (50 and 51 by hand on 4 Dec, 51 scripted once); the
unfixed sources have not crashed, but in fewer runs. These counts are too small to tell a fault of the fix from a crash
that comes and goes in the modded game.
Testing stopped there (the user, 5 Dec 2026: "i think weve tested enuph"). The cause is not found. How the game was
started on 4 Dec (Steam or exe) was not asked further.

## Fixed saves played for 0.4.0 (20 Dec 2026)

Four copies written by the tool at commit 67f4817, at least one per fault, run by the port session's harness (`out/fixer040-*/` in
the port repo) on game 2.51 with the full mod set. Five launches, no crash and no new crash report. Each run checked that
the save it loaded had the copy's play time, and the four `sav.dat` files were unchanged afterwards.
- **Torso** (ManualSave-91, run fixer040-91): 663 s, V alive, 238 m on foot in the opening mission, nothing driven. The
  verdict file says `exited` because the game was closed once the ten minutes were done.
- **Weather** (ManualSave-93, run fixer040-93): 662 s, V alive, 55 m on foot, indoors, so no outdoor weather was seen.
- **Modded tag** (ManualSave-92, runs fixer040-92 and -92b): no unbroken ten minutes. V was alive about 5 minutes over two
  goes in the first launch; in the second about 2 minutes, then 518 s after a reload, 288 m on the motorcycle. V died four
  times: three within about 10 m of hostile people and a burning car down the road from where the save starts, one in a
  crash at speed. The game stayed up after each death.

- **Modded tag, a second save** (ManualSave-94, the fix of a game 2.5 save, run fixer040-94; D90 (a), 20 Dec 2026): 661 s
  unbroken, V alive, 192 m on foot in V's building, no crash and no new crash report. Chosen because it starts in a quiet
  place. This is the row that passes the gate for the modded tag.

What this does not show: that the crash of 4 and 5 Dec is gone because of the tool (the game went from 2.5 to 2.51 and many
mods changed since, and the unfixed save was not run beside it), or how the body, the load-menu tag and the weather look,
which nobody inspected.

## The fpp_nipples_02 torso fix played (29 Dec 2026)

ManualSave-90, the copy the tool at commit f408b4c wrote from one of the two saves in GitHub issue 3 (broken female, shape 4),
run by the port session's harness (`out/fixer-issue3-90/` in the port repo) on game 2.51 with the full mod set.
- It loaded with no error, and the play time in the save list matched the copy's. Then 665 s in play, V alive, 74 m on
  foot; the car was called but never entered. No crash and no new crash report.
- The torso was not in view in that run: V was crouching with a pistol out.
- **The torso is back** (A103, 29 Dec 2026; runs fixer-torso-90 and fixer-torso-89, one short launch each, no crash). The
  fixed copy and the unfixed save were loaded in turn and pictured from the same spot, V standing, weapon away, looking
  straight down, in the same open jacket. The fixed one shows chest and belly in the jacket's opening; the unfixed one
  shows only the dark inside of the jacket.
- Not shown: the body from outside, or a game without mods.

## Fixed saves played for 0.4.1 (29 Dec 2026)

- **Torso, counted run** (D105 (a), the user, 29 Dec 2026): fixer-issue3-90 above. The copy played was written at f408b4c. The
  0.4.1 exe, given the same source save, wrote `sav.dat`, metadata and screenshot byte for byte the same (`sav.dat` SHA-256
  starts c8264a9adb08), so the run is counted for 0.4.1.
- **Torso, the player's second save** (ManualSave-91, written by the 0.4.1 exe, run fixer041-91): no crash and no new crash
  report, and the torso is there looking down, V standing. Not a passing run: the save starts in a parked car, the script
  drove it into a bin, and V died in a fight after about 4 minutes. After a reload V stayed alive, but windows held the
  game for part of the time, so ten unbroken minutes are not shown.
- **Weather** (ManualSave-93, the fix of the Nova City 2 save, run fixer041-93): 664 s, V alive, 174 m on foot indoors, so no
  outdoor weather was seen. The tool cleared the modded tag in the same copy.
- **Modded tag** (ManualSave-92, the fix of a game 2.31 save of a male V, run fixer041-92): V alive, 118 m on foot in V's
  building. A window opened over the game and the game clock stopped for about 70 s of it, so of 662 s about 585 s were
  played: just short of the 600 s. The tag's counted run is fixer041-93, whose copy had its tag cleared too (D106 (a), the
  user, 29 Dec 2026); a crash there could not have been pinned on one of the two fixes, but there was none.
- Neither run crashed, left a new crash report, drove, fought or saved the game.
- **Check play time on the game clock, not the wall clock.** It runs 8 game minutes to 1 real one (87 game minutes in 653 s in
  fixer041-93), so two pictures with their times show whether a run was paused.

## Not known yet

Leads for other faults, from the web search of 30 Nov 2026, are in `docs/research/save-break-search-2026-11-30/README.md`.
It also records another author's fix for the torso fault (Nexus 36271), which gives a second route to it: a character
created before 2.5. The broken saves here are of a V created on 2.5 after its body mod was removed (`initialBuildID`).

- A broken male save; other body mods than the one this was found with; the torso fault on game 2.31 (refused until one is seen);
  game versions other than 2.5 and 2.31; a weather fix of a 2.31 save loaded in game (no 2.31 save with a mod's weather seen).
- Whether the game minds a mismatched metadata `fileSize` in a save it loads as is: a fixed copy, which records the true
  size, loads (above); the edited saves themselves were not loaded here. Three seen, all edited copies of the user's own
  saves.
