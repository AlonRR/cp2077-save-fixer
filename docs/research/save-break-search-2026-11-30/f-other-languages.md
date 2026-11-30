# Non-English communities: faults mods leave in Cyberpunk 2077 saves

## 1. Approach
WebSearch (standard, extended for niche) in Russian, Chinese, Polish, German, French, Spanish, Brazilian Portuguese, Japanese and Korean, using each language's words for save / corrupted / mod removed / invisible body / first person. About 12 searches and 6 page reads. Search is US-only and mostly returned English pages (PC Gamer, Nexus, the 2020 8 MB save-size bug news in every language). The non-English forums that surfaced were playground.ru, 233leyuan.com and a Korean DC Inside gallery. Polish, German, French, Spanish, Portuguese and Japanese searches produced nothing mod-specific: only translations of the 8 MB save-size bug (2020, fixed in 1.06, game bug, not mod) and clean-reinstall advice. Zero new fault types came from those languages in what I could reach.

## 2. Faults found (4 entries)

### F1. Bare / invisible body in first person and mirror after a body or clothing mod was removed (Chinese, Russian)
- **Symptom:** Chinese: first-person thighs missing, body "transparent" (post title "第一人称视角大腿模型消失怎么办"). Russian: first-person clothes and the mirror show a bare body although the inventory shows the clothes as equipped ("одежду от первого лица и в зеркале не видно").
- **Mods implicated:** EBBP body-shape mod removed (zh, commenter 长青诗); a 4K clothing pack and an "enlarged rear" body mod removed (ru); a Hyst NPC-beautification mod blamed for Evelyn's thighs vanishing plus crashes (zh, 清晨的雨, a different case, NPC not V); one commenter had only prerequisite/framework mods installed and still had it (半夏，蔷薇).
- **Game version:** zh thread mentions the 2.01 update ("2.01更新之前": a commenter asked whether the save was made with mods before 2.01; a new save is normal). ru thread gives no version.
- **Persists after mod removal?** Yes in both (zh: after installing and then removing EBBP; ru: deleted the mod archive folder, restored saves; after rolling back a few saves the body appeared but clothes did not render in first person). Evidence is the players' own words only.
- **What in the save holds it:** ru, **stated** by replier Devilgroup87: the save still has the deleted clothing mod equipped ("в сохранении ещё стоит удалённая одежда"). zh, **stated**: the fix is importing fresh appearance data into the old save, which points at the appearance data. **Inferred:** equipped-item records referencing missing TweakDB/archive ids (ru), and the appearance/customization node (zh), same family as our known `CharacetrCustomization_Appearances` FPP_Body fault. The zh thigh case is likely the same node losing a lower-body/legs entry rather than the torso (unverified).
- **Known fix:** zh: "Use a save editor to create a new game, export the new character appearance data, and load it into the old save. Tested working" (长青诗). Alternative: reinstall the removed mod and adjust ("笨办法" clumsy method); install a mod that fixes transparent first-person body (且听飞花落, unnamed). ru: OP found a fix: go to the wardrobe in V's room, cycle through the outfit sets, then remove everything stored there ("зайти в гардероб в комнате ви ... подергать комплекты и потом убрать оттуда все"). Others suggested rolling back to a pre-mod save, reinstalling the mod, or buying basic clothes.
- **How common:** 2 reports in these languages (zh 2026-06-05 with replies to 06-08; ru 2025-12-31).
- **Public save offered?** No.
- **Sources:** https://www.233leyuan.com/post-detail/2062746305596080128 (2026-06-05); https://www.playground.ru/cyberpunk_2077/forum/ne_progruzhaetsya_odezhda_ot_pervogo_litsa-1813587 (2025-12-31).
- **Fixable on the file?** Probably yes. The zh fix is exactly a save-data edit (appearance block replaced). For the ru equipped-clothes case, clearing or replacing equipment entries that reference missing items is plausible; moderate confidence, needs a sample save to see which node.

### F2. Wardrobe / equipped items from a removed clothing mod stay in the save (Russian)
- Same thread as F1 (ru), listed separately because the persisting data is inventory/equipment, not appearance. Symptom: items listed as equipped but not rendered. Persists after mod removal: yes (the replier says the save keeps the equipped mod item). Held by: equipment/wardrobe outfit sets, **stated** by the OP's fix (wardrobe sets cycled and emptied). Fix: wardrobe reset above. 1 report. Fixable on the file: probably (strip wardrobe/outfit-set references to unknown item ids), medium-low confidence.

