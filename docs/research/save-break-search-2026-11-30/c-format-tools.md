# Report C: how saves are built, from the tools that parse and edit them

Date of search: 30 Nov 2026. About 22 page reads, 6 searches. Result: the editor trackers hold few real "mod left this broken" faults; most reports are editor parse failures, not save faults. Four entries below, three of them weak.

## 1. Approach
Searched web for CyberCAT / CyberCAT-SimpleGUI, PixelRick CyberpunkSaveEditor, WolvenKit save docs, the RED Modding wiki (save format, CyberCAT, troubleshooting). Read the CyberCAT-SimpleGUI README and issue lists (open, closed page 1 of 4), and issues #103, #123, #125, #126, #131, #132, #136, #141, #144, #149, #152. Closed issues pages 2-4 not read. No Python or Rust sav.dat parser found; only C# (CyberCAT, NuGet cybercat.core) and C++ (PixelRick).

## 2. Faults found

### F1. Save holds data of a mod that is gone: "modded save" will not load (NG+ Native, weather mods, Immersive Rippers)
- Symptom: save crashes or will not load without the mod; stuck on a custom weather state.
- Mods: New Game Plus - Native; Nova City 2 and Enhanced Weather (custom weather states); Immersive Rippers.
- Game version: not stated.
- Persists after removal: YES by definition (it is the removal that breaks it). Stated by the wiki.
- What in the save: not stated. Inferred: weather state in a scriptable-system node or PersistencySystem entry that names a state absent from TweakDB; NG+ and Rippers likely scriptable-system data or persistent entities.
- Fix: reinstall the mod, reset weather to vanilla and save, then remove. Rippers: save 100 m+ from any Ripperdoc, then delete `ImmersiveRippers.archive`. Wiki says the Save Editor is unsupported and editing quest flags can break the game.
- How common: documented in two guides (wiki, crashmods), no dated user reports seen.
- Public save offered: none seen.
- Sources: https://wiki.redmodding.org/cyberpunk-2077-modding/for-mod-users/user-guide-troubleshooting ; https://crashmods.com/guides/removing-mods-cyberpunk-2077-save/ (both read 30 Nov 2026).
- Fixable on the file: maybe, for weather (reset the state) if the node is located; unsure. Needs example saves.

### F2. Unknown stat type from a mod blocks the editor ("Weapon Conditioning")
- Symptom: editor error `CEnum "gamedataStatType.WeaponConditioning_Durability" could not be found!` when loading.
- Mod: Weapon Conditioning (Tier System Overhaul). Reported 10 Apr 2024, closed 6 Jan 2025 as completed. Game version not stated.
- Persists after removal: unknown. Inferred: the stat modifier records in the StatsSystem / item data keep the modded stat enum name or hash. The game itself loaded the save; only the editor failed.
- Stated fix: none on the page. PR #152 (CyberCAT 0.30.1) now preserves unknown stat type hashes and enum values instead of failing.
- Sources: https://github.com/Deweh/CyberCAT-SimpleGUI/issues/126 ; https://github.com/Deweh/CyberCAT-SimpleGUI/issues/152 (read 30 Nov 2026).
- Fixable on the file: unknown. A tool could drop modifiers whose stat type is not in the game's list, but whether the game accepts or ignores them on load is unproven.

