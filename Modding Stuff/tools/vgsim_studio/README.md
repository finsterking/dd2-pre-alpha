# vgsim Studio

A window for vgsim, our own Vanguard rules engine: matchups between any two decks, card checks, a card lab, AI duels and
every vgsim command. Every run becomes a report that Claude can read and answer.

**Open it:** double-click `Modding Stuff/vgsim Studio.cmd`.
- Nothing in the game or in `mods/` is changed.
- It only reads the deck library and the card data.

## Pages

| Page | What it does |
|---|---|
| Home | What vgsim is, how it works, the engine version, card count, mods and latest reports. |
| Matchups | Any two decks (your DD2 library, CPU decks, deck lists), played by the Simple AI, Random or the game's CPU AI. N fights, win rates, how fights end, the abilities used most, and a **Watch** button on every fight (the fight viewer). |
| Card Check | **Scenario test**: every ability forced on a board that meets its conditions, compared with the text; documented approximations (a spec `_close` note) are shown apart from real problems. **Must-not-fire**: each ability on a board where it must NOT happen (LB one damage short, wrong clan, wrong zone, a unit the trigger does not name). **Deep hunt**: thousands of checked fights per deck. **Mirror audit**: where vgsim's meaning of each code comes from. **Text check**: rows against printed text. |
| Card Lab | Search any card: art, abilities with keyword badges, the latest scenario and hunt result per ability, **Force-test**, **Watch it fire**, **Ask Claude**. |
| Reports & Claude | Every run, newest first, filterable. Read it, open its viewers, add a note and **Send to Claude**. Claude's answer appears on the report. |
| AI Lab | AI duel: the game's CPU AI against vgsim's Simple AI on the same CPU deck. The roadmap: lookahead player, coach, AI mod. |
| Console | Every vgsim command with its options, the output, and the files it wrote. `autoplay` is left out on purpose: it starts the game. |

## How it is built

- `vgsim_studio.pyw`: the native window (pywebview, WebView2). It starts the server on a free local port, opens fight viewers in their own windows and copies to the clipboard. Closing it stops the jobs it started.
- `studio_server.py`: a local web server on 127.0.0.1 only. `POST /api/<method>` (JSON) and `GET /files?path=` serve the report and run folders only. It also runs the jobs (subprocesses), keeps the reports and writes `INBOX.md` and `FOR_CLAUDE.md`. Run it alone with `python -E -X utf8 studio_server.py --port 8791` and open the address in a browser.
- `studio_worker.py`: the heavy jobs in their own process: matchups (any deck source), replaying one fight for the viewer, hunts into the report folder (always fresh), and scenario tests.
- `ui/`: index.html, app.css, app.js. No libraries and no internet.
- vgsim itself is used as-is:
  - CLI commands: `python -E -X utf8 -m vgsim ...`;
  - functions: `runner.play` / `agents_for` / `game_seed`, `viewer.write_viewer`, `decklists.library_decks` / `all_lists` / `load`, `hunt.run_all(out=...)`, `scenario.run_all(out=...)`, `art.Art`.

## Reports and Claude

Every job gets `Modding Stuff/vgsim_reports/<YYYYMMDD_HHMMSS>_<kind>/`:
- `spec.json`: the settings;
- `meta.json`: status, times, summary, sent / note;
- `report.md`: what to read;
- `result.json`: the data the window draws;
- viewer pages (`view_NNNN.html`) when a fight was watched.

Index files:
- `INBOX.md`: every report, newest first, with its status (NEW / SENT TO CLAUDE / ANSWERED).
- `FOR_CLAUDE.md`: every report the player sent, with the player's note and the path to answer to.

Claude's side:
1. When the player says they sent something, or asks to check vgsim or Studio, read `FOR_CLAUDE.md` (newest last).
2. Read each unanswered entry's `report.md` (and `result.json` when needed) and act on the note: explain, fix the card, rebuild, and so on.
3. Write the answer to `claude_reply.md` in that report's folder. Studio shows it on the report under "Claude's answer" and marks the report ANSWERED.

"Ask Claude about it" in the Card Lab makes a `question` report with the card's abilities and test results and sends it at once.

**Automatic delivery (hook).** `I:/Dear Days 2 Modded/.claude/settings.local.json` runs `claude_inbox_hook.py` on two events:
- **SessionStart**: lists every sent, unanswered report.
- **UserPromptSubmit**: only reports sent since the last announcement. A report sent again counts as new. Messages from other Claude sessions are skipped.

The script adds the list to Claude's context, so nothing has to be pasted.
- What was already announced is kept in `vgsim_reports/.claude_announced.json`.
- The settings file is personal (git-ignored) because it holds this PC's paths.
- To turn the hook off, delete the two entries in that file.
