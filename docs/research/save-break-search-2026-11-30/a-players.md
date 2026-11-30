# Approach A: players' own reports

## 1. Approach
About 10 WebSearch queries (standard and extended) and 9 page reads. Reddit is blocked to both tools (search domain filter rejected; WebFetch refused). Steam threads load only as an age-gate shell. Nexus forums and Nexus mod pages answer 403. So almost everything below comes from search-result summaries (paraphrase of snippets, not read in full) plus two readable guides (CrashMods, redmodding wiki). Individual player threads could not be read; counts of "reports" are therefore approximate and quotes are second-hand via the search summariser. Treat all as leads.

## 2. Faults found

### F1. Invisible V body parts when a save made with a body mod is loaded without it (closest to our known fault)
- Symptom: body parts do not render (female V, head/chest/torso/legs invisible in one case; "body vanished after patch 2.0.1" in another).
- Implicated: body mods generally; one user: an outdated patch for a body mod; "00_Framework_Unique_V_Body_Shape_jb_tpp_mod_patch.archive"; "zz_FacialCustomizationFix_UniqueVRig_xBaebsae" (leftover archives in archive\pc\mod).
- Game: 2.0.1 mentioned; others not stated.
- Persists after removal: YES per one Steam summary ("If you saved your game while a body mod was installed, and then started from that save ... without the mod, body parts may not appear"); other cases were leftover archives (not persistent in save).
- What in save: not stated. Inferred: appearance entries of the V customization node (matches our known fault).
- Workaround (stated, Steam thread https://steamcommunity.com/app/1091500/discussions/7/3875968426429938136 via search summary): switch V's body type in the appearance menu, save to the same slot, switch back; users report it rebuilds the body. Another: load an older save.
- How common: 3 to 4 Steam threads seen in results (undated in summaries).
- Public save offered: none seen.
- Sources: Steam threads .../discussions/7/3875968426429938136, .../discussions/0/3879346999814403284, .../discussions/7/6413763717219102530, .../discussions/0/4409669206922304660 (none read; age-gated). Nexus forum https://forums.nexusmods.com/topic/13477339-cyberpunk-2077-clothing-mods-issue (403).
- Fixable on file: likely, same family as ours (medium confidence); needs a real broken save to see which entries are missing.

### F2. Clothing/cyberware stays visible after unequip/sell (Phantom Liberty era)
- Symptom: items remain drawn on V after unequipping, storing or selling.
- Implicated: game update (2.0 / Phantom Liberty, Sept 2023), mainly older saves; not mod-caused per source.
- Persists: yes (in the save), no mod involved.
- What in save: not stated. Inferred: stale appearance/visual-slot entries in the paperdoll/appearance data.
- Workaround (stated): fill all slots then Unequip All; shower in apartment; new save.
- How common: widely reported at the time (single article read).
- Source: https://www.gamepressure.com/newsroom/cyberpunk-2077-clothes-and-cyberware-visual-bug/za6022 (read, Sept 2023).
- Fixable on file: possibly, low confidence (cause unknown).

### F3. Save will not load without New Game Plus - Native
- Symptom: save refuses to load or "acts up" after the mod is disabled.
- Mod: New Game Plus - Native. Persists: yes, until the mod is reinstalled. Save holds it: stated "tying themselves into save data"; node unspecified.
- Fix (stated): keep it enabled / reinstall and load.
- Sources (read): https://wiki.redmodding.org/cyberpunk-2077-modding/for-mod-users/user-guide-troubleshooting ; https://crashmods.com/guides/removing-mods-cyberpunk-2077-save/ (guide, ~Nov 2026).
- Fixable on file: unknown; would need to know which records it writes (inferred: custom quest/fact or script-persisted data).

### F4. Weather stuck / save will not load after removing weather mods
- Mods: Nova City 2, Enhanced Weather. Persists: yes. Stated: the game stores a weather state; vanilla needs one that exists in vanilla.
- Fix (stated): reset weather to vanilla and save before removing the mod; if already broken, re-enable the mod.
- Sources (read): the same wiki and CrashMods pages.
- Fixable on file: plausible (inferred: reset a stored weather-state value), moderate confidence.

### F5. Immersive Rippers (Ripperdoc locations)
- Symptom: save crashes on load after removal. Persists: yes if removed carelessly.
- Fix (stated): be >100 m from any Ripperdoc, save, then delete ImmersiveRippers.archive. Sources: same two pages.
- Fixable on file: unknown; likely references mod-added entities/locations.

### F6. Generic: mod data "baked into" save, orphaned script references, save will not load
- Symptoms: crash on load, missing items, quest states pointing to mod content, orphaned script functions stopping the load.
- Statements (via search summaries, not read): Steam user "When you install any mod chances are parts of it gets baked into your save permanently so removing said mod will do nothing"; Nexus commenter "if the save has Corrupt mod data baked into it you will need to start a new save. You might be lucky ... load an older version"; Nexus Mod Remover page (mods/8597): "In some cases, existing savegames will not load without certain mods. Your save will become usable again once you've reinstalled the required mod, and no data will be altered or lost."
- One Nexus forum user: save stopped loading after mods deleted, fixed by also deleting a leftover mod file outside archive (not persistent in save).
- Also a Steam statement: a radio or device a mod switched off may remain off in the save after removal (inferred stored vehicle/device state).
- Persists: yes (for script/CET-persisted data and quest facts). Common: 6+ threads in results, undated.
- Sources: https://www.nexusmods.com/cyberpunk2077/mods/8595/?tab=posts , https://www.nexusmods.com/cyberpunk2077/mods/8597 , https://steamcommunity.com/app/1091500/discussions/0/4349990283301471212 , .../7098294290821755603 , https://forums.nexusmods.com/topic/13495209-game-wont-load-save-on-current-playthrough (all unread; 403/age gate).
- Fixable on file: unknown; would need per-case node identification.

### F7. Game update with mods (2.0): saves and mods broken
- PC Gamer: delete mods before 2.0, possibly clean reinstall (https://www.pcgamer.com/cyberpunk-2-0-update-mod-issues-clean-install). Mostly about mod files, not save content.

## 3. Mechanisms learned
- Script mods (CET, redscript, Codeware-based) persist data in the save; removing them leaves orphaned script data, causing load crashes (wiki troubleshooting, CrashMods).
- Game stores weather state in the save (wiki).
- Save Editor "is no longer supported" and quest flags edited by hand "can and will break your game" (wiki). So no maintained tool edits saves: the gap our tool fills.
- Appearance is re-derived from body type on switching body type in the menu (Steam workaround), suggesting the stored appearance entries get regenerated.
- First-person invisible legs can also come from a garment .ent renderPlane setting, not the save (wiki first-person-perspective-fixes): a false positive to exclude.
- Immersive First Person author says invisible body is not caused by that mod.

## 4. Ideas not finished
- Read Reddit (r/cyberpunkgame, r/LowSodiumCyberpunk, r/cyberpunkmods), Steam threads and Nexus pages in a real browser (parent session).
- Nexus Bugs/Posts tabs of mods 3725, 2675, 4393, 1099 (body/appearance mods; surfaced for "invisible"), Nexus mod 8597 (Mod Remover).
- Nexus forum threads 13051881, 13502182, 13479099 ("modded vs unmodded save file separator"), 13423097.
- GOG forum https://gog.com/forum/cyberpunk_2077/game_not_launching; Nexus Discord/Wiki "Phantom Liberty clothing bug" threads.
- Searches for specific mods' persisted data: Appearance Menu Mod saved looks, Virtual Atelier, vehicle mods (stuck cars), Edgerunners Perks.

## 5. Sites not reached
- reddit.com (all): WebFetch refused ("unable to fetch"); WebSearch domain filter rejected as inaccessible.
- steamcommunity.com discussions (.../discussions/7/3875968426429938136, 0/4349990283301471212, 0/7098294290821755603): fetched but only a content-warning/age-gate shell, no posts.
- forums.nexusmods.com (13495209, 13477339): HTTP 403.
- www.nexusmods.com mod pages (8595 posts): HTTP 403.
- forums.cdprojektred.com search page: loaded but empty form, no results (search needs a form); no CDPR forum thread surfaced in any search.
- gog.com forum: not fetched.