### F3. Player entry with script-added fields (redscript `@addField`) and modded lifepath
- Symptom: editor fails to parse; unknown lifepath gives ArgumentOutOfRange. Stated by PR #152 and issue #136 (Fresh Start, Nexus 18223, game 2.21, opened 25 Mar 2025; one reply 3 Dec 2025). Fields added by `@addField` script mods were kept in V's player entry; before the fix the entry stayed unparsed and body gender could not be changed.
- Persists after removal: unknown. Inferred yes: persistent script fields and a non-standard background value stay in the save.
- Fix: build editor from source or use the fork (v0.29/0.30.1), which shows the background as "Modded". Quote: "modded saves get a background value the editor doesn't recognize".
- How common: 1 report (#136) plus the PR. #144 "mods arent loading into the edited save" (Sep 2025) has no text.
- Fixable on the file: not a game fault as far as seen; these are editor limits.
- Sources: https://github.com/Deweh/CyberCAT-SimpleGUI/issues/136 ; /issues/152 (30 Nov 2026).

### F4. Size: saves over about 8 MB corrupt (vanilla 1.0x, not a mod)
- Symptom: save corrupted when it grows past 8 MB (many items and crafting materials), PC, Dec 2020.
- Persists: yes, unrecoverable per GOG. Cause not confirmed. Not a mod fault; recorded as a limit.
- Related: PR #152 notes "Compression handles other chunk table sizes and grows the table when a save outgrows it" (a chunk-directory limit an editor must handle when a save grows).
- Source: https://gameinformer.com/2020/12/21/cyberpunk-2077-players-are-reporting-corrupted-save-files-exceeding-8-mb (30 Nov 2026).
- Fixable on the file: no.

### Not faults, for the record
- CyberCAT-SimpleGUI #123 (Jan 2024), #125 (Apr 2024, "recent updates", strong arm throw), #131 ("game version 1610 is not supported", Feb 2025), #132 (Feb 2025), #140 (2.3 unsupported, Jul 2025): all game-update parse failures, no mod named, no save fault shown. Texts did not state causes.
- Torso invisible, "Fix for the Invisible Body in FPP and Weird Eyes" (Nexus 30874) and "2.5 Invisible Torso Save Fix" (Nexus 36271): appeared in search results (snippet says the older fix broke "after a mirror or ripperdoc visit" and that leftover pre-2.5 body-mod files cause it, and a batch file fixes the newest save folder). Pages returned 403, so unread. The "weird eyes" fault is a possible second appearance fault (unverified).

## 3. Mechanisms learned
- File layout (RED Modding wiki, https://wiki.redmodding.org/cyberpunk-2077-modding/for-mod-creators-theory/files-and-what-they-do/file-formats/save-file-.dat): 25-byte header (CSAV, save version, game version, time, date, archive version); chunk directory `CZLF` with offset, compressed size, decompressed size per chunk; each chunk `CZLF` + size + LZ4 data; node table at the end, starting `NODE`, packed int count (CDPR LEB128 variant: 6 value bits, bit 6 continue), each entry name length, name, next, child, offset, size; file ends `DONE`. Node internals not documented there. Our tool already does this.
- Node names and contents are not listed on that page; I found no public node list. CyberCAT source (not read) is the reference. From editor docs: inventory, stats/modifiers, quest facts (FactsDB, must be sorted by hash per an old editor changelog), perks (2.0 trees), cyberware, vehicles, appearance, fast travel, mod-specific data (README).
- Patch 2.5 introduced an "optimized stats format" (OptimizedStatsHelper): stats slices by kind; kind 1 holds forced modifiers (V's attributes, skills); each kind is its own buffer. Patch 2.0 saves may lack a player modifiers buffer. (PR #152 text.)
- CyberCAT-SimpleGUI support: 2.5 from v0.29.0 (fork, Bernardo/bernardomcma, merged as upstream 0.30.1), 2.0-2.3 from v0.28c, 1.5x from v0.20a. Newer saves open read-only. Wiki page lists 2.1.1 needs 0.27d+, 2.0 needs 0.26+. Wiki states the Save Editor is "no longer supported" (stale vs the fork). Upstream was inactive until the Oct-Nov 2026 hand-over (#149).
- Editing risk stated by wiki: quest facts "brick" saves; appearance editor disabled in older versions; recompressed saves from hex edits may be rejected (2020 draft wiki).
- Game checks mod dependencies in the save: a mod "No Modded Save Warnings" (Nexus 35637) skips these checks (snippet only, page 403). Inferred: a dependency list is stored in the save.
- PixelRick/CyberpunkSaveEditor (C++, MIT): edits scriptable system nodes; docs list no versions; last issue activity seen May 2026 (#61 "Doesn't work"); skin blob copy is "experimental".

## 4. Further search
- Read CyberCAT source (Core/Classes/NodeRepresentations, StatsSystem, FactsDB, CharacterCustomizationAppearances) for the full node list and which have mod-handling code.
- CyberCAT closed issues pages 2-4 (#84, #89, #113-#115, #145 and older) for mod-caused parse faults.
- Nexus mods 36271, 30874, 35637, 8595/8597 (blocked for me): comments for faults and fix details.
- Nexus Bugs tabs for AMM, Codeware, Native Settings, NG+ Native, Fresh Start, Cyberware-EX.
- WolvenKit issues on save reading (search returned nothing under CP77Tools; the main WolvenKit repo not searched).
- Steam discussion threads surfaced in search (steamcommunity 1091500 thread ids 4349990283301471212, 3803903751076308961, 5514142829700522195) for leftover-file and save-editor-fix reports.

## 5. Sites not reached
- https://www.nexusmods.com/cyberpunk2077/mods/30874?tab=posts : HTTP 403
- https://www.nexusmods.com/cyberpunk2077/mods/35637 : HTTP 403
- https://www.nexusmods.com/cyberpunk2077/mods/8597 : HTTP 403
- https://forums.nexusmods.com/topic/13495209-game-wont-load-save-on-current-playthrough/ : HTTP 403
- https://github.com/Deweh/CyberCAT-SimpleGUI/blob/master/CHANGELOG.md : HTTP 503
- https://www.pcgamer.com/cyberpunk-2-0-update-mod-issues-clean-install : loaded, body truncated, no content
- Search tool returned no Reddit or GitLab results; not queried directly.
