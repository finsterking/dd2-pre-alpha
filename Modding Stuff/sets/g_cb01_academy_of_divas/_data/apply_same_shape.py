"""Encode placeholder abilities that have a game ability of exactly the same shape (match_abilities: names, groups and
numbers blanked, similarity 1.00): copy that row ("from") and change only the fields holding what differs.

Differences are the aligned tokens of the two texts (quoted names, <<clan>> / 《clan》 / <race>, numbers):
- clan: a field *value == old clan id whose filter field (same name without "_value"/"value") is 16 -> new clan id
- "X" in its card name: filter 2 (name part) old part -> part of the new name (retail / donor / mod parts, or a new
  mod part from NEXT_PART, listed in NEW_PARTS for mod.json "name_parts")
- named "X": filter 1 old card id -> id of the new name (our spec or a game card)
- numbers: power / shield amounts (effects amount/amount2 == old), cost counts ({CB:n}/{SB:n}: costs cost high half)
Anything that is not found exactly once is left as a placeholder and reported. Hand-encoded abilities are untouched.

python -E apply_same_shape.py            (run after apply_preview.py; writes the specs in place + same_shape_report.md)
"""
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"
TOOLS = HERE.parents[2] / "tools"
GAME = HERE.parents[3]
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool"), str(HERE)]
import abilities  # noqa: E402
import match_abilities as ma  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402

NEXT_PART = 416            # ours are 400+; 400-415 used by BT14-BT17 / EB11-EB12 (checked 2026-11-12)
TOKEN = re.compile(r'"[^"]*"|<<[^>]*>>|《[^》]*》|<[^>]*>|\{(?:CB|SB|CC|SC|LB):\d+\}|\d+')


def tokens(text: str) -> list[str]:
    return TOKEN.findall(ma.standardise(text))


def name_parts() -> dict[str, int]:
    out = {}
    h = (GAME / "Modding Stuff/engine/src/name_part_english.h").read_text(encoding="utf-8")
    for k, v in re.findall(r'\{(\d+), L"([^"]+)"\}', h):
        out.setdefault(v, int(k))
    cpp = (GAME / "Modding Stuff/engine/loader_ref/dd2_modloader.cpp").read_text(encoding="utf-8", errors="replace")
    block = cpp[cpp.find("kDonorNameFragments[]"):cpp.find("kDonorFirstFragmentKey")]
    for k, v in re.findall(r'\{(\d+), u"([^"]+)"\}', block):
        out.setdefault(v, int(k))
    for mj in GAME.glob("Modding Stuff/source/mods/*/mod.json"):
        for k, v in (json.loads(mj.read_text(encoding="utf-8-sig")).get("name_parts") or {}).items():
            out.setdefault(v["en"], int(k))
    g_era = HERE.parents[1] / "g_era_parts.json"            # G test sets' parts (416+, 2026-11-14)
    if g_era.exists():
        for k, v in json.loads(g_era.read_text(encoding="utf-8")).items():
            if not k.startswith("_"):
                out.setdefault(k, v[0])
    return out


