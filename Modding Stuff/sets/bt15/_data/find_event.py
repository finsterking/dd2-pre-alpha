"""Game abilities that use given trigger events (any trigger), with their printed text: what an event number means in practice.

python -E -X utf8 find_event.py EVENT [EVENT ...] [--max N]
"""
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2] / "tools" / "donor_modtool")]
import abilities  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    limit = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 6
    wanted = {int(a, 0) for a in args if a != str(limit)}
    modtool.set_home(tempfile.mkdtemp(prefix="bt15_event_"), str(HERE.parents[3]))
    arc = modtool.Archive(modtool.APP_DIR)
    codes = {modtool.card_id_of(r): modtool.card_code_of(r) for r in modtool.master_rows(arc)}
    text = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES["en"])))
    shown = {e: 0 for e in wanted}
    for _, e in modtool.ability_tables(arc):
        for r in modtool.load_table(arc, e).sections[0].rows:
            f = abilities.decode(bytes(r))
            for t in range(2):
                ev = f.get(f"triggers[{t}].event")
                if ev is None or (ev & 0xFFFF) not in wanted or shown[ev & 0xFFFF] >= limit:
                    continue
                cid, idx = modtool.card_id_of(r), f.get("index", 0)
                s = text.sections[4 + idx] if 4 + idx < len(text.sections) else None
                body = abilities.plain(s.get(cid)) if isinstance(s, tbb.Mtbl) and s.get(cid) else ""
                body = re.sub(r"\s+", " ", body.replace("\n", " "))
                print(f"event {ev:#x} {codes.get(cid)}#{idx}: {body[:200]}")
                shown[ev & 0xFFFF] += 1
    print({e: n for e, n in shown.items()})


if __name__ == "__main__":
    main()
