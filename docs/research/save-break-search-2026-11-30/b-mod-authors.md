# Report b: what mod authors warn about (Nexus Mods, RED modding wiki)

## 1. Approach
- About 25 WebSearch calls (standard and extended) and about 14 WebFetch calls, one page at a time.
- **Nexus Mods blocked every direct fetch (HTTP 403)**, for mod pages, Posts tabs and the forums. Nexus content below therefore
  comes only from **search-result snippets**, quoted second-hand. I never saw a full Nexus page. Treat every Nexus-derived item as
  "snippet only, re-verify".
- Pages I could read in full: the RED modding wiki troubleshooting guide (wiki.redmodding.org) and its CyberCAT page, the
  `raw.githubusercontent.com` copy of the same guide, dtgre.com, crashmods.com.
- Steam discussion pages are JS shells (no thread text). PC Gamer returned only navigation.
- Honest outcome: authors' warnings found are few and concentrated on a handful of mods. I found **no** author warning for body
  replacers, AMM, Virtual Atelier, CCXL/character creators, cyberware capacity, perk/attribute, romance/quest or apartment mods.
  Absence of a result here is weak evidence, because I could not read the mod pages themselves.

## 2. Faults found

Persistence column key: yes / no / unknown. "stated" = a source says it; "inferred" = my reasoning.

### F1. Weather mods leave a non-vanilla weather state in the save (Nova City 2, Enhanced Weather)
- **Symptom:** the save will not load, or crashes on load, once the weather mod is removed.
- **Mods:** Nova City 2, Enhanced Weather (custom weather states). Versions not given.
- **Game version:** not stated (guide is current for 2.x).
- **Persists after removal?** Yes, stated: "The weather needs to be one available in the vanilla game before it can load without
  these mods." Re-enabling the mod lets the save load.
- **What holds it:** the active weather state in the save (stated in effect; node name not given). Inferred: a weather-system
  node holding a custom weather id that does not exist in vanilla TweakDB / weather data.
- **Fix:** reset the weather to vanilla with the mod's own reset option, save, then disable. If the save no longer loads, re-enable
  the mod until it does.
- **How common:** one authoritative documented entry (wiki), plus crashmods.com repeating it. No separate player reports seen.
- **Public save offered:** none seen.
- **Sources:** https://wiki.redmodding.org/cyberpunk-2077-modding/for-mod-users/user-guide-troubleshooting (read 30 Nov 2026);
  https://raw.githubusercontent.com/CDPR-Modding-Documentation/Cyberpunk-Modding-Docs/main/for-mod-users/user-guide-troubleshooting/README.md;
  https://crashmods.com/guides/removing-mods-cyberpunk-2077-save/ (secondary, cites nothing).
- **Fixable on the file?** Plausible, medium-low confidence. A tool would have to find the weather-state record and set it to a
  vanilla id. Needs a sample save made with the mod to know the node.

### F2. New Game Plus - Native: saves cannot load without the mod
- **Symptom:** save will not load with the mod removed.
- **Mods:** New Game Plus - Native.
- **Persists?** Yes, stated: "You cannot load a save that was made with this mod without this mod enabled."
- **What holds it:** not said. Inferred: custom records or items/progression state written into the save that vanilla cannot read.
- **Fix:** keep the mod enabled. No removal route is documented.
- **How common:** one wiki entry. crashmods.com says removal is "risky" without detail.
- **Sources:** same wiki page as F1; crashmods link above.
- **Fixable on the file?** Unknown. Without knowing what it writes, a tool cannot say. Low confidence.

### F3. Immersive Rippers / Immersive Ripperdocs: removing the mod mid-save crashes loading
- **Symptom:** save crashes on load (or will not load) after the mod is deleted. The Nexus Mod Remover page (mod 8597, snippet) calls
  it "the only mod known" to make existing saves fail without it, and says reinstalling restores the save with no data lost.
- **Mods:** Immersive Rippers (also "Immersive Rippers Dogtown" archive `ImmersiveRippersDogtown.archive`, per a snippet of mod 7064).
- **Persists?** Yes, stated.
- **What holds it:** not stated. Inferred: the mod places or converts ripperdoc NPC entities/world state near the ripperdocs, and
  the save serialises those entities (hence "save more than 100 m from a Ripperdoc").
- **Fix (stated):** save more than 100 m away from any Ripperdoc, then delete `ImmersiveRippers.archive` from `archive\pc\mod`.
- **How common:** documented by the wiki, the Mod Remover page and the mod's own pages (two snippets of mod 7064 Posts advice
  "+100 m"). Separate player reports not seen.
