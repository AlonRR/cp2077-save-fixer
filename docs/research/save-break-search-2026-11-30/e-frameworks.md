# e-frameworks: how mod frameworks put data into a save, and what stays when the mod goes

Date of research: 2026-11-30. About 30 page reads and searches. Result: the **mechanisms** are well documented; **reported faults tied to them are almost absent** from what I could reach. Most fault entries below are therefore *inferred* and say so.

## 1. Approach
- WebSearch (standard, two extended) on redscript/Codeware/TweakXL/ArchiveXL/EEX/AMM/CET save behaviour, then WebFetch of the RED modding wiki (redscript persistence, scriptables comparison, user troubleshooting), Codeware wiki, Equipment-EX README/wiki/issues, ArchiveXL/Codeware/TweakXL GitHub issue lists filtered on "save".
- Nothing downloaded, nothing posted. Nexus mod pages and Nexus forums return 403 to WebFetch, so mod-page comment threads (the richest source for player reports) were not read. See section 5.

## 2. Faults found

### F1. Persistent data of a removed redscript mod (ScriptableSystem / PersistentState) is dropped at next save
- **Symptom:** none by itself; the mod's state (progress, settings, unlocks) resets. If the mod's data was the only record of something (e.g. NG+ progress), the save can later fail to load or lose it.
- **Mods/tools:** any redscript mod using `persistent` fields (NG+ Native, Immersive Ripperdocs, weather mods are the three the wiki names).
- **Game version:** not stated.
- **Persists after removal?** Data is **erased the next time a save is written without the mod** (stated, redscript persistence page). So the *leftover* does not persist long; the *loss* does.
- **What holds it:** stated: fields of `ScriptableSystem` (per save) and `PersistentState` (per entity, e.g. `ScriptedPuppetPS` via `@addField`). Which `sav.dat` node: not stated by any source I read. Inferred: the scriptable-systems container node and the persistency node.
- **Fix:** none; load an older save (stated).
- **How common:** documentation, not reports. 1 doc page (redscript wiki, read 2026-11-30).
- **Public save offered:** none.
- **Sources:** https://wiki.redmodding.org/redscript/references-and-examples/common-patterns/persistence ; https://wiki.redmodding.org/redscript/references-and-examples/codeware-callbacks/scriptables-comparison
- **Fixable on the file?** Nothing to repair; the game cleans itself. Low value for a fixer.

### F2. Saves that cannot load without the mod (data the game cannot drop)
- **Symptom:** save crashes or will not load after mod removal; "your save is fine, reinstall the mod".
- **Mods:** New Game Plus - Native (Nexus page: "hard requirement", will not be lifted); weather mods (Nova City 2, Enhanced Weather: save made during a custom weather state); Immersive Ripperdocs (stated: save >100 m from a ripperdoc before uninstall).
- **Persists after removal?** Yes (stated by wiki; users on a Nexus/Steam thread report the same for NG+).
- **What holds it:** stated only loosely ("some mods store data in save files"). Inferred: weather state as a reference to a weather record/ID the mod added; NG+ as a validation marker; ripperdocs as entities/world-state the mod added.
- **Fix:** reinstall mod, reset weather to a vanilla state first, or load older save. Wiki also notes Mod Remover as last resort.
- **How common:** one wiki page naming 3 mods; NG+ Steam/Nexus anecdotes (dates not captured).
- **Sources:** https://wiki.redmodding.org/cyberpunk-2077-modding/for-mod-users/user-guide-troubleshooting ; https://nexusmods.com/cyberpunk2077/mods/15043 (via search result snippet only, page itself 403 not fetched).
- **Fixable on the file?** Weather: **possibly** (reset the stored weather state to a vanilla one; node unknown, medium-low confidence). NG+: unlikely (validation markers, high uncertainty). Ripperdocs: unknown.

