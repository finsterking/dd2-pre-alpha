"""Every retail CPU AI file (lua/fight_ai/fight_ai[_var]_NNNN.bla) out of the loader game's base archive, for learning
(user 2026-11-18: "dump Retail Dear Days 2 AI as well"). The base archive is retail: mods reach the game as loader overrides.

  python -E -X utf8 re/dump_retail_ai.py   -> output/retail_ai/bla/*.bla + dis/*.txt (luadis listing) + index.tsv
"""
import contextlib
import io
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
sys.path[:0] = [str(HERE), str(WORK / "tools" / "donor_modtool")]
import luadis
import luadump
import modtool

OUT = WORK / "output" / "retail_ai"


def main():
    modtool.set_home(tempfile.mkdtemp(prefix="retail_ai_"), str(WORK.parent))
    arc = modtool.Archive(modtool.APP_DIR)
    (OUT / "bla").mkdir(parents=True, exist_ok=True)
    (OUT / "dis").mkdir(parents=True, exist_ok=True)
    rows = []
    for n in range(10000):
        for kind in ("fight_ai", "fight_ai_var"):
            name = f"{kind}_{n:04d}"
            e = arc.by_path(f"lua/fight_ai/{name}.bla")
            if e is None:
                continue
            data = arc.read(e)
            (OUT / "bla" / f"{name}.bla").write_bytes(data)
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    luadis.dump(luadump.load(str(OUT / "bla" / f"{name}.bla")))
                ok = "ok"
            except Exception as ex:          # one odd file must not stop the dump
                ok = f"listing failed: {type(ex).__name__}: {ex}"
            (OUT / "dis" / f"{name}.txt").write_text(buf.getvalue(), encoding="utf-8")
            rows.append(f"{name}\t{len(data)}\t{ok}")
    (OUT / "index.tsv").write_text("file\tbytes\tlisting\n" + "\n".join(rows) + "\n", encoding="utf-8")
    print(f"{len(rows)} files -> {OUT}; listing failures: {sum('failed' in r for r in rows)}")


if __name__ == "__main__":
    main()