- **Sources:** wiki page above; https://www.nexusmods.com/cyberpunk2077/mods/8597 (snippet only);
  https://nexusmods.com/cyberpunk2077/mods/7064 and ?tab=posts (snippet only).
- **Fixable on the file?** Plausible: strip serialised entities that reference the missing archive. Needs a sample save; a tool
  must not drop real ripperdoc state. Medium-low confidence.

### F4. Equipment-EX: V stays naked in first person (outfits stored in the save)
- **Symptom:** V's first-person body is naked or missing clothes even after changing gear.
- **Mods:** Equipment-EX (psiberx), with TweakXL. Possibly combined with body mods (the first-person torso issue is the same
  symptom class as our known fault).
- **Persists after removal?** Partly. The wiki fix is run with the mod installed, then uninstall.
- **What holds it:** stated: Equipment-EX keeps saved outfits in the save (the wiki fix deletes them via a CET command).
  Node name not given.
- **Fix (stated):** In CET console: `EquipmentEx.DeleteAllOutfits()`, save and quit, uninstall Equipment-EX files and TweakXL; once V is
  no longer naked, reinstall. Generic "still naked" fix: go to the vanilla wardrobe in the apartment, create and equip any outfit,
  unequip it, save and reload.
- **How common:** one wiki entry, plus a Steam thread (not readable) where taking all clothes off, saving and reloading fixed it.
- **Sources:** https://raw.githubusercontent.com/CDPR-Modding-Documentation/Cyberpunk-Modding-Docs/main/for-mod-users/user-guide-troubleshooting/README.md;
  https://www.nexusmods.com/cyberpunk2077/mods/6945?tab=posts (snippet: "after uninstalling EQEX all clothes were back in all saves").
- **Fixable on the file?** Plausible: delete the saved-outfit records. Medium-low, needs a sample.

### F5. Persistent "relic glitch / blue lines" after the Johnny conversation (game 2.0 bug; fix mods used as one-shot save cleaners)
- **Symptom:** blue-line screen glitch / "Johnny vision" stuck on after the Automatic Love conversation; corrupts the state in older saves.
- **Mods implicated:** none caused it (game bug in 2.0). **Glitch BeGone** (Nexus 9219, inferred match) and **FX Begone** (9209) are the
  fix tools.
- **Game version:** 2.0; CDPR's 2.01 was said to fix new occurrences but "won't fix saves corrupted before".
- **Persists after the fix mod is removed?** Yes, in the good sense: the page's routine is install mod, load save, make a new save,
  quit, uninstall mod, load newest save. The state is cleared in the save and stays cleared. One thread says it did not work
  for a poster via Vortex/manual.
- **What holds it:** a persistent relic-glitch effect/state in the player or world state. Node name not given. Inferred: a status
  effect or quest fact stored in the save.
- **How common:** several reports (Steam threads, PC Gamer article, digistatement, gamerevolution), roughly Sept-Oct 2023.
- **Sources:** https://nexusmods.com/cyberpunk2077/mods/9219 (snippet); https://www.pcgamer.com/cyberpunk-johnny-blue-glitch-how-to-fix (not readable);
  https://digistatement.com/cyberpunk-2077-2-0-relic-malfunction-or-distorted-relic-glitch-is-there-any-fix-yet (not read).
- **Fixable on the file?** Probably, but the fix mods clear the effect live, so the stored form is unknown. Medium-low; this is a
  game fault, not a mod fault, so it may be out of scope.

### F6. Letter of the Law: cyberpsycho quest stuck at 16/17 (game 2.5 bug)
- **Symptom:** job stays on "Search the area for clues" after killing the cyberpsycho and taking the shards; Regina's questline at 16/17.
- **Mods:** none caused it (game). Fix mod "Letter of the Law - Cyberpsycho Quest Fix" (redscript, Nexus 36184).
- **Game version:** 2.5.
- **Persists?** Yes. The mod "may help some already-stuck saves", others stay stuck.
- **What holds it:** stated: quest fact `ma_hey_spr_06_mail_read`. A player set it to 0 with CyberCAT-SimpleGUI; one player reported
  equipment downgraded to Tier 1 afterward.
- **How common:** one article (1-2 Nov 2026). Reports of "some saves stay stuck".
- **Public save offered:** none seen.
- **Source:** https://www.dtgre.com/2026/11/cyberpunk-2077-letter-of-the-law-bug-laptop-fix.html (read 30 Nov 2026).
- **Fixable on the file?** Yes in principle: a quest-fact write. Wiki warns quest-fact edits can brick saves and the editor does not
  edit quest state. Medium confidence; not a mod fault.

