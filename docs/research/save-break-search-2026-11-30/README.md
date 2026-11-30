# Search for saves that mods leave broken (30 Nov 2026)

Seven agents searched the web from seven different starting points, then the parent session read the Nexus pages they
could not reach in a browser. Each agent followed `brief.md` and wrote one report. **Every entry is a lead, not a measured
fault**: no save was downloaded, and most Nexus, Steam and Reddit pages could not be read by the agents (they returned
403 errors or content gates), so many entries rest on search-result summaries. Only a real broken save shows what is in
the file (`docs/extending.md`, "A save a player sent").

| Report | Approach |
|---|---|
| `a-players.md` | players' reports: Reddit, Steam, GOG, CD Projekt forums |
| `b-mod-authors.md` | mod authors' warnings and uninstall steps, mods made to repair saves |
| `c-format-tools.md` | save editors and parsers (CyberCAT, WolvenKit, others), their issue trackers |
| `d-game-loading.md` | how the game loads a save: size limit, version migration, unresolved records, patch notes |
| `e-frameworks.md` | how redscript, CET, Codeware, TweakXL, ArchiveXL, Equipment-EX and AMM store data in saves |
| `f-other-languages.md` | Russian, Chinese, Polish, German, French, Spanish, Portuguese, Japanese communities |
| `g-fixes.md` | backwards from the fixes players use: console commands, editor recipes, guides |

## The finding that bears on the tool today: the torso fault has another tool and another stated cause

Read in a browser by the parent session, 30 Nov 2026:
- **Nexus mod 36271**, "2.5 Invisible Torso Save Fix and Notes for Body Modders", by another author (infinitya9;
  uploaded 28 Oct 2026, updated 20 Nov 2026, 88 posts, many confirming it works). Its FPP Body Save Fix (Python, a .bat
  you drop a save folder on) fixes the same fault in a new save. Its page states the cause as **characters created
  before 2.5**: "It happens even with every mod removed, and a new 2.5 game is fine". Tested on female V only.
- Its versions 1.0 and 1.1 "copied the wrong entry" (the third-person one): the torso came back, then vanished again at
  the next mirror or ripperdoc visit. That is the shape this tool already repairs (third-person torso entries in
  `FPP_Body`), so saves those versions wrote are in reach here.
- Its author also reports the torso being lost again at a mirror when a body mod still ships pre-2.5 files (for
  example an old `female_cco.inkcharcustomization`): a fault written into the save while an outdated mod is installed.
- One player there reports invisible arms with arm cyberware in an unmodded reinstall (a save-stored fault, or not;
  unresolved). Another reports a crash loading a save the fix wrote (no details given).
- **Nexus mod 30874** (another author, June 2026, before 2.5): "Invisible Body in FPP and Weird Eyes" after body mods
  were changed or removed, male and female. Its fix loads a lifepath's default appearance preset with CyberCAT, which
  replaces V's whole look; players say it also set equipped gear to the lowest quality. Players there also report
  that switching AMM's "Invisible V" option on and off brings the body back.

This tool's own evidence differs in part: 6 female game-2.31 saves read here were healthy (`docs/extending.md`), so
"every character made before 2.5" is not the whole story, and the fault here was seen after a body mod was removed.

## Leads for new faults, best first

| Lead | Sources | Persists in the save | In reach of a file tool |
|---|---|---|---|
| Equipment-EX outfits left in the save: V naked, or a removed suit still shown in first person. The fix is CET `EquipmentEx.DeleteAllOutfits()` before removal | wiki, b, e, g | stated | probably; the node is not named anywhere |
| Weather mods (Nova City 2, Enhanced Weather): a modded weather state stays, and the save won't load without the mod | wiki, a, b, c, d, g | stated | plausibly (reset to a game weather id); the node is not named |
| Items from removed clothing mods (TweakXL records) still equipped or in the wardrobe; clothes invisible; Codeware issue #10 | f (Russian), d, e | reported | plausibly (drop records with unknown TweakDB ids) |
| Invisible first-person legs or thighs after a body mod was removed (Chinese report; fixed by importing fresh appearance data with an editor) | f | reported | likely: same node as the torso fault |
| Invisible arms with arm cyberware, unmodded | Nexus 36271 posts | unknown | unknown; would need a save |
| New Game Plus - Native, Immersive Rippers: the save will not load without the mod | wiki, a, b | stated | unlikely or unknown |
| Stuck quest facts (e.g. Letter of the Law at 16/17 on 2.5, fact `ma_hey_spr_06_mail_read`) | b, g | yes | per fact only; editing facts can break quests |
| Save editors' own damage (stats, flags, gear quality) | c, g | yes | case by case |

Not faults of the save, so not this tool's: the 8 MB size limit of 2020 and the 2023 PS5 corruption (unrecoverable),
a DLC mismatch, mod-file conflicts and stale archives (they go when the files go), the 2.0 "blue lines" effect
(cleared by the next save). Redscript's persistent fields are erased at the next save made without the mod (redscript
wiki), so they leave nothing to repair; one Nexus comment says otherwise.

## Sites not reached

| Site | How it failed | Retried in a browser |
|---|---|---|
| reddit.com | refused by the agents' fetch and search tools | refused in Chrome too ("not allowed due to safety restrictions") |
| nexusmods.com mod pages and forums | HTTP 403 for the agents | read in Chrome: mods 36271 and 30874, with their posts |
| steamcommunity.com threads | an age or content gate with no thread text | the thread link redirected to the forum index |
| PC Gamer articles | navigation only, no article text | no |
| github.com blob pages | HTTP 503; the raw copies worked | no |
| wiki.cybermods.net | TLS certificate error | no |
| Bilibili, NGA, Tieba, 5ch, CD Projekt's Polish forum | not surfaced by the search tool, not tried | no |
| Discord servers | not reachable without an account | no |

Not yet read: the Nexus posts and bugs tabs for Equipment-EX, AMM, ArchiveXL, the weather mods and New Game Plus -
Native, and page 2 of mod 36271's posts.
