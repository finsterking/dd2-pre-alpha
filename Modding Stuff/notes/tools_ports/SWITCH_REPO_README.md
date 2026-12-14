# DD2 Mod Switch Port

Private repo for the Nintendo Switch port of Tristen's Dear Days 2 mod (game 0100B6F01DAF6000, version 1.7.2).

- `switch_codemod/` — exlaunch code mod (subsdk9): engine rules ported from the PC engine DLL (Legion, Stray Garden,
  costs, filters, history, events, collabs, ...). Build: `bash switch_codemod/build.sh` from devkitPro's msys2.
- `tools/switch_port/` — `bake.py` (card tables + art -> RomFS add-on), `stock_check.py` / `install_check.py` (which cards
  run on Switch), `xtx.py` (DDS -> XTX), fighters / music / speed add-ons, Ghidra helpers.
- `notes/tools_ports/switch_port_check_20261110.md` — the full port log: addresses, hooks, what is left.

No game files, keys, dumps or built binaries are kept here. Snapshots: `python -X utf8 tools/switch_port/push_repo.py`.