### F7. Vehicle mods: empty garage on uninstall
- **Symptom:** garage empty after uninstalling.
- **Mod:** snippet text came from a result titled "Improved Vehicle Persistence" (Nexus 12812). A later search said the same sentence
  ("Not following these instructions will leave you with an empty garage upon uninstalling this mod") may belong to a *different*
  mod by the same author. **Attribution unconfirmed.**
- **Persists?** Reversible, per snippet ("the damage can be reversed").
- **What holds it:** stated in effect: a vehicle-persistence record. Command not seen.
- **Source:** https://www.nexusmods.com/cyberpunk2077/mods/12812 (403; snippet only).
- **Fixable on the file?** Unknown; need the page text first.

### F8. Quest-trigger fixes that retro-fix saves (Dogtown, Spellbound)
- **Mods:** Quest Trigger Fixes (Nexus 17980, 1.0, 27 Dec 2024, game 2.21; needs CET, ArchiveXL); Dogtown Stadium Garage fix (18318;
  ArchiveXL, Codeware, TweakXL) with a retro fix for saves already in that state.
- **Game faults:** conversation stuck in Dog Eat Dog; various quests bugged in latest patch.
- **Persists?** Yes (the fix is needed on existing saves); 17980 works only if prerequisite quests are not yet completed.
- **What holds it:** quest/world state. Not named.
- **Sources:** https://nexusmods.com/cyberpunk2077/mods/17980, https://www.nexusmods.com/cyberpunk2077/mods/18318 (snippets).
- **Fixable on the file?** Unknown. Each is a distinct quest-state fault; useful as a catalogue of faults, not yet specified.

### F9. Invisible torso / invisible body in first person (our known fault, and neighbours)
- Search snippets show a Nexus page titled "**2.5 Invisible Torso Save Fix and Notes for Body Modders**" (mod 36271, Posts tab). Its
  author (snippet) says the missing part is stored **in the save itself, not in the mod files**, so it persists in an unmodded game,
  and the fix makes a repaired copy as a new save. This may be our own page (the repo notes record a renamed Nexus page); I cannot
  confirm. Do not count it as independent.
- Also "**Fix for the Invisible Body in FPP and Weird Eyes**" (Nexus 30874, Posts tab, snippet): a commenter says the CET Tools tab
  "Invisible V" checkbox restored skin; another says it did not fix invisible arms on an Angel body; another says the save editor may not
  be tuned to 2.5 saves.
- Steam: after patch 2.01, female V body disappeared; workaround: switch body gender in appearance, save, switch back, save. Another
  fix: change anything at a ripperdoc, save, quit to desktop, reload. Both are about saved appearance state (inferred).
- Non-save causes seen (not ours): archive conflicts such as `zz_FacialCustomizationFix_UniqueVRig_xBaebsae` and
  `00_Framework_Unique_V_Body_Shape_jb_tpp_mod_patch.archive`; removing the archive fixes it (mod-file fault).
- **Sources:** https://www.nexusmods.com/cyberpunk2077/mods/36271?tab=posts, https://www.nexusmods.com/cyberpunk2077/mods/30874?tab=posts
  (snippets only); https://forums.nexusmods.com/topic/13477339-cyberpunk-2077-clothing-mods-issue (not readable).
- **Fixable on the file?** The gender-toggle workaround implies the appearance node is rewritten when the game saves; the toggle
  fix is itself evidence the appearance data is where the fault lives (inferred). Worth testing as a second variant of the same fault:
  a tool that reproduces the toggle's effect on the node.

### F10. Unspent-points mods (perk/attribute/relic)
- A Nexus mod (snippet, id unclear) removes unspent attribute, perk or relic points "added through console commands or other mods".
  Another mod's page warns an attribute drop can block access to a perk to refund; its author suggests refunding perks and saving
  before install. A respec mod resets perks when an attribute is downgraded and restores the points.
- **Persists?** Yes (points live in the save), but no one says a removed mod leaves them broken. No removal fault established.
- **Fixable on the file?** Possibly (a points counter), but it is a feature, not a fault. Low priority.

