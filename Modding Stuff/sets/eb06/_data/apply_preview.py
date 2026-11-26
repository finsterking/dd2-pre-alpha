"""Preview encoding for EB06 / EB09 specs (user 2026-10-29: test the cards in game while the abilities are
encoded clan by clan).

For every ability still "_todo": if a vintage card of the game prints exactly the same text (EN markup), its row is
used ("from": CODE#k, "_preview": "same text as CODE"); otherwise a text-only placeholder that does nothing
(D-BT05/039#1 with keyword 0, as DZ-BT12's NOT ENCODED rows). Abilities encoded by hand are never touched.
Reprints ("_reprint") take every row of the game card. Writes the specs in place; "_status" = "preview" (+ counts).

python -E apply_preview.py
"""
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"
TOOLS = HERE.parents[2] / "tools"
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool")]
import abilities  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402

PLACEHOLDER = {"from": "D-BT05/039#1", "set": {"keyword": 0}}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def main():
    modtool.set_home(tempfile.mkdtemp(prefix="eb06_preview_"), str(HERE.parents[3]))
    arc = modtool.Archive(modtool.APP_DIR)
    en = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES["en"])))
    vintage = {}
    for r in modtool.master_rows(arc):
        r = bytes(r)
        if int.from_bytes(r[0x18:0x1A], "little") == 2:
            vintage[modtool.card_id_of(r)] = modtool.card_code_of(r)
    by_text = {}
    for cid, code in sorted(vintage.items(), key=lambda kv: kv[1]):
        for k in range(8):
            col = 4 + k
            s = en.sections[col].get(cid) if col < len(en.sections) else None
            if s:
                by_text.setdefault(norm(abilities.plain(s.replace("", ""))), f"{code}#{k}")

    def usable(ref: str) -> bool:
        try:
            modtool.find_ability(arc, ref)
            return True
        except (Exception, SystemExit):            # find_ability exits on a card without that row (heal trigger BT01/053)
            return False

    total = reused = placeholders = 0
    for path in sorted(CARDS.glob("*/*.json")):
        spec = json.loads(path.read_text(encoding="utf-8"))
        if spec.get("_reprint"):
            refs = [f"{spec['_reprint']}#{k}" for k in range(len(spec["abilities"]))]
            if all(usable(r) for r in refs):
                printed = [a for a in spec["abilities"] if not a.get("_hidden")]
                spec["abilities"] = [{**a, "from": r, "_preview": "reprint row"} for a, r in zip(printed, refs)]
                for a in spec["abilities"]:
                    a.pop("_todo", None)
                k = len(printed)                       # the game card's unprinted rows too (BT04/072#1: end-phase return)
                while usable(f"{spec['_reprint']}#{k}"):
                    spec["abilities"].append({"from": f"{spec['_reprint']}#{k}", "text": "", "text_jp": "", "_hidden": True,
                                              "_preview": "reprint row (unprinted)"})
                    k += 1
        out = []
        for a in spec["abilities"]:
            if not a.get("_todo") and "from" in a and not a.get("_placeholder"):
                out.append(a)                          # hand-encoded or reprint: keep
                continue
            total += 1
            ref = by_text.get(norm(a["text"]))
            if ref and usable(ref):
                reused += 1
                a = {"from": ref, "text": a["text"], "text_jp": a.get("text_jp", ""), "_todo": True,
                     "_preview": f"same text as {ref}"}
            else:
                placeholders += 1
                a = {**PLACEHOLDER, "text": a["text"], "text_jp": a.get("text_jp", ""), "_todo": True,
                     "_placeholder": True}
            out.append(a)
        spec["abilities"] = out
        spec["_status"] = "preview"
        path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{total} abilities: {reused} same text as a game card (real row), {placeholders} text-only placeholders")


if __name__ == "__main__":
    main()
