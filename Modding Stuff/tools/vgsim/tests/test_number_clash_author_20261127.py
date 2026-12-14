"""ids-sprites 2026-11-27 (DZ-BT13.0.3, author first): no number of OUR engine pieces may sit inside a number block the AUTHOR
declares in his engine source. His worker files say "Numbers of EN: events 950-959, conditions 1500-1509, actions 920-929, ..."
(reserved today, used tomorrow: his E2 filter 265 was reserved in v10.6.213 and used in .214), so the whole block is his.
Sibling of test_number_clash_20261127.py (ours vs ours). Ours = the .c files of our engines that his source does not have, plus
the vgdd2_engine.c lines that name such a file or carry a "+vtNN" marker. His source = AUTHOR_ENGINE_SRC, else the newest
clean base / package under I:\\Dear Days 2 Author Package (skipped when none is there)."""
import os
import re
import unittest
from collections import defaultdict
from pathlib import Path

MS = Path(__file__).resolve().parents[3]
ENGINES = (MS / "engine" / "src", MS / "output" / "engines" / "engine_g_test")   # 2026-12-02 cut-over
AUTHOR_ROOT = Path(r"I:\Dear Days 2 Author Package")
SPACES = {"action": "action", "actions": "action", "event": "event", "events": "event", "condition": "condition",
          "conditions": "condition", "status": "status", "statuses": "status", "history": "history", "filter": "filter",
          "filters": "filter"}
BLOCK = re.compile(r"\b(actions?|events?|conditions?|statuses|status|history|filters?) (\d{3,4})(?:-(\d{3,4}))?")
OURS_RX = {   # (space, regex): the number our code claims on that line
    "action": [re.compile(r"\b(?:action|a)\s*==\s*(\d{3,4})\b"), re.compile(r"#define\s+\w*_ACT_\w*\s+(\d{3,4})\b")],
    "event": [re.compile(r"\bev\s*==\s*(\d{3,4})\b"), re.compile(r"#define\s+\w*_EV_\w*\s+(\d{3,4})\b"),
              re.compile(r"firecore_orig\([^,]+,\s*(\d{3,4})\s*,")],
    "history": [re.compile(r"#define\s+\w*_HIST_\w*\s+(\d{3,4})\b")],
    "condition": [re.compile(r"\bkind\s*==\s*(\d{4})\b"), re.compile(r"#define\s+\w*_COND_\w*\s+(\d{4})\b")],
    "status": [re.compile(r"if \(a == \d{3,4}\) return (\d{3,4});")],
    "filter": [re.compile(r"\b(?:type|crit\[0\])\s*==\s*(\d{3,4})\b")],
}
MANY = re.compile(r"\b(?:action|a)\s+in\s+\(([\d,\s]+)\)")


def author_src():
    if os.environ.get("AUTHOR_ENGINE_SRC"):
        return Path(os.environ["AUTHOR_ENGINE_SRC"])
    # an "-update-from-" package holds only the files changed since its base (DZ-BT13.1.0 lacks declare.c ...): never alone
    cands = sorted([p for p in [*AUTHOR_ROOT.glob("Tester Pack/_clean_base_DZ-*/source/engine"), *AUTHOR_ROOT.glob("VGDD2-Fan-Mod-DZ-*/source/engine")]
                    if "-update-from-" not in str(p)], key=lambda p: p.stat().st_mtime) if AUTHOR_ROOT.is_dir() else []
    return cands[-1] if cands else None


def blocks_in(text):
    """{space: [(lo, hi, file)]} from every "Numbers of ..." header (the header runs to its USED line or 6 lines)"""
    out = defaultdict(list)
    lines = text.splitlines()
    for i, l in enumerate(lines):
        if "Numbers of" not in l:
            continue
        head = l[l.index("Numbers of"):]
        for l2 in lines[i + 1:i + 6]:
            if "USED" in head:
                break
            head += " " + l2.lstrip(" *")
        head = head.split("USED")[0]
        for word, lo, hi in BLOCK.findall(head):
            out[SPACES[word]].append((int(lo), int(hi or lo)))
    return out