### F11. Save bloat from install/remove cycles (weak)
- A search snippet attributed to a RED modding save-tip page says certain mods can leave a save bloated, and repeatedly installing and
  removing clothing mods "can create permanent bloat, a few Kb at a time", with trouble above 12.2 MB. I could not find the page or
  confirm the 12.2 MB figure. Another Nexus-forum snippet says removing a mod mid-game can leave scripts orphaned and bloat the save.
  The 2020 8 MB corruption bug was a game bug (fixed in 1.06; old corrupted saves not repaired).
- **Persists?** Plausible. **Fixable on the file?** Possibly (orphaned nodes). **Reliability: low, unsourced.**

### F12. Generic claims (secondary, unsourced)
- gamerguru.blog and Steam posters say script-heavy mods leave "persistent data traces" or "baked in" changes. A Steam poster's workaround:
  reinstall the mod, load, save, remove. crashmods.com says texture/model/number mods are usually safe to remove and script mods that
  write data are not. No specific mod or node named; treat as leads only.

## 3. Mechanisms learned
- Stated: "Some mods store data in save files. Removing those mods may lead to your save game crashing until you install them again."
  The wiki still says saves "are fine, even if they don't load right now": the fault is a missing dependency, not corruption. Source: wiki user-guide-troubleshooting.
- The wiki lists only four mods as needing a save-side cleanup before removal: New Game Plus - Native, Nova City 2, Enhanced Weather, Immersive Rippers.
  It also asks users to report any other mod that "corrupts save games until it is installed again". So the authoritative list is short.
- CyberCAT wiki page: quest state is not editable with the save editor; quest-fact edits are "an excellent way to brick your savegame
  forever"; the appearance editor is disabled (only gender and voice tone edit); item addition is unreliable. Source:
  https://wiki.redmodding.org/cyberpunk-2077-modding/for-mod-creators/modding-tools/savegame-editor-cybercat (read 30 Nov 2026).
- The Equipment-EX fix shows an item-mod stores its own records (outfits) in the save and ships a console command to purge them.
- The "load with fix mod, save, uninstall fix mod" routine (F5) shows the game re-serialises the cleaned state on save; a file tool
  can plausibly emulate it. Stated by the Nexus page snippet.
- Nexus Mod Remover (8597, snippet): "in some cases, existing savegames will not load without certain mods", and "if mods have secretly
  messed up something, the damage shows up once the mod is removed".
- The wiki says "Don't worry about your save games": removing a script-framework mod (redscript, TweakXL, ArchiveXL, CET) is not
  listed as save-breaking, but it states nothing either way.

## 4. Ideas for further search (not finished)
- Read Nexus pages directly (the parent session's browser): Mod Remover 8597 (full list), Immersive Rippers 7064, Equipment-EX 6945 posts,
  AMM 8595 docs/posts, Virtual Atelier, 36271 and 30874 posts, 12812 and 4034 descriptions, 9219, 36184, 17980 sticky, 718 (CyberCAT) changelog.
- Steam threads 599648768444397484, 7098294290821755603, 4349990283301471212, 3875968426429938136 (gender toggle after 2.01) need a JS browser.
- Reddit r/cyberpunkgame and r/cyberpunkmods for "save fix", "removed mod", "T-pose", "stuck in vehicle". Not searched.
- Specific mods not covered: CCXL / "Appearance Change Unlocker" / Character Preset Manager (uninstall leaves nothing known), Virtual Atelier,
  cyberware capacity and "Cyberware EX", Vehicle Summon Tweaks, Phantom Liberty-era apartment/quest mods, romance mods.
- The wiki guide's last 2,591 characters were not read (offset 100000).
- GitHub issue trackers: psiberx/cp2077-equipment-ex, MaximiliumM/appearancemenumod, psiberx/cp2077-archive-xl, psiberx/cp2077-tweak-xl.

## 5. Sites not reached
- nexusmods.com/cyberpunk2077/mods/8595, 8597, 12812, 30874 and 9219, plus forums.nexusmods.com topics 13467437 and 13479099: HTTP 403 Forbidden (blocked for bots).
- https://github.com/CDPR-Modding-Documentation/Cyberpunk-Modding-Docs/blob/main/for-mod-users/user-guide-troubleshooting/README.md: HTTP 503 (raw.githubusercontent.com copy worked).
- steamcommunity.com discussions 5514142829700522195 and 4349990283301471212: page returned only the site shell, no thread text (needs JavaScript).
- pcgamer.com/cyberpunk-johnny-blue-glitch-how-to-fix: only navigation and ads came back, article body not delivered.
- The Nexus Posts tabs for 6945, 7064, 3725, 2675, 10090: seen only as search snippets, never fetched.
