"""One-off 2026-11-24: our card-text badges {i:54}-{i:59} move up one ({i:55}-{i:60}) because the author's
DZ-BT12.2.1 took {i:54} = [Arma Arms] (author first). One regex pass with a mapping (no cascade), over sets/** and
tools/** text files (references/ output/ authors_repo/ untouched). Prints per-code counts before/after and refuses
to write if they don't line up.

python -E -X utf8 renumber_text_badges_20261124.py [--write]
"""
import re
import sys
from collections import Counter
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
ROOTS = [WORK / "sets", WORK / "tools"]
EXTS = {".json", ".py", ".md", ".txt"}
TOKEN = re.compile(r"(\\?\{i:)(5[4-9])(\\?\})")
SELF = Path(__file__).resolve()


def main():
    write = "--write" in sys.argv
    before, after, files = Counter(), Counter(), []
    for root in ROOTS:
        for p in root.rglob("*"):
            if p.suffix not in EXTS or not p.is_file() or p.resolve() == SELF:
                continue
            s = p.read_bytes().decode("utf-8", "surrogateescape")   # bytes: keep CRLF / BOM as they are
            if not TOKEN.search(s):
                continue
            for m in TOKEN.finditer(s):
                before[int(m.group(2))] += 1
            new = TOKEN.sub(lambda m: f"{m.group(1)}{int(m.group(2)) + 1}{m.group(3)}", s)
            for m in re.finditer(r"\\?\{i:(5[5-9]|60)\\?\}", new):
                after[int(m.group(1))] += 1
            files.append((p, new))
    print(f"{len(files)} files; before {dict(sorted(before.items()))}")
    shifted = Counter({k + 1: v for k, v in before.items()})
    # 'after' also counts 55-59 tokens that were already there before (none expected): compare on the shifted map
    assert all(after[k] >= shifted[k] for k in shifted), (after, shifted)
    print(f"after  {dict(sorted(after.items()))}")
    if write:
        for p, new in files:
            p.write_bytes(new.encode("utf-8", "surrogateescape"))
        print("written")
    else:
        for p, _ in files[:400]:
            print(" ", p.relative_to(WORK))


if __name__ == "__main__":
    main()
