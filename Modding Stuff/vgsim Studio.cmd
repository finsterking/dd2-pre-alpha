@echo off
rem Opens vgsim Studio: matchups, card checks, the card lab, AI duels and every vgsim command in one window.
rem Reports land in Modding Stuff\vgsim_reports (Claude reads INBOX.md and FOR_CLAUDE.md there).
start "" pythonw -E -X utf8 "%~dp0tools\vgsim_studio\vgsim_studio.pyw"