### F3. Game crash on loading a save made under a mod pack, after clean reinstall (Russian)
- **Symptom:** After removing the "Cyberpunk 2.0 Remastered 1.62" mod collection and reinstalling clean, loading a save crashes the game (on pressing space at load). Game runs fine with the mod pack. Title "Крашится игра после удаления мода". Poster asks what in the save blocks a rollback to clean.
- **Mods:** the Remastered 1.62 pack (RedScript-based). **Version:** 2.0-era pack, thread dated 2023-05-14.
- **Persists after removal?** Yes (clean game still crashes with that save).
- **Held by:** unknown. Replier Vavan07 **stated** the cause is RedScript ("RedScript последнюю версию поставь. Это из-за него"), i.e. the save probably holds script-persisted data (scripted classes/ persistent fields) whose classes no longer exist. **Inferred**, consistent with the known "saves fail without the framework" behaviour. Not confirmed solved.
- **Fix:** install latest RedScript (does not remove the dependence).
- **Related, same thread family (Steam/playground):** a poster whose clean reinstall left saves unloadable was told to install RED4ext, RedScript and Cyber Engine Tweaks, and replied that just RedScript did not restore them ("не заработают") (secondary, from a search summary, not read directly). Another Steam commenter (via search summary): "When you install any mod chances are parts of it gets baked into your save permanently".
- **How common:** 1 read directly plus 1-2 via snippets. **Public save offered?** No.
- **Source:** https://www.playground.ru/cyberpunk_2077/forum/krashitsya_igra_posle_udaleniya_moda-1624892 (2023-05-14).
- **Fixable on the file?** Possibly, by stripping script-persistent nodes of unknown classes, but we do not know which nodes; low confidence without samples.

### F4. Body disappearing after game patch 2.01 (Steam, snippet only, not mod-related)
- Female V's body vanishing after 2.01, sometimes only while holding a weapon; workaround: load an earlier save, install a first-person fix mod. This is the game-update variant of F1 and probably the same save fault our tool already targets (2.5 notes say pre-2.5 characters lose torso entries). Source: https://steamcommunity.com/app/1091500/discussions/7/3875968426429938136 (seen only in search snippets; date not captured). Also the Chinese search summary quoted the Nexus "2.5 Invisible Torso Save Fix" author: "this happens in a completely unmodded game since the problem is in the save", already known in English.

## 3. Mechanisms learned
- A Nexus mod-remover page (via search summaries): "In some cases, existing savegames will not load without certain mods ... usable again once reinstalled", naming Immersive Ripperdocs as a known case. https://www.nexusmods.com/cyberpunk2077/mods/8597
- TechRadar quote from a mod author: any modification can leave referencing data in the save. (English; seen via a Chinese-language search.)
- zh forum folklore: removing a body-shape framework breaks appearance data, and the repair is re-importing appearance from a new save via a save editor. This matches the node our tool rewrites.
- Chinese guides point to Cyberpunk Save Editor (3DM, gamersky, ali213 mirrors, v0.10 / 1.6) as the standard repair tool in China, with warnings that mod-altered saves can break the editor (Bilibili article https://www.bilibili.com/opus/1039027652078338051, not opened).

## 4. Ideas not finished
- Read the zh thread's full comments (only the first page seen) and look for the exact "export appearance" steps and which editor version.
- Bilibili video/comments for "大腿消失/身体透明 存档" and 3DMGAME mod-station comments on EBBP and Hyst NPC mods; NGA forum (not reachable by search tool).
- playground.ru "Технические вопросы" board more broadly, and cyber.sports.ru blogs; Steam threads in Russian/Chinese language locales (page body did not load).
- Polish CDP forum / cdaction / gry-online threads: search engine gave nothing; need site-internal search.
- DC Inside (Korean) gallery: one unanswered post, a plastic-surgery NPC (Alex) mod making an NPC invisible; not a save fault.

## 5. Sites not reached
- https://steamcommunity.com/app/1091500/discussions/7/601890191585734967?l=schinese : page loaded but the thread body was absent (content-filter notice, JS-rendered).
- Not tried or not surfaced: bilibili.com opus 1039027652078338051 (not fetched), NGA, Baidu Tieba, 5ch, forum.cdp / cdaction, gamestar forums (search returned nothing relevant; no direct failure, no fetch attempted).
- gall.dcinside.com/m/cyberpunk2077/300471 loaded, but was a mod index, not on topic.
