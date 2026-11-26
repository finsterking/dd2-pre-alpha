"""For each EB12 ability that is still a placeholder, the closest abilities of EVERY game card (vintage
and standard: the user asked to look beyond vintage, e.g. Lock lives on DZ-BT06 cards).

Vintage wording is rewritten into the standard shape before comparing ("[{CB:1}] When this unit attacks, you may pay
the cost. If you do, X" -> "When this unit attacks, {COST}[{CB:1}], X"; the {LB:n} reminder and "<<clan>>" vs
"<race>" are neutralised), then quoted names, <groups> and numbers are blanked. Output: _data/matches_<clan>.md (top 5
per ability: similarity, code#index, real text) - the starting point for each ability's "from".

python -E match_abilities.py [clan ...]      (default: every clan folder)
"""
import difflib
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"
sys.path[:0] = [str(HERE.parents[2] / "tools" / "donor_modtool")]
import abilities  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402


def standardise(text: str) -> str:
    t = re.sub(r"\{LB:\d+\}\(This ability is active if you have \w+ or more damage\)", "{LB}", text)
    # vintage: "<header>:[COST] Trigger, you may pay the cost. If you do, Effect" -> "<header>:Trigger, {COST}[COST], Effect"
    m = re.match(r"^(\{[A-Z]+\}[^:]*?):\[(.+?)\] (.+?), you may pay the cost\. If you do, (.+)$", t)
    if m:
        t = f"{m.group(1)}:{m.group(3)}, {{COST}}[{m.group(2)}], {m.group(4)}"
    m = re.match(r"^(\{ACT\}[^:]*?):\[(.+?)\] (.+)$", t)          # vintage ACT: "[COST] Effect" -> "{COST}[COST], Effect"
    if m:
        t = f"{m.group(1)}:{{COST}}[{m.group(2)}], {m.group(3)}"
    return t


def shape(text: str) -> str:
    t = standardise(text)
    t = re.sub(r'"[^"]*"', '"X"', t)
    t = re.sub(r"<<[^>]*>>|<[^>]*>|《[^》]*》", "<R>", t)
    t = re.sub(r"\d+", "N", t)
    return t.lower()


def game_texts():
    modtool.set_home(tempfile.mkdtemp(prefix="eb12_match_"), str(HERE.parents[3]))
    arc = modtool.Archive(modtool.APP_DIR)
    text = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES["en"])))
    out, seen = [], set()
    for r in modtool.master_rows(arc):
        code, cid = modtool.card_code_of(r), modtool.card_id_of(r)
        for k, s in enumerate(text.sections[4:12]):
            if not isinstance(s, tbb.Mtbl) or not s.get(cid):
                continue
            body = abilities.plain(s.get(cid)).replace("", "").replace("\n", " ")
            body = re.sub(r"\s+", " ", body).strip()
            if body in seen:
                continue
            seen.add(body)
            out.append((code, k, body, shape(body)))
    return out


def main():
    clans = sys.argv[1:] or sorted(p.name for p in CARDS.iterdir() if p.is_dir())
    game = game_texts()
    print(f"{len(game)} distinct game ability texts")
    for clan in clans:
        lines = [f"# {clan}: closest game abilities (vintage + standard) for the placeholders\n"]
        for p in sorted((CARDS / clan).glob("*.json")):
            spec = json.loads(p.read_text(encoding="utf-8"))
            todo = [(i, a) for i, a in enumerate(spec["abilities"]) if a.get("_placeholder")]
            if not todo:
                continue
            lines.append(f"\n## {spec['code']} {spec['name']} (G{spec['stats']['grade']})\n")
            for i, a in todo:
                me = shape(a["text"])
                sm = difflib.SequenceMatcher(None, me, "", autojunk=False)
                scored = []
                for code, k, body, sh in game:
                    if abs(len(sh) - len(me)) > max(60, len(me)):
                        continue
                    sm.set_seq2(sh)
                    if sm.real_quick_ratio() < 0.5 or sm.quick_ratio() < 0.5:
                        continue
                    scored.append((sm.ratio(), code, k, body))
                scored.sort(reverse=True)
                lines.append(f"- [{i}] {a['text']}\n")
                for ratio, code, k, body in scored[:5]:
                    lines.append(f"    - {ratio:.2f} `{code}#{k}` {body}\n")
        out = HERE / f"matches_{clan}.md"
        out.write_text("".join(lines), encoding="utf-8")
        print("wrote", out.name)


if __name__ == "__main__":
    main()
