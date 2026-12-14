@echo off
rem Adds every deck list in the decks folder to the game (close the game first). Edit or add .txt lists there.
python -E -X utf8 "%~dp0tools\deck_import\vintage_decks.py" %*
pause
