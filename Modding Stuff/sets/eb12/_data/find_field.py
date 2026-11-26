"""Game ability rows whose decoded fields satisfy a Python expression over `f` (the field dict) and `k(key)` helpers, with text.

python -E -X utf8 find_field.py "any(v == 382 for p, v in f.items() if p.endswith('.action'))" [--max N] [--show REGEX]
  --show REGEX   also print the fields whose path matches REGEX
"""
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2] / "tools"), str(HERE.parents[2] / "tools" / "donor_modtool")]
import abilities  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402
from find_rows import compact  # noqa: E402


def main():
    args = sys.argv[1:]
    limit = int(args[args.index("--max") + 1]) if "--max" in args else 12
    show = re.compile(args[args.index("--show") + 1]) if "--show" in args else None
    full = "--full" in args
    expr = compile(args[0], "<expr>", "eval")
    modtool.set_home(tempfile.mkdtemp(prefix="eb12_field_"), str(HERE.parents[3]))
    arc = modtool.Archive(modtool.APP_DIR)
    codes = {modtool.card_id_of(r): modtool.card_code_of(r) for r in modtool.master_rows(arc)}
    text = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES["en"])))
    n = 0
    for _, e in modtool.ability_tables(arc):
        for r in modtool.load_table(arc, e).sections[0].rows:
            f = abilities.decode(bytes(r))
            try:
                if not eval(expr, {"f": f, "re": re}):
                    continue
            except Exception:
                continue
            cid, idx = modtool.card_id_of(r), f.get("index", 0)
            s = text.sections[4 + idx] if 4 + idx < len(text.sections) else None
            body = abilities.plain(s.get(cid)) if isinstance(s, tbb.Mtbl) and s.get(cid) else ""
            body = re.sub(r"\s+", " ", body.replace("\n", " "))
            extra = " ".join(f"{p}={v:#x}" if isinstance(v, int) and v > 9 else f"{p}={v}" for p, v in f.items() if show and show.search(p))
            print(f"{codes.get(cid)}#{idx}: {body[:260]}\n    {compact(f) if full else extra}")
            n += 1
            if n >= limit:
                print("(limit)")
                return
    print(n, "rows")


if __name__ == "__main__":
    main()
