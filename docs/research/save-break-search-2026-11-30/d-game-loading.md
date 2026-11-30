# Game-side loading behaviour and save faults (agent D)

## 1. Approach
About 14 searches and 10 page fetches (WebSearch plus WebFetch): news coverage of the 8 MB bug, CDPR support page on cross-progression, RED modding wiki (troubleshooting, persistence, CyberCAT), ArchiveXL GitHub issue 26, Nexus/Steam/GOG threads via search, patch 2.0/2.01/2.02 coverage. Main finding: **no source documents what the engine does with an unresolved TweakDB record, appearance or class on load.** Everything on that is inferred from user-level advice. Nothing was downloaded.

## 2. Faults found (game-side behaviours that can leave a save broken)

### F1. Save larger than the size limit becomes unloadable (8 MB on PC in 1.x; a PS5 limit in 2.0)
- Symptom: save corrupt / will not load; item count was the main driver of size.
- Implicated: game itself (1.0x). Game 1.0-1.05 PC; PS5 on 2.0 (Phantom Liberty), saves continued from before 2.0, breaking after "Hole in the Sky".
- Persists after fix patch? **Yes.** Hotfix 1.06 (Dec 2020) removed the PC 8 MB cap but did not repair already-corrupted saves (TweakTown quoting patch notes). Patch 2.01 raised the PS5 limit; likewise does not repair (Kotaku).
- What holds it: stated: file size / item count; unconfirmed claim of a "UniqueItemCounter" tracking every item ever spawned (search summary of TweakTown, unverified).
- Fix: load an older save. No file repair reported.
- How common: widely reported, Dec 2020 and Sep 2023 (two platforms).
- Public save offered: none seen.
- Fixable on the file: **unlikely**; the data was cut/overrun at write time. A tool could at most detect a truncated or oversized save. Low confidence either way (no format detail found).
- Sources: https://techradar.com/news/cyberpunk-2077-patch-finally-fixes-game-breaking-save-corruption-bug-on-pc ; https://gameinformer.com/2020/12/21/cyberpunk-2077-save-files-larger-than-8-mb-could-become-corrupted ; https://kotaku.com/cyberpunk-2077-phantom-liberty-201-ps5-corrupted-save-1850886621 ; https://www.tweaktown.com/news/76861/... (403 on fetch, summary via search only).

### F2. Mod-stored data in the save makes the save crash or refuse to load once the mod is removed
- Symptom: save crashes on load / "won't load" until the mod is reinstalled.
- Mods named (wiki, stated): New Game Plus - Native ("cannot load a save made with this mod without this mod enabled"); weather mods Nova City 2 and Enhanced Weather (save made in a custom weather state needs a vanilla weather first); Immersive Rippers (save 100 m+ from a ripperdoc before removal).
- Game versions: not stated per case (wiki is current as of 2.x).
- Persists after removal? **Yes**, until the mod is back; wiki says the save is "fine, even if it doesn't load right now".
- What holds it: stated only loosely ("data in save files"); inferred: custom weather id in the weather/world state node, NG+ native flags/quest facts, ripperdoc-related world/vendor state.
- Fix: reinstall mod, load, set vanilla state (weather), save, then remove; or load an older save.
- How common: wiki lists 3 mods; no counts of user reports.
- Public save: none.
- Fixable on the file: **plausible for weather** (reset the stored weather to a vanilla id) and perhaps Immersive Rippers; **unknown** for NG+ Native. Needs a save pair (mod on / mod off) to identify nodes. Medium-low confidence.
- Sources: https://wiki.redmodding.org/cyberpunk-2077-modding/for-mod-users/user-guide-troubleshooting (fetched via help/users-troubleshooting URL, 2026-11-30) ; https://crashmods.com/guides/removing-mods-cyberpunk-2077-save/ (says same; names no nodes).

### F3. Redscript / Codeware persistent fields: data lost or kept on mod removal
- Mechanism (stated, redmodding wiki persistence page): fields marked `persistent` in ScriptableSystem / PersistentState subclasses are saved into the save; when the mod is removed "data will be removed the next time the save file is written without the mod", lost unless an older save is loaded. Codeware ScriptableService persistent values are saved globally, not per save.
- This is a **non-fault in the sense that the game cleans it** on the next write. It means the first save written without the mod drops the data (can also lose mod progress). It does not by itself say loading with the data present but class absent crashes; page is silent. User advice elsewhere says RedScript mod data "stored inside the save, only truly uninstall by loading a pre-mod save" (Nexus clothing-mods thread, via search summary, 403 on fetch).
- Persists after removal? Unknown/mixed: wiki says dropped on next write; Nexus claim says remains. Conflict not resolved.
- Fixable on the file: **unknown**; would need to see what the save looks like with orphan class data. Worth testing with a synthetic mod.
- Source: https://wiki.redmodding.org/redscript/references-and-examples/common-patterns/persistence

### F4. Items / appearances from removed TweakXL/ArchiveXL mods
- Symptom players describe: missing icons, naked V, invisible clothing; item crash on load with a conflicting item in inventory (Nexus clothing mod page, via search summary).
- Persists? **Unknown.** Only anecdotal: one clothing-mod page advises: uninstall mod, load crashing save, drop everything in inventory, quicksave, reinstall, load quicksave (implies a crash on load caused by an inventory item the game cannot resolve).
- Equipment-EX: wiki says before removal run `EquipmentEx.DeleteAllOutfits()` in the CET console (stated). This indicates outfit data is stored in the save and not auto-cleaned (inferred).
- What holds it: inferred: inventory item records (TweakDBID in item ids), outfit/appearance state nodes, equipment slot data.
- Fixable on the file: **likely** (remove inventory items with unresolvable TweakDBIDs; clear Equipment-EX outfit data) but no source confirms the engine's behaviour; confidence low-medium. The TweakDB id hash cannot be reversed to a name, so a tool can only know ids from known mod lists or by comparing against vanilla record ids.
- Sources: wiki troubleshooting (above); https://forums.nexusmods.com/topic/13477339-cyberpunk-2077-clothing-mods-issue (403; summary only).

