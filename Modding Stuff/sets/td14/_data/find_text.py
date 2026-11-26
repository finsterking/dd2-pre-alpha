"""Game abilities whose text matches a regex (case-insensitive), with their trigger event and kind: for picking a "from" row.

python -E -X utf8 find_text.py REGEX [--max N]
"""
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "tools" / "donor_modtool")]
import abilities  # noqa: E402
import match_abilities as ma  # noqa: E402
import modtool  # noqa: E402


def main():
    pattern = re.compile(sys.argv[1], re.I)
    limit = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 25
    modtool.set_home(tempfile.mkdtemp(prefix="td14_find_"), str(HERE.parents[3]))
    arc = modtool.Archive(modtool.APP_DIR)
    shown = 0
    for code, k, text, _ in ma.game_texts():
        if not pattern.search(text):
            continue
        ref = f"{code}#{k}"
        try:
            f = abilities.decode(modtool.find_ability(arc, ref)[1])
            info = f"kind {f.get('kind')} event {f.get('triggers[0].event')} circle {f.get('circle')}"
        except BaseException:
            info = "?"
        print(f"{ref:18} {info:34} {text[:220]}")
        shown += 1
        if shown >= limit:
            break
    print(shown, "shown")


if __name__ == "__main__":
    main()
