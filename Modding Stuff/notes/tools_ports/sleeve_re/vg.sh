#!/bin/sh
# usage: vg.sh <vgre args>  (author's vgre on I:'s exe)
exec timeout 120 python -E "I:/Dear Days 2 Modded/Modding Stuff/authors_repo/VGDD2-Fan-Mod/re/vgre.py" --exe "I:/Dear Days 2 Author/VGDD2.exe" "$@"
