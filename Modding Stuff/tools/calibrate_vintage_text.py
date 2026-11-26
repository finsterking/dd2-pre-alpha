"""Measure vintage_text.py against the game: convert DingDongDB texts of a vintage set the game ships (BT09) and
compare each ability paragraph with the game's card_text (EN / JP, columns 4+), line wraps removed.

python -E calibrate_vintage_text.py DINGDONGDB.json [--show N]
"""
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "donor_modtool")]
import abilities  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402
import vintage_text as vt  # noqa: E402


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\n", "")).strip()


def main():
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 10
    modtool.set_home(tempfile.mkdtemp(prefix="calib_"), str(HERE.parents[1]))
    arc = modtool.Archive(modtool.APP_DIR)
    ids = {modtool.card_code_of(r): modtool.card_id_of(r) for r in modtool.master_rows(arc)}
    tables = {lang: tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES[lang]))) for lang in ("en", "jp")}
    for lang, conv, field in (("en", vt.en, "txt"), ("jp", vt.jp, "txtJa")):
        same = total = 0
        diffs = []
        for code, recs in sorted(data.items()):
            rec = next((r for r in recs if r.get("id") == code), None)
            cid = ids.get(code[:-2] if code.endswith("EN") else code)
            if not rec or cid is None:
                continue
            ours = [norm(p) for p in conv(rec.get(field))]
            game = []
            for col in range(4, 12):
                s = tables[lang].sections[col].get(cid) if col < len(tables[lang].sections) else None
                if s:
                    game.append(norm(abilities.plain(s.replace("", ""))))
            for k, g in enumerate(game):
                total += 1
                o = ours[k] if k < len(ours) else ""
                if o == g:
                    same += 1
                else:
                    diffs.append((code, k, o, g))
        print(f"{lang}: {same}/{total} ability paragraphs identical")
        for code, k, o, g in diffs[:show]:
            print(f"  {code}#{k}\n    ours: {o}\n    game: {g}")


if __name__ == "__main__":
    main()