### F3. Equipment-EX outfits leave V unclothed after removal
- **Symptom:** character unclothed / items not shown after uninstalling Equipment-EX.
- **Persists after removal?** Stated by the wiki as a risk, with the pre-uninstall fix `EquipmentEx.DeleteAllOutfits()` in CET, then save and quit. Whether it can be repaired *after* uninstall: unknown.
- **What holds it:** not stated. Inferred: EEX outfit slots are extra equipment-area/slot entries in the player's equipment data and wardrobe sets; the mod's own README says items with an EEX slot "still work with the base slot" without it. Steam snippet: removing clothing from inventory loses the EEX look.
- **Fix:** `DeleteAllOutfits()` before uninstall; strip, save, reload reported by one Steam user for a generic naked-V case.
- **How common:** 1 wiki mention; 1 Steam snippet. EEX GitHub issues (7 open, read 2026-11-30): none about uninstall.
- **Sources:** https://wiki.redmodding.org/cyberpunk-2077-modding/for-mod-users/user-guide-troubleshooting ; https://github.com/psiberx/cp2077-equipment-ex ; https://github.com/psiberx/cp2077-equipment-ex/wiki/Console-commands ; https://github.com/psiberx/cp2077-equipment-ex/issues
- **Fixable on the file?** Plausible (remove EEX slot entries from the equipment node, the save-file equivalent of `DeleteAllOutfits`), but node name is **inferred**; medium-low confidence. Closest to the existing torso fix in kind.

