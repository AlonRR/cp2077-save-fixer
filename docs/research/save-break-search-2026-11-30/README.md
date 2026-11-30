# Search for saves that mods leave broken (30 Nov 2026)

Seven agents searched the web from seven different starting points. Then the parent session read in a browser, one page
at a time, the Nexus pages behind the top leads, which the agents could not open. Each agent followed `brief.md` and
wrote one report. **Every entry is a lead, not a measured fault.** No save was downloaded. Most Nexus, Steam and Reddit
pages were closed to the agents (403s and content gates), so the column "Read" below says which leads rest on a page
someone read and which on a search-result summary only. Only a real broken save shows what is in the file
(`docs/extending.md`, "A save a player sent").

| Report | Approach |
|---|---|
| `a-players.md` | players' reports: Reddit, Steam, GOG, CD Projekt forums |
| `b-mod-authors.md` | mod authors' warnings and uninstall steps, mods made to repair saves |
| `c-format-tools.md` | save editors and parsers (CyberCAT, WolvenKit, others), their issue trackers |
| `d-game-loading.md` | how the game loads a save: size limit, version migration, unresolved records, patch notes |
| `e-frameworks.md` | how redscript, CET, Codeware, TweakXL, ArchiveXL, Equipment-EX and AMM store data in saves |
| `f-other-languages.md` | Russian, Chinese, Polish, German, French, Spanish, Portuguese, Japanese communities |
| `g-fixes.md` | backwards from the fixes players use: console commands, editor recipes, guides |

## The torso fault: another tool, and two routes to the same broken save

**Another author's fix (read in a browser, 30 Nov 2026).** Nexus mod 36271, "2.5 Invisible Torso Save Fix and Notes for
Body Modders", is by another author. It was uploaded 28 Oct 2026, six days after game 2.5 (released 22 Oct 2026), and
updated 20 Nov 2026. Its posts tab holds 121 comments and replies over two pages, many saying the fix worked. Its FPP
Body Save Fix is a Python script started from a .bat: you drop a save folder on it and it writes a new save. It is
tested on female V only. In summary, its page:
- gives the cause as characters created before 2.5, with or without mods, and says a new 2.5 game is fine;
- says its versions 1.0 and 1.1 put the wrong entry back, so the torso came back and then went again at the next mirror
  or ripperdoc visit, and that 1.2 repairs saves left that way. Which entry was wrong is not stated; reading it as the
  third-person entry is our inference;
- says a mirror visit with a body mod that still ships pre-2.5 files can drop the torso again;
- has one player reporting invisible arms with arm cyberware after an unmodded reinstall (unresolved), and one reporting
  a crash loading a save the fix wrote (no details given).

**This tool's own saves (read-only check, 30 Nov 2026, `initialBuildID` in each save's metadata).**
- The 16 broken saves this tool was built on belong to one female V **created on game 2.5**. Its body mod had been
  removed. So this break is not the before-2.5 route.
- A female V **created on 2.31** has 6 saves on 2.31 and 4 on 2.5 in the game's saves folder. None is broken; every one
  the tool reads is healthy, and one is refused for a size mismatch. So "every character made before 2.5" is not the
  whole story either.

There are two reported routes to the same break: removing a body mod, seen here, and a character made before 2.5,
reported by the other author. Whether this tool takes saves that the other tool's 1.0 or 1.1 wrote is untested. If they
put the third-person torso entries in `FPP_Body`, that is a shape this tool fixes. If the shape is anything else, the
tool refuses it.

**Why it was not found before this tool was built (checked in the session transcripts, 30 Nov 2026).** The fault was
diagnosed in another project on 28 Nov 2026, after three web searches (standard mode) for the symptom. None named game
2.5, and one named patch 2.01. Their results were older pages: Nexus posts tabs of mods 2675, 3725, 1367, 19818, 669 and
3890, Steam threads, a PC Gamer article. 36271 was in none of them. A helper read two Steam threads, and the work moved
to reading the save itself. On 30 Nov this session ran four more searches before the release; none returned 36271. Nobody
searched Nexus itself, by its own search or newest uploads, and Nexus pages return 403 to the agents' fetch tool, so a
search engine was the only route. Of the 102 searches the seven agents ran, 3 returned 36271: a Chinese query, and two
long queries naming "after uninstalling" with a list of symptoms. Our reading, not measured: the search engine ranked older,
much-linked pages first, and 36271 was a month old.

**Nexus's own API finds it at once (30 Nov 2026, after the search).** The public mod search
(`https://api-docs.nexusmods.com/`, `POST /v3/mods/search`, no key needed) matches words of mod names. Sorted newest
first in Cyberpunk 2077, `torso` returned 5 mods with 36271 first, `save fix` returned 6 with 36271 among them, and
`invisible` returned 15 with 36271 and 30874. `docs/extending.md` now uses it.

The word `save` matched 384 mods; the newest 100 were read by name and summary. Leads among them, from names and
summaries only (no page read):
- **39327, Enemy 's HackReveal Save Fix** (22 Nov 2026; description read through the API). A 2.5 game bug, on vanilla
  games too, by its account: an enemy netrunner's Reveal Position leaves the status effect
  `AIQuickHackStatusEffect.HackReveal` on V after combat, every later save stores it, and on load the game waits for
  that netrunner, never finishes loading, and closes after about 2 minutes. The mod removes the effect in game before
  saving, and says it cannot repair a save that already freezes, because that save never loads. A tool working on the
  file could, by removing the stored effect; which node holds it is not stated.