### F5. Patch 2.0 migration of old saves (perks refunded, cyberware system, side quest)
- Stated: old saves still load; perk points are automatically reimbursed on login; "reset all" removed; a side quest introduces the capacity-based cyberware system for old saves (denofgeek, trueachievements via search).
- Faults reported: a GOG user saw cyberware categories and a cyberdeck OS missing after 2.0 (anecdotal); a mod-cyberware (cyberware-ex) save crashed in a Phantom Liberty quest, fixed by removing cyberware and mods; PS5 save corruption in continued pre-2.0 saves (F1).
- Persists: unknown. Fixable on the file: unknown; low confidence.
- Source: https://pcgamer.com/cyberpunk-2077-2-0-patch-breakdown ; https://cyberpunk.net/en/news/49060/update-2-0 ; steamcommunity thread 3875968032473365137 (not fetched).

### F6. Phantom Liberty save loaded without the DLC / with mismatched DLC files
- Stated (CDPR support, issue 2960): a save from the Ultimate Edition will not load on a game without the expansion; base-game save loads on Ultimate Edition. Cross-progression is affected.
- GOG reports: after base game updated to 2.13 but DLC files not updated, old PL saves refused to load; missing DLC installer after reinstall.
- Persists: not a save fault; resolves by installing/updating the DLC. Fixable on file: not practical (stripping PL data would break quests), **no**.
- Sources: https://support.cdprojektred.com/en/cyberpunk/pc/Saves/issue/2960/i-am-unable-to-load-my-save-from-cross-progression-1 ; https://gog.com/forum/cyberpunk_2077/patch_213_saves_gone_and_only_base_game_was_updatet (not fetched).

### F7. Mismatched/corrupted scripts and TweakDB errors (not save faults, often mistaken for them)
- Patch 2.02 added detection of mismatched or corrupted scripts (outdated mods / bad install) with an error message instead of a crash. Wiki: "corrupted or missing TweakDB file" error, fixed by copying `tweakDB.bin` (and `tweakdb_ep1.bin`) into `r6\cache\modded`. A modded tweakdb cache stuck at the intro video was fixed by deleting it (forum anecdote).
- Persists in save? **No**, install problem. Not ours.
- ArchiveXL 1.27.4 on Steam Deck/Proton, game 2.31: silent hard crash on load; same save loads without ArchiveXL; maintainer closed 2026-10-09 as not reproducible. Not a save fault. https://github.com/psiberx/cp2077-archive-xl/issues/26

### F8. Save editor risk
- Wiki: edits to quest facts can "brick" a save (loads but quests stuck); CyberCAT is version-bound (0.26+ for 2.0/PL, 0.27d+ for 2.1.1); appearance editor disabled; item addition "might not fully work". So a save edited by an older CyberCAT build is a source of persisting faults. Source: https://wiki.redmodding.org/cyberpunk-2077-modding/for-mod-creators-theory/modding-tools/savegame-editor-cybercat

### Not found
No source on removed vehicles, apartments, or what the game does on load for an unknown record or class. Vehicle search gave only anecdotes of garage vehicles replaced or missing (Nexus 5036 posts, Steam threads; no cause, no mod-removal link). No "incompatible save" error text was found for 2.3 to 2.5.

## 3. Mechanisms learned
- Save size: PC cap 8 MB removed in 1.06; PS5 cap raised in 2.01; neither repairs prior corruption. Large saves load slowly past ~6 MB.
- Persistent redscript fields saved in the save; dropped next write if the mod is gone (wiki, stated).
- Wiki's general stance: removing mods does not damage saves; a save may fail to load only until the mod's data dependency is restored.
- CyberCAT is a parser per game version, so format changes in 2.0/2.1 needed new releases.

## 4. Ideas for further search
- psiberx GitHub issue trackers (tweak-xl, archive-xl, redscript, Codeware): search "save", "unknown TweakDBID".
- WolvenKit Discord #save-editing, CyberCAT issues (WolvenKit/CyberCAT) for parse failures with modded saves.
- Equipment-EX and Appearance Menu Mod pages' uninstall notes; Nexus bug tabs.
- CDPR patch notes 2.1 to 2.5 text for save-related fixes (only news summaries read).
- Reddit r/cyberpunkgame, r/cyberpunkgame mods threads for "save broken after removing".

## 5. Sites not reached
- https://www.tweaktown.com/news/76861/cyberpunk-2077-glitch-ruins-save-files-if-they-exceed-8mb/index.html : HTTP 403.
- https://forums.nexusmods.com/topic/13477339-cyberpunk-2077-clothing-mods-issue : HTTP 403.
- https://www.nexusmods.com/cyberpunk2077/mods/1511 (redscript posts): HTTP 403.
- https://www.pcgamer.com/cyberpunk-2-0-update-mod-issues-clean-install : fetched but body empty (nav only).
- Many Steam/GOG/Nexus thread URLs appeared in results but were not opened (read via search summaries only).
