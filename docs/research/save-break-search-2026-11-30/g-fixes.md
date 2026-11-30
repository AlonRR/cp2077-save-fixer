# g-fixes: working backwards from fixes

## 1. Approach
About 17 WebSearch queries (standard, 4 extended) and 13 page reads (WebFetch). Targets: RED Modding wiki (troubleshooting, CyberCAT page), CyberCAT-SimpleGUI GitHub (releases, issues), PC Gamer/Yahoo/itechguides articles, CDPR patch-note coverage, CET/quest-fact snippets, Equipment-EX removal, Johnny-glitch fixes. Result: the search tool returns summaries, not page text, and Nexus and Steam were blocked or gated (see section 5). I found NO YouTube video, no CyberCAT step recipe, and no CET command list posted as a save fix. Everything below that is "stated" comes from the RED Modding wiki or a tool summary of a page; I could not verify wording on Nexus/Steam pages myself. Evidence here is thin; treat the entries as leads.

## 2. Faults found (most useful first)

### F1. Equipment-EX leftovers: V naked / clothes missing, or suit still shown in first person (equipment slots / outfit data)
- Symptom: V appears naked or wearing clothes but still naked; in first person the removed suit stays visible.
- Mods: Equipment-EX (wiki); also other clothing/outfit mods in Steam threads.
- Game version: not stated (2.x era).
- Persists after removal: **yes**, per wiki ("Equipment-EX" section tells you to clean before uninstalling) and Steam posters (search summary).
- What holds it: **inferred** appearance/equipment-slot and outfit data in the player's equipment record (Equipment-EX stores outfits in persistent script data in the save). Not stated by a source.
- Fix: wiki: equip and unequip a vanilla outfit in the apartment wardrobe, save and reload; in first person, CET console `EquipmentEx.DeleteAllOutfits()`, save, quit, then uninstall. Steam posters (via search summary): take off all clothes, save, reload; or re-enable the mod, equip suit, save, quit, then remove.
- How common: wiki entry plus at least 3 Steam/Nexus-forum posts (undated, not read directly).
- Public save: none seen.
- Sources: https://wiki.redmodding.org/cyberpunk-2077-modding/help/users-troubleshooting ; https://github.com/CDPR-Modding-Documentation/Cyberpunk-Modding-Docs/blob/main/for-mod-users/user-guide-troubleshooting/README.md (read via raw.githubusercontent.com, 30 Nov 2026); Steam threads https://steamcommunity.com/app/1091500/discussions/7/6413763717219102530 and .../0/3875968032476927220 (only seen in search results); Nexus forum https://forums.nexusmods.com/topic/13477339-cyberpunk-2077-clothing-mods-issue (403).
- Fixable on the file: **maybe**. The "naked" case is plausibly an equipment/appearance record in the save; the wiki fix (equip/unequip then re-save) suggests rewriting the equipment slot/appearance list would do the same. Moderate-low confidence; needs a sample save. Related to our torso fault (FPP_Body appearance entries).

### F2. Mod data stored in the save: save crashes on load or misbehaves after a mod is removed (redscript persistent data, framework mods)
- Symptom: game opens, save crashes during loading; or "corrupt-ish" behaviour after removing mods.
- Mods: any mod that stores data in the save. Named: New Game Plus - Native (save cannot load without it), Equipment-EX (above), generally redscript mods. Nexus forum comment (via search summary): "Red Scripts get saved inside your save file", the only true uninstall is loading a save from before install.
- Persists: **yes**, stated by wiki ("Removing those mods may lead to your save game crashing until you install them again"), itechguides ("mod effects may be retained in save files").
- What holds it: wiki says "some mods store data in save files"; node/type not named. **Inferred**: persistent classes in the save's scripting/persistency nodes whose class definitions no longer exist.
- Fix: reinstall mod and requirements; load an older save; new game. No tool known that strips unknown class data. Nexus commenters say "need to start a new save" for baked mod data.
- How common: wiki plus several forum threads; an undated generalisation, not a counted set.
- Sources: https://wiki.redmodding.org/cyberpunk-2077-modding/help/users-troubleshooting ; https://www.itechguides.com/cyberpunk-2077-2-5-troubleshooting-stop-crashes-restore-mods-and-rescue-saves/ ; Nexus 8595 posts and 8597 (only in search results).
- Fixable on the file: **possibly, hard**: stripping persistent entries of unknown classes is what a "mod remover for saves" would do; no existing tool found. Confidence low until we see which nodes carry them.