### F4. Items and records added by TweakXL/ArchiveXL mods, and the wardrobe
- **Symptom:** items vanish, show empty/"unknown", or an empty-box warning; clothing missing after update.
- **Persists after removal?** Unknown; for removed clothing the game appears to drop unknown items (inferred). One Nexus snippet: after EEX uninstall "a warning in game but just an empty box" persisted even after reinstall (single anecdote).
- **What holds it:** inventory item records referencing TweakDB IDs (inferred); wardrobe sets (Codeware issue #10, open since 2023-10-29: "GetFilteredInventoryItemsData list contains removed wardrobe items", title only, stated).
- **Fix:** none found.
- **Sources:** https://github.com/psiberx/cp2077-codeware/issues?q=is%3Aissue+save
- **Fixable on the file?** Plausible: remove wardrobe/inventory entries whose TweakDB ID is not vanilla (needs the vanilla ID list). Confidence low, no confirmed reports.

### F5. Quest facts set by console/CET/save editor
- **Symptom:** quest stuck or will not trigger.
- **Persists:** yes, facts are saved game state (stated by wiki: "almost all quest facts will at best do nothing ... more commonly will break your quest system"; no way to retrigger except an earlier save).
- **What holds it:** stated in editor changelog: a FactsTable that the game expects sorted by hash. Node name not stated beyond that.
- **Fix:** load earlier save; Steam threads show `Game.SetDebugFact("<fact>", 1)` usage with errors and no working fixes.
- **Fixable on the file?** Technically yes (edit the facts table; sorted by hash), but needs the right fact per quest. Case-by-case, not generic.
- **Sources:** https://wiki.redmodding.org/cyberpunk-2077-modding/for-mod-users/user-guide-troubleshooting ; https://steamcommunity.com/app/1091500/discussions/0/3110269213856310372

### F6 (inferred only, no reports). Custom appearance/customization entries (ArchiveXL CCXL hair, eyes, etc.) after removal
- **Mechanism:** the CharacetrCustomization_Appearances node (the one our tool already fixes) holds one entry per customization option chosen. ArchiveXL adds new options (CCXL) and body/head "dynamic appearances". Inferred: a removed CCXL option leaves an entry pointing to a missing resource, i.e. invisible/missing hair or head part, the same shape as the torso fault.
- **Evidence:** none of a persisting fault. Only unrelated reports: ArchiveXL 1.28.3+ hair colours turning hair invisible (a game-side/mod bug, goes away with the mod fix), missing hair selector from a mis-configured CCXL diff.
- **Sources:** https://wiki.redmodding.org/cyberpunk-2077-modding/for-mod-creators-theory/core-mods-explained/archivexl/archivexl-character-creator-additions/ccxl-hairs (search snippet), https://github.com/psiberx/cp2077-archive-xl/wiki
- **Fixable on the file?** Probably (same node), but needs a real broken save to confirm.

### F7 (inferred only). Persistent stat modifiers
- **Mechanism:** StatsSystem modifiers applied to the player are saved with the entity's stats; a mod that adds a modifier by script/CET and never removes it leaves it after removal.
- **Evidence:** one Steam thread: stuck "God Mode" after removing a cheat mod, reinstall of the game did not clear it, no resolution seen (title/snippet only). One Nexus page note that removed modifiers vanish from upgraded cyberware. Nothing firm.
- **Fixable on the file?** Possibly (remove modifier records), unconfirmed.

## 3. Mechanisms learned

| Framework | What it writes to the save | After removal | Source |
|---|---|---|---|
| redscript `persistent` field in `ScriptableSystem` | per-save global storage | erased at next save written without the mod (stated) | redscript wiki, persistence |
| redscript `persistent` on `PersistentState` / `@addField` on e.g. `ScriptedPuppetPS` | per-entity storage (player, NPC) | same: erased at next save without the mod (stated) | same |
| persisted class instances | only fields also marked `persistent`; others reset on load | n/a | same |
| types | `String`, `Variant`, `ResRef` (and arrays) cannot persist; use `CName` | n/a | same |
| Codeware `ScriptableService` | `persistent` fields go to global storage **not tied to a save** (stated) | not in `sav.dat`; no fault expected | Codeware wiki; scriptables comparison |
| Codeware dynamic entities with `persistState`/`persistSpawn` | entity stored in the save and reused on load | inferred: orphan entity records if the spawning mod is removed | Codeware wiki |
| Codeware session events (`Session/BeforeSave`, `AfterSave`) | hooks, blocks saving until the callback ends | n/a | Codeware wiki |
| Cyber Engine Tweaks | Lua mods keep their own files in CET `mods`/`plugins` folders (AMM decorations stated), not in `sav.dat` | keep copies if deleting CET | troubleshooting wiki |
| TweakXL | adds TweakDB records at game start from `r6/tweaks` / archive files; records are not in the save, but items/stats saved in the save may reference their IDs | inferred as F4 | TweakXL wiki page (silent on saves) |
| ArchiveXL | resources and customization options; the chosen option is stored in the character customization node | inferred as F6 | ArchiveXL wiki (silent on saves) |
| Equipment-EX | wardrobe/outfit data in the save (inferred, a CET command `DeleteAllOutfits()` exists) | F3 | EEX wiki commands |
| Quest facts | saved facts table, expected sorted by hash | stays | troubleshooting wiki; save editor changelog |
| Save file format | VASC node tree, LZ4 chunks, NODE/DONE markers; WolvenKit draft: hex-edited recompressed saves rejected | n/a | wiki.redmodding.org save-file-.dat; WolvenKit CP77Wiki draft |

Not established by any source I could read: which node names hold persistent scriptable data, EEX outfits, facts or stat modifiers. The best place to find them is the source of the CyberCAT / CyberpunkSaveEditor projects (not read).

Redmodding wiki general rule: "Don't worry about your save games, they're fine, even if they don't load right now" (reinstall the mod).

## 4. Ideas for further search
- Nexus mod pages' Posts/Bugs tabs for: Equipment-EX (mods/6945?), AMM (10795?), ArchiveXL (4198), NG+ Native (15043), Cyberclean/Mod Remover (8595/8597). Needs a browser (403 to WebFetch).
- Source code: CyberCAT / CyberpunkSaveEditor node-name lists; redscript compiler persistence handling for missing classes; Codeware source for `persistState` entity records; EEX source for where outfits are stored.
- Discord (CP77 modding) is not indexable.
- GitHub issue search on ArchiveXL, AMM, redscript with terms "uninstall", "after removing", "bald", "naked".
- Steam thread "stuck God Mode" (https://steamcommunity.com/app/1091500/discussions/0/599648768444397484 appeared in two searches, not opened).
- Nexus forum thread 13495209 "Game won't load save on current playthrough" (403).

## 5. Sites not reached
- https://forums.nexusmods.com/topic/13495209-game-wont-load-save-on-current-playthrough : HTTP 403.
- https://www.nexusmods.com/cyberpunk2077/mods/8595 : HTTP 403.
- https://github.com/MaximiliumM/appearance-menu-mod/issues : HTTP 404 (wrong repo path guessed).
- https://wiki.cybermods.net/cyber-engine-tweaks/getting-started/features : TLS error "unable to get local issuer certificate".
- https://wiki.redmodding.org/.../core-mods-explained/cyber-engine-tweaks and .../files-and-what-they-do/file-formats/save-files : 404 (moved).
- Other Nexus pages in search results were not fetched because the first two returned 403.
- Note: WebFetch summaries are produced by a small model; GitHub issue lists gave titles and dates only.