def his_blocks(src):
    out = defaultdict(list)
    for p in sorted(src.glob("*.c")):
        for sp, bl in blocks_in(p.read_text(encoding="utf-8", errors="replace")).items():
            out[sp] += [(lo, hi, p.name) for lo, hi in bl]
    return out


def our_claims(line):
    code = line.split("/*")[0].split("//")[0]
    got = [(sp, int(n)) for sp, rxs in OURS_RX.items() for rx in rxs for n in rx.findall(code)]
    for grp in MANY.findall(code):
        got += [("action", int(x)) for x in grp.replace(" ", "").split(",") if x]
    return got


def ours(his_files):
    got = defaultdict(set)                     # (space, n) -> {piece}
    tag = re.compile(r"\b([a-z0-9_]+\.c)\b")
    for d in ENGINES:
        for p in sorted(d.glob("*.c")) if d.is_dir() else ():
            whole = p.name not in his_files
            if not whole and p.name != "vgdd2_engine.c":
                continue
            for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
                if whole:
                    piece = p.name
                else:
                    mine = [t for t in tag.findall(line) if t not in his_files]
                    if not mine and not re.search(r"\+vt\d+", line):
                        continue
                    piece = mine[0] if mine else "vgdd2_engine.c (+vt)"
                for sp, n in our_claims(line):
                    got[(sp, n)].add(piece)
    return got


# ---- name parts (commander #5, 2026-11-28: his DZ-BT13 SPECS declare parts 430-438, missed by header-only checks) ----------
ADDON = MS / "tools" / "addon" / "make_tester_addon.py"


def author_pkgs():
    """his package roots, oldest first (AUTHOR_PKG = several ';'-separated roots: a base, then an update laid over it), else the
    package that holds author_src()"""
    if os.environ.get("AUTHOR_PKG"):
        return [Path(x) for x in os.environ["AUTHOR_PKG"].split(";") if x]
    src = author_src()
    return [src.parents[1]] if src is not None and (src.parents[1] / "data" / "package.json").exists() else []


def his_parts(roots):
    """{part: (en name, card code)} from every name_parts block of his card specs (a later root's spec wins)"""
    import json
    out = {}
    for root in roots:
        pk = json.loads((root / "data" / "package.json").read_text(encoding="utf-8"))
        for c in pk["cards"]:
            sp = root / "data" / c["spec"]
            if not sp.exists():
                continue
            for k, v in (json.loads(sp.read_text(encoding="utf-8")).get("name_parts") or {}).items():
                out[int(k)] = ((v.get("en") if isinstance(v, dict) else v) or "", c["code"])
    return out


def our_parts():
    """{part: (en name, where)}: every built mod (mods/, output/test_mods) + every set's _data/new_name_parts.json"""
    import json
    out = {}
    for mj in [*(MS / "source" / "mods").glob("*/mod.json"), *(MS / "output" / "test_mods").glob("*/mod.json")]:
        try:
            d = json.loads(mj.read_text(encoding="utf-8-sig"))
        except ValueError:
            continue
        for k, v in (d.get("name_parts") or {}).items():
            out.setdefault(int(k), ((v.get("en") if isinstance(v, dict) else v) or "", mj.parent.name))
    for np_ in (MS / "sets").glob("*/_data/new_name_parts.json"):
        try:
            d = json.loads(np_.read_text(encoding="utf-8"))
        except ValueError:
            continue
        for k, v in (d.items() if isinstance(d, dict) else ()):
            if str(k).isdigit():
                out.setdefault(int(k), ((v.get("en") if isinstance(v, dict) else v) or "", np_.parts[-3]))
    return out


def part_remap():
    """make_tester_addon.PART_REMAP {ours: shipped}, read as a literal (no import of the builder)"""
    import ast
    t = ADDON.read_text(encoding="utf-8")
    i = t.index("PART_REMAP = {")
    return ast.literal_eval(t[i + len("PART_REMAP = "):t.index("}", i) + 1])


