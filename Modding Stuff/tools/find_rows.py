"""Find real game abilities by regex over their English text and print each decoded on one line (for hand encodings).

python -E find_rows.py [-n 2] REGEX [REGEX ...]     vintage cards are listed first; -n = rows per regex
"""
import re
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
GAME = TOOLS.parents[1]
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool"), str(TOOLS.parent / "sets" / "bt11" / "_data")]
import abilities  # noqa: E402
import match_abilities as ma  # noqa: E402
import modtool  # noqa: E402


def compact(f: dict) -> str:
    out = []
    for k, v in f.items():
        if not v or k.endswith((".ability", ".card", ".step", ".index")) or k in ("card_id", "index"):
            continue
        k = k.replace("steps[", "s").replace("].", ".").replace("effects[", "e").replace("conditions[", "c")
        k = k.replace("selects[", "sel").replace("costs[", "cost").replace("triggers[", "t").replace("]", "")
        out.append(f"{k}={hex(v) if isinstance(v, int) and v > 0xffff else v}")
    return " ".join(out)


def main():
    args = sys.argv[1:]
    n = 2
    if args and args[0] == "-n":
        n = int(args[1])
        args = args[2:]
    modtool.set_home(tempfile.mkdtemp(prefix="find_rows_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    texts = ma.game_texts()
    texts.sort(key=lambda t: not re.match(r"(BT|EB|TD|PR/)", t[0]))
    for pat in args:
        print(f"### {pat}")
        hits = 0
        for code, k, body, _ in texts:
            if re.search(pat, body):
                try:
                    _, row = modtool.find_ability(arc, f"{code}#{k}")
                except BaseException:
                    continue
                print(f"{code}#{k} | {body[:170]}\n   {compact(abilities.decode(row))}")
                hits += 1
                if hits >= n:
                    break
        if not hits:
            print("  (none)")


if __name__ == "__main__":
    main()
