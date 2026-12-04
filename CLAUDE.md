# CLAUDE.md

Read `docs/brief.md` first: it is this repo's goal, scope and the facts so far. The user-level rules apply (open items at the end of
every reply, question IDs, commits as `type(scope): summary`, Gitea only, test-first).

- **GitHub pushes have standing approval** (the user, A59, 2 Dec 2026): this repo's `main` and its release tags go to
  the public `github` remote after Gitea, by fast-forward only, never forced, always through the secret gate.
- **Never commit a save file** (`sav.dat`, metadata, screenshots): saves hold personal play data. Tests build synthetic saves.
- **Never write into a save folder in place without a backup**, and never while the game is running.
- **It is a save fixer, not a torso fixer** (the user, 30 Nov 2026): names, pages and the tool's own text present a fixer
  for saves that removed mods left broken, and list the invisible torso as the first fault it fixes, not as its name.
- **New save breaks come from players' reports** (the user, 30 Nov 2026): GitHub issues (the `broken save` form) and the
  Nexus page's Bugs tab. Asking for broken saves stays visible in the tool's output, the README, the Nexus page and the
  release readme. A reported save is fixed by making its fix part of the tool (a known.py entry or a rule, with a test
  built from a synthetic copy of its shape), never by a one-off edit: `docs/extending.md`, "A save a player sent".
  The player's save itself is never committed.
- **Every save is the aim, not just a female V's** (the user, 30 Nov 2026): male V and any body or game version are in
  scope. A body or shape is still fixed only once a save of it has been measured and a fixed copy loaded in game
  (`docs/extending.md`); until then it is refused and asked for.
- **Nexus through its API** (the user, 30 Nov 2026): read and search Nexus with `https://api.nexusmods.com/v3`
  (`https://api-docs.nexusmods.com/`), not the browser, where the API offers it.
- **A release needs a played fix, not a loaded one** (the user, D69 (a), 4 Dec 2026, after 0.3.0 shipped a fix whose
  output crashed about 20 s into play): each fix a release carries is played in game for about 10 minutes on a save it
  wrote, recorded in `docs/findings.md`, and release text says "checked in game" only where such a record exists. The
  play is driven by script or agent input, never by the user's own play.
- **A game bug that leaves a save broken is in scope too** when only a fix to the file can repair it (the user, D29 (a),
  30 Nov 2026): first the 2.5 save that hangs on the loading screen with a stuck HackReveal effect, once a player sends
  one (`docs/research/save-break-search-2026-11-30/README.md`).