def part_clashes(his, ours, remap):
    """same part, different name, not moved by the add-on; and remap targets he uses or that we use for something else"""
    bad = [f"part {k}: his {his[k]} vs ours {ours[k]} (not in PART_REMAP)" for k in sorted(set(his) & set(ours))
           if his[k][0].lower() != ours[k][0].lower() and k not in remap]
    # his part under our remap target with OUR name = he adopted our part at that number (13.3.1, 2026-12-03): no clash
    bad += [f"PART_REMAP target {t} (ours {o}) is his {his[t]}" for o, t in sorted(remap.items())
            if t in his and his[t][0].lower() != ours.get(o, ("",))[0].lower()]
    bad += [f"PART_REMAP target {t} (ours {o}) is already ours {ours[t]}" for o, t in sorted(remap.items()) if t in ours]
    return bad


class AuthorNumberBlocks(unittest.TestCase):
    def test_no_number_of_ours_in_his_blocks(self):
        src = author_src()
        if src is None or not src.is_dir():
            self.skipTest("no author engine source on this PC")
        his = his_blocks(src)
        self.assertTrue(his.get("action"), f"no 'Numbers of' blocks parsed from {src}")
        his_files = {p.name for p in src.glob("*.c")}
        hits = []
        for (sp, n), pieces in sorted(ours(his_files).items()):
            for lo, hi, f in his.get(sp, ()):
                if lo <= n <= hi:
                    hits.append(f"{sp} {n} ({', '.join(sorted(pieces))}) in his {f} {lo}-{hi}")
                    break
        self.assertEqual(hits, [], f"{len(hits)} numbers of ours inside the author's blocks ({src}):\n  " + "\n  ".join(hits))

    def test_no_name_part_clash(self):
        roots = author_pkgs()
        if not roots:
            self.skipTest("no author package (set AUTHOR_PKG = base;update for an update-only package)")
        bad = part_clashes(his_parts(roots), our_parts(), part_remap())
        self.assertEqual(bad, [], f"{len(bad)} name part clashes with the author ({roots}):\n  " + "\n  ".join(bad))

    def test_name_part_detector(self):         # the 2026-11-28 shape: his 439 Shirley vs our G-BT02 439 Magatsu
        his = {439: ("Shirley", "VGR-BT01/002"), 520: ("Mira", "x")}
        ours = {439: ("Magatsu", "vintage_g_bt02"), 300: ("Same", "a")}
        self.assertEqual(len(part_clashes(his, ours, {})), 1)
        self.assertEqual(part_clashes(his, ours, {439: 519}), [])
        self.assertEqual(len(part_clashes(his, ours, {439: 520})), 1)            # target taken by him
        self.assertEqual(part_clashes({**his, 520: ("Magatsu", "MB/055")}, ours, {439: 520}), [])   # he adopted ours there
        self.assertEqual(len(part_clashes(his, {**ours, 519: ("X", "b")}, {439: 519})), 1)   # target taken by us

    def test_the_parser(self):                 # the detector itself, on his DZ-BT13 E2 header shape and our dispatch lines
        hdr = (" * #included by vgdd2_engine.c after dzbt12_e5.c. Numbers of E2: events 960-969, conditions 1510-1519, actions 930-939,\n"
               " * statuses 655-659, dynamic 265-269, history 375-379, filters 265-269, select places 88-89, cost places 102-103, zone\n"
               " * lows 0x122-0x123, event high 0x118. USED: action 930, events 960 / 961, select place 88, filter 265 (v10.6.214).\n")
        b = blocks_in(hdr)
        self.assertEqual((b["event"], b["action"], b["history"], b["filter"], b["status"]),
                         ([(960, 969)], [(930, 939)], [(375, 379)], [(265, 269)], [(655, 659)]))
        self.assertNotIn(88, [lo for lo, _ in b.get("action", [])])       # "select places 88-89" is not an action block
        self.assertEqual(our_claims("    if (ev == 960) return gc1_opp_gc_dispatch(self);   /* +vt77: gc1.c */"), [("event", 960)])
        self.assertEqual(our_claims("#define P4_HIST_SHUFFLED    370"), [("history", 370)])
        self.assertEqual(our_claims("    if (a == 961) return 594;   /* +vt77 */"), [("action", 961), ("status", 594)])
        self.assertEqual(sorted(our_claims("    if (action == 951 || action == 953) return NULL;")), [("action", 951), ("action", 953)])


if __name__ == "__main__":
    unittest.main()