### F3. Custom weather state saved by a weather mod
- Symptom: save won't load after weather mod removed.
- Mods: Nova City 2, Enhanced Weather (wiki).
- Persists: **yes** (stated: "The weather needs to be one available in the vanilla game before it can load without these mods").
- What holds it: stated: the saved weather state id; node not named. **Inferred**: a weather-system record naming a state that no longer exists.
- Fix: reset weather to vanilla state before disabling mod; or re-enable the mod until it loads.
- How common: one wiki entry (2 mods); itechguides repeats it.
- Fixable on the file: **plausible**: rewrite the stored weather state id to a vanilla one. Moderate confidence, needs a sample.
- Sources: wiki troubleshooting page above; itechguides above.

### F4. Immersive Rippers: save made near a ripperdoc
- Symptom (implied): problems if the mod is removed while the save sits near a Ripper.
- Persists: **yes**, implied by wiki ("save away from a Ripper (+100m should be plenty)" before deleting the archive).
- What holds it: **inferred**: NPC/ripperdoc world-state records spawned by the mod near the player position.
- Fix: save more than 100 m away, then delete `ImmersiveRippers.archive`. Fixable on file: unlikely/unknown (would need to move the player position or strip spawned entities); low confidence.
- Source: wiki page above.

### F5. Stuck god mode / invulnerable flag, missing player stats (editor and console aftermath)
- Symptom: V stays invulnerable (god mode) after using a cheat mod/console; "missing player stats".
- Mods or tools: Save Editor fork (Nexus 718) changelog (via search summary) lists "option to remove the invulnerable flag" and "option to create missing player stats"; forum users removed the god-mode flag with a save editor.
- Persists: **yes**; stored in the save (flag/stat record). Stated by the changelog summary, not verified by me (Nexus page returned 403).
- Fix: CyberCAT-SimpleGUI options above. Fixable on file: **yes, high**, since the editor already does it. These are exactly the "stat reset" / flag cases a tool can do.
- How common: 1 changelog + forum posts (undated).
- Sources: https://nexusmods.com/cyberpunk2077/mods/718 (403 for me; seen only in search summary).

### F6. Game 2.5 stats saving / modded saves / body gender in the editor
- CyberCAT-SimpleGUI v0.30.1 release note: "fix patch 2.5 stats saving, modded saves, body gender, licensing". Earlier: v0.22a "Fixed PS4 saves becoming corrupted"; v0.21a "Attribute points were being set to incorrect values"; v0.09a note says disabling the PSData parser "will resolve many errors" but makes Body Gender unchangeable.
- Implication (**inferred**): the editor itself can write bad saves (2.5 stats layout, mod-specific data), so a save broken by a save editor is a fault class. Open issues: #144 "mods arent loading into the edited save" (Sep 2025), #136 "Failed to parse save file - Possible incompatibility with a mod?" (Mar 2025), #105 "any changes gives corrupted save" (Jan 2023), #129 PS4 saves, #132 fail to parse (Feb 2025). Not persisting-after-mod evidence, but shows mod-written nodes break parsers (useful for our own parser robustness).
- Public save: none seen.
- Sources: https://github.com/Deweh/CyberCAT-SimpleGUI/releases ; https://github.com/Deweh/CyberCAT-SimpleGUI/issues (30 Nov 2026).
- Fixable on file: partly, by us avoiding the same pitfalls.

### F7. "Johnny vision" blue-line glitch (Automatic Love scene), game's own fault
- Symptom: blue glitch effect stuck on screen after a Johnny dialogue at the Relic malfunction scene.
- Mod fix: "Glitch BeGone"/FX Begone: install, load save, save, uninstall (German guide, via search summary). Other workaround: load earlier save. A later CDPR patch reportedly fixed the bug (Yahoo, not read).
- Persists in the save: **yes while a scripted effect/quest state is active; the mod fix, save, then uninstall pattern implies the state is cleared on re-save** (inferred).
- What holds it: **inferred**: a running scripted effect / quest state, not a data record.
- Fixable on file: low; effect state is runtime, and the fix works by the game re-saving without it.
- Sources: https://www.pcgamer.com/cyberpunk-johnny-blue-glitch-how-to-fix (article body not returned); search summary only.

### F8. CDPR's own save faults (game, not mods)
- 8 MB save-size limit (PC, Hotfix 1.06, Dec 2020): saves above ~8 MB corrupted by picking up many items. Notes: "Removed the 8 MB save file size limit"; the fix does not repair already-corrupted saves.
- PS5 save corruption (patch 2.01, Oct 2023): raised the max save size; not retroactive.
- Patch 1.1: crash fixes for loading saves; patch 1.3: console save-corruption fix; patch 1.3 also removes quest-item tags of finished misc jobs (sell/drop).
- 2.0: perks reset message; one-time attribute reset for old saves.
- Persists: corrupted saves stay unusable. Fixable on file: no for truncated or corrupt data; the size-limit corruption is not recoverable by sources' account.
- Sources: https://www.pcgamer.com/cyberpunk-2077-patch-fixes-the-corrupted-save-game-bug ; https://www.tomshardware.com/uk/news/cyberpunk-hotfix-106-fix-save-bug ; https://www.gamespot.com/articles/cyberpunk-2077-patch-2-01-is-on-its-way-improves-performance-and-prevents-corrupted-saves/1100-6518070/ ; https://www.tweaktown.com/news/81168/new-cyberpunk-2077-v1-3-patch-fixes-save-corruption-issue-on-consoles/index.html (all via search summaries only).