def main():
    modtool.set_home(tempfile.mkdtemp(prefix="gtd_shape_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    en = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES["en"]))).sections[0]
    card_ids = {}
    for r in modtool.master_rows(arc):
        card_ids.setdefault((en.get(modtool.card_id_of(r)) or "").lower(), modtool.card_id_of(r))
    specs = {p: json.loads(p.read_text(encoding="utf-8")) for p in sorted(CARDS.glob("*/*.json"))}
    for s in specs.values():
        card_ids[s["name"].lower()] = s["id"]
    parts = name_parts()
    new_parts = {}
    game = ma.game_texts()
    by_shape = {}
    for code, k, body, sh in game:
        by_shape.setdefault(sh, []).append((code, k, body))
    report, done, left = [], 0, 0

    def part_of(name):
        # a known part only: inventing NEXT_PART + n collided with the G parts (2026-11-14: G-CB01 "Reit" became 416 = Altmile);
        # a new part is registered with tools/mod_pipeline/g_new_parts.py
        return parts.get(name)

    for path, spec in specs.items():
        changed = False
        for i, a in enumerate(spec["abilities"]):
            if not a.get("_placeholder"):
                continue
            cands = by_shape.get(ma.shape(a["text"]), [])
            ok = None
            for code, k, body in cands:
                ref = f"{code}#{k}"
                try:
                    _, row = modtool.find_ability(arc, ref)
                except Exception:
                    continue
                fields = abilities.decode(row)
                sets, why = {}, []
                good = True
                for old, new in zip(tokens(body), tokens(a["text"])):
                    if old == new:
                        continue
                    hits = []
                    if old.startswith(("<", "《")):
                        oc = modtool.CLANS.get(old.strip("<>《》").lower())
                        nc = modtool.CLANS.get(new.strip("<>《》").lower())
                        if oc and nc:
                            hits = [(p, nc) for p, v in fields.items() if v == oc and p.endswith("value")
                                    and fields.get(re.sub(r"_?value$", "", p)) == 16]
                    elif old.startswith('"'):
                        on, nn = old.strip('"'), new.strip('"')
                        ctx_old = body[body.find(old) + len(old):body.find(old) + len(old) + 20]
                        if "in its card name" in ctx_old or "in their card name" in ctx_old:
                            op, np_ = parts.get(on), part_of(nn)
                            hits = [(p, np_) for p, v in fields.items() if v == op and p.endswith("value")
                                    and fields.get(re.sub(r"_?value$", "", p)) == 2] if op and np_ else []
                        else:
                            oid, nid = card_ids.get(on.lower()), card_ids.get(nn.lower())
                            hits = [(p, nid) for p, v in fields.items() if v == oid and p.endswith("value")
                                    and fields.get(re.sub(r"_?value$", "", p)) in (1, 9)] if oid and nid else []
                    elif old.startswith("{"):
                        kind, on = old[1:-1].split(":")
                        nn = int(new[1:-1].split(":")[1])
                        if kind in ("CB", "SB") and new.startswith("{" + kind):
                            hits = [(p, (nn << 16) | (v & 0xFFFF)) for p, v in fields.items()
                                    if p.endswith(".cost") and v >> 16 == int(on)]
                    else:
                        hits = [(p, int(new)) for p, v in fields.items() if v == int(old)
                                and re.search(r"\.(amount2?|count)$", p)]
                    if len(hits) != 1:
                        good = False
                        why.append(f"{old}->{new}: {len(hits)} fields")
                        break
                    sets[hits[0][0]] = hits[0][1]
                    why.append(f"{old}->{new} at {hits[0][0]}")
                if good:
                    ok = (ref, sets, why)
                    break
            if ok:
                ref, sets, why = ok
                spec["abilities"][i] = {"from": ref, **({"set": sets} if sets else {}), "text": a["text"],
                                        "text_jp": a.get("text_jp", ""), "_todo": True,
                                        "_auto": f"same shape as {ref}" + (": " + "; ".join(why) if why else "")}
                changed = True
                done += 1
                report.append(f"- {spec['code']}#{i} <- {ref} {'; '.join(why)}")
            elif cands:
                left += 1
                report.append(f"- {spec['code']}#{i} LEFT (same shape as {cands[0][0]}#{cands[0][1]} but a "
                              f"difference has no unique field)")
        if changed:
            spec["_status"] = "preview"
            path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (HERE / "same_shape_report.md").write_text(
        "# same-shape encodings\n\n" + "\n".join(report) +
        "\n\n## new mod name parts (add to mod.json name_parts)\n" +
        "\n".join(f"- {v}: {k}" for k, v in new_parts.items()) + "\n", encoding="utf-8")
    # merge: a re-run assigns nothing new (the specs already carry the numbers) and must not forget the parts of the
    # first run (2026-11-06: a rebuild dropped 281 Blue Storm and 284 Seeker from mod.json, and the game crashed on
    # the first "Seeker" name check)
    parts_file = HERE / "new_name_parts.json"
    kept = json.loads(parts_file.read_text(encoding="utf-8")) if parts_file.exists() else {}
    kept.update(new_parts)
    parts_file.write_text(json.dumps(kept, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{done} abilities encoded from a same-shape game ability, {left} same-shape left; new parts: {new_parts} (file: {kept})")


if __name__ == "__main__":
    main()