- **36665, NMST Modded Save Cleaner** (31 Oct 2026; description read through the API): 2.5 tags a save "modded" once it
  is played with mods, and keeps a hidden "sticky" flag inside `sav.dat` that tags it again at the next save, so the tag
  stays after the mods are gone. That app clears both, with a backup. 35867, Modded Save Loading Screen Fix
  (25 Oct 2026), is about the same tag.
- Save editors updated for 2.5, whose code may name the nodes behind other faults: 37704 (CyberCAT-SimpleGUI build),
  36532 (CyberCAT Reloaded), 35774 (Night City Save Editor).
- 38517: clean, unmodded saves of acts 1 and 2, every lifepath, male and female (15 Nov 2026). Healthy saves from
  another player's game, to check that the tool calls them healthy. Downloading any needs the user's yes.

**Earlier, before 2.5.** Nexus mod 30874, by another author, uploaded June 2026, so before 2.5 (read in a browser). It
covers an invisible body in first person, and "weird eyes", after body mods were changed or removed, male and female.
Its fix loads a lifepath's default appearance preset with the CyberCAT editor, which replaces V's whole look; players
say it also set their equipped gear to the lowest quality. Players there also report that turning AMM's "Invisible V"
option on and then off brings the body back.

## Leads for new faults, best first

"Read" means a person or agent read the page; "snippet" means only a search-result summary was seen.

| Lead | Sources | Read | Persists in the save | In reach of a file tool |
|---|---|---|---|---|
| **Equipment-EX** outfits left in the save: V naked, or a removed suit still shown in first person. The modding wiki's fix is CET `EquipmentEx.DeleteAllOutfits()` before removal. The mod's own page (read) gives no uninstall step; it says it converts the wardrobe at first launch | wiki, b, e, g | wiki read; mod page read | stated by the wiki | probably; no source names the node |
| **Weather mods** (Nova City 2, Enhanced Weather): a modded weather state stays, and the save won't load without the mod | wiki, a, b, c, d, g | wiki read | stated | plausibly (reset to a game weather id); node not named |
| **Clothing items of removed mods** (TweakXL records) still equipped or in the wardrobe, drawn invisible; Codeware issue #10 | f (Russian), d, e | Russian thread and issue title read | reported | plausibly (drop records with unknown ids) |
| **Invisible first-person legs or thighs** after a body mod was removed; fixed by importing fresh appearance data with an editor | f (Chinese) | read | reported | likely: the same node as the torso fault |
| **Stuck quest counter, Letter of the Law** (game bug, since launch and in 2.5): the job waits for the laptop mail's read count to be exactly 1, and reading it again pushes it past 1 | b, g; Nexus 36184 | mod page read | yes | yes for this one value; mod 36184 fixes it in game. Which fact holds it is snippet only |
| **Invisible arms with arm cyberware**, unmodded | Nexus 36271 posts | read | unknown | unknown; would need a save |
| **Saves that won't load without the mod** (New Game Plus - Native, Immersive Rippers). Mod Remover's page (read) calls it "extremely rare" and says reinstalling the mod makes the save load, with nothing lost | wiki, a, b; Nexus 8597 | wiki and 8597 read; NG+ page read (no warning found on it) | stated | unlikely or unknown |
| **Save editors' own damage** (stats, flags, gear quality) | c, g; 30874 posts | partly read | yes | case by case |

Not faults of the save, so not this tool's: the 8 MB size limit of 2020 and the PS5 corruption (both unrecoverable), a
DLC mismatch, mod-file conflicts and stale archives (they go when the files go), the 2.0 "blue lines" effect (cleared by
the next save). Redscript's persistent fields are erased at the next save made without the mod, says the redscript
wiki, so they leave nothing to repair; one Nexus comment says otherwise.

## Sites not reached

Every failure the agents reported, and what the parent session retried:

| Site | How it failed | Retried |
|---|---|---|
| reddit.com | refused by the agents' fetch and search tools | refused in Chrome too ("not allowed due to safety restrictions") |
| nexusmods.com mod pages and forum topics | HTTP 403 for the agents | read in Chrome: 36271 (both pages of posts), 30874 (posts), 6945 (page and posts), 15043, 36184, 8597. Not retried: the forum topics, AMM, ArchiveXL, the weather mods' pages |
| steamcommunity.com threads | an age or content gate with no thread text | one thread tried in Chrome; it redirected to the forum index. The thread number came from a search summary, so it may be wrong rather than gated |
| Steam China thread | a content-filter notice, no posts | no |
| forums.cdprojektred.com | the search page loaded empty | no |
| gog.com forum | not fetched | no |
| tweaktown.com | HTTP 403 | no |
| PC Gamer articles | navigation only, no article text | no |
| github.com blob pages | HTTP 503; the raw copies worked | no |
| AMM issues on GitHub | 404 (a guessed repository path) | no |
| wiki.cybermods.net | TLS certificate error | no |
| two redmodding wiki pages (CET core mods, save files) | 404, moved | no |
| Bilibili, NGA, Tieba, 5ch, CD Projekt's Polish forum, cdaction | never surfaced by search, not tried | no |
| YouTube, PCGamingWiki, Fandom, GameFAQs, cyberpunk.net patch notes | not tried | no |
| Discord servers | not tried | no |
