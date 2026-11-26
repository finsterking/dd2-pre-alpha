"""sysrows.py [CID ...] : the game's ability rows of card ids with no card master (system cards like 99999), decoded."""
import sys
sys.path.insert(0, r"I:/Dear Days 2 Modded/Modding Stuff/tools")
from vgsim import carddb as cdb
sys.path[:0] = [str(cdb.WORK / "tools" / "re"), str(cdb.WORK / "tools"), str(cdb.WORK / "tools" / "donor_modtool")]
import abilities as ab
import cpu_deck_check as cdc
import modtool

cdc.load_pool()
arc = modtool.Archive(modtool.APP_DIR)
rows = cdb._ability_rows(arc, modtool)
want = {int(x) for x in sys.argv[1:]} or {k[0] for k in rows if k[0] >= 90000}
for k in sorted(k for k in rows if k[0] in want):
    a = cdb._decode_ability(rows[k][0], rows[k][1], ab)
    print(k, "kind", a.kind, "events", a.events, "circles", a.circles, "flags", a.flags)
    for n, st in enumerate(a.st):
        for part in ("conditions", "costs", "selects", "effects"):
            for r in st[part]:
                print("   s%d %s %s" % (n, part[:4], {x: (hex(v) if x in ("zone", "target", "cost") else v) for x, v in r.items() if v}))