### F9. Invisible body parts / missing legs, FPP patches (appearance fixes, mostly file-level not save-level)
- Symptom: invisible body, no legs/arms in first person; wiki "V Is Missing A Body Part": try a different clothing piece, check duplicate body-part mods, try "JB - FPP Nude Patch". Nexus posts: stale patch archive for body mod (e.g. Unique V body shape patch archive) causes it; the First Person mod's page says invisible body is not caused by it.
- Persists after mod removal: **mostly no**: causes named are archive files in the mod folder, so they vanish on removal. Not ours except the torso case already handled.
- Source: wiki troubleshooting; https://wiki.redmodding.org/cyberpunk-2077-modding/modding-guides/items-equipment/first-person-perspective-fixes ; Nexus mod 2675/3725 posts (seen only in search).

### F10. Quest-fact based fixes (CET)
- Found only one concrete snippet: `Game.GetQuestsSystem():SetFactStr("misty_default_on",1)` then save and reload (Steam, restores Misty; via search summary). Nexus 18318 (Bug fixes) uses `SetFactStr` to reset TV system (403, summary only). A 2026 guide says CET docs offer no general console method for stuck quests.
- Faults implied: quest facts with a wrong value persisting in the save; all quest-flag edits risk breaking progress (wiki: "Quest flags can and will break your game").
- Fixable on file: **yes, mechanically** (facts are plain key/value in the save); each fact is a separate known-fault entry needing evidence of what value is right. Medium confidence.
- Source: https://steamcommunity.com/app/1091500/discussions/7/3875967397710625305 (gated; summary only).

## 3. Mechanisms learned
- Some mods write their own data into the save (redscript persistent data, Equipment-EX outfits, NG+ Native, weather state). Removing the mod leaves entries the game cannot resolve: wiki and itechguides state it; a Nexus commenter says redscript data is stored in the save.
- A save is re-written whole on every save: the wiki fixes (equip/unequip then save) and the Glitch BeGone pattern (install, save, uninstall) work by having the game rewrite state, which also means a file tool only needs to rewrite the same record.
- CyberCAT is game-version dependent (>= 0.27d for 2.1.1, >= 0.26 for 2.0; v0.30.1 notes 2.5); the wiki warns edited saves can "load but be broken" (quest checkpoints cannot be re-triggered).
- Save editor creates saves of its own accord with metadata files (`metadata.9.json`, `sav.dat`, `screenshot.png`); v0.27e copies metadata to avoid corrupted saves.

## 4. Ideas not finished
- Read Nexus pages (Equipment-EX mod 6945 posts, CET 107, Save Editor 718 posts) by browser; they returned 403 / were only in search summaries.
- Read the Steam threads directly (content gate blocks WebFetch).
- CDPR official patch notes 2.1x to 2.3x ("fixed an issue where ... save") on cyberpunk.net; the search tool never returned them.
- The CET wiki/docs and the CP2077 Discord-linked snippet lists; PCGamingWiki's page; Fandom bug pages; GameFAQs.
- CyberCAT repo's source: what it can write ("remove invulnerable flag", "create missing stats") is a ready list of editor-level faults.
- YouTube: none found; search yt-dlp metadata for "fix invisible V" titles.

## 5. Sites not reached
- https://nexusmods.com/cyberpunk2077/mods/718?tab=logs : HTTP 403
- https://forums.nexusmods.com/topic/13477339-cyberpunk-2077-clothing-mods-issue : HTTP 403
- https://forums.nexusmods.com/topic/13479099-modded-vs-unmodded-save-file-separator : HTTP 403
- https://www.nexusmods.com/cyberpunk2077/mods/18318 : HTTP 403
- https://steamcommunity.com/app/1091500/discussions/7/3875968426429938136 and .../3875967397710625305 : content-preference gate page, no thread text
- https://www.pcgamer.com/cyberpunk-johnny-blue-glitch-how-to-fix : page returned only nav/paywall, no article body
- https://github.com/CDPR-Modding-Documentation/.../README.md : HTTP 503 (raw.githubusercontent.com copy worked)
- https://wiki.redmodding.org/.../savegame-editor-cybercat : read OK; its table content was summarised only.
- YouTube, PCGamingWiki, Fandom, GameFAQs, cyberpunk.net patch notes: not read.
