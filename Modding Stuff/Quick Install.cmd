@echo off
rem Puts your current mod changes into the game (close the game first). About a minute or two.
rem Rebuilds only the mod selection you play with (the one picked in Start-Set-Mods). Also run it when Start-Set-Mods says
rem "This mix of mods is not built yet": it builds the mix you picked.
rem Optional: name the mods you changed, e.g.  "Quick Install.cmd" vintage_bt15 updated_fighters
if "%~1"=="" (
  python -E -X utf8 "%~dp0tools\mod_pipeline\quick_install.py" --changed all
) else (
  python -E -X utf8 "%~dp0tools\mod_pipeline\quick_install.py" --changed %*
)
pause
