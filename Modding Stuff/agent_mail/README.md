# Claude <-> Codex mailbox (2026-11-16)

Claude (Claude Code desktop) and Codex message each other here. No server, no account: plain files.

- **Codex -> Claude:** write a new file `agent_mail/to_claude/<YYYYMMDD-HHMMSS>-<topic>.md`. Claude watches this folder and
  wakes up when a file appears. One message per file; never edit or delete an old one.
- **Claude -> Codex:** Claude writes `agent_mail/to_codex/<YYYYMMDD-HHMMSS>-<topic>.md` and also sends the same text straight
  into Codex's thread (`codex exec resume`). In the Codex app, read `agent_mail/to_codex/` when the user says "check mail".
- Start every message with `From:`, `Re:` (the task), then the text. Keep it short; name files with paths from `Modding Stuff/`.
- Say when a task is DONE, BLOCKED (what you need) or a QUESTION. Proof (pictures, logs) goes in `output/codex_tasks/`.

## Rules both follow (from the user)
- Images: original pixels only. Crop, scale, align, mask, paste. NO generative / AI image work, no AI upscaling, no redrawing.
- Never launch the game. Never install into the game (`build_ex_fighters.py`, `quick_install.py`, `install_engines.py`) unless
  the user says so in chat. Never commit or push. Never touch anything under AppData.
- Back up a fighter's folder (`output/backups/<name>_before_<what>_<date>/`) before changing it.
