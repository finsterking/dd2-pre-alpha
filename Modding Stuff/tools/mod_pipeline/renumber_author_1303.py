"""Donor DZ-BT13.0.3 (2026-11-27, ids-sprites; author first): his DZ-BT13 engine workers E1-E5 declare actions 920-969, events
950-999 and history 370-394 (dzbt13_e1..e5.c "Numbers of" headers; tests/test_number_clash_author_20261127.py). Ours inside them
move +1000 (action int16 at eff+0x68, event = low u16 of the trigger field, history type u16; nothing of his or ours at 19xx):
  actions  gc1.c 944-961, gunits.c 948 / 963-965 / 968, pr04.c 966, gc1.c P3 969 / 970 (970 pairs with 969)
  events   gc1.c 950-955, 958-962
  history  pr04.c 370 (condition 1000 subject)
NOT moved (other number spaces that share the digits): gc1.c dynamic numbers 950-964 ((N << 16) | mode select numbers,
target_number, cond_count), store kind 950, Buddyfight 922-943 (commander 2026-11-27: buddyfight.c leaves the add-on), events 941-949 / Buddyfight events 920-940 (below his event block), filters 920-924.
The Super's own numbers in import_super.py (their 929 / 938 / 941 / 950 / 951 ...) are compared, never assigned: left alone.

Rewrites (backups + map in output/backups/renumber_author_1303_<time>):
  specs    sets/*/cards/**/*.json + sets/*/_data/super_hand.json (import_super's hand rows): an int under a key ending "action" / "event" (exact old value) / "subject" (370, its
           condition kind 1000); "action N" / "event N" in _note / _close (not after "their" / "Super")
  sources  sets/*/_data/*.py: `.action": N`, `action=N`, `.event": N`, `event=N`, `{key: 968,`, `_soul_row(x, 958|959,`,
           `subject": 370`, and the same note phrases
  keyword  sets/*/_data/super_rows.json: header keyword 46 (the Super's Harmony mark) -> 146 (commander 2026-11-27: his
           [Fantome Skill] = 46; the harmony state rows 47 have no steps and stay)
Engine (.c, make_addon_engine, addon_gpieces) and vgsim take the SAME map from their owners (map json in the backup folder).
Built mods keep the old numbers until rebuilt.

python -E -X utf8 renumber_author_1303.py [--dry-run] [--show]
"""
import json
import re
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = WORK.parent
DRY = "--dry-run" in sys.argv
SHOW = "--show" in sys.argv
ACT = {944, 945, 946, 947, 948, 949, 950, 951, 952, 953,
       955, 956, 957, 960, 961, 963, 964, 965, 966, 968, 969, 970}
EV = {950, 951, 952, 953, 954, 955, 958, 959, 960, 961, 962}
HIST = {370}
SHIFT = 1000
MAP = {"action": {n: n + SHIFT for n in sorted(ACT)}, "event": {n: n + SHIFT for n in sorted(EV)},
       "history": {n: n + SHIFT for n in sorted(HIST)}}
BACKUP = WORK / "output" / "backups" / f"renumber_author_1303_{time.strftime('%Y%m%d_%H%M%S')}"
# the author's own sets kept as sources here: never ours to renumber
SKIP_SETS = {"collabs", "author_vintage", "dz_bt12", "dzbt11", "dzbt12", "dzlbt02", "mt01_rise_to_royalty"}
counts = {}
changed_lines = []


def bump(k, n=1):
    counts[k] = counts.get(k, 0) + n


def keep(p):
    dst = BACKUP / p.relative_to(GAME)
    if not DRY and not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)


def write(p, text):
    keep(p)
    if DRY:
        return
    for _ in range(20):                    # Defender / sync can hold a fresh file for a moment (OSError 22 on I:)
        try:
            p.write_bytes(text.encode("utf-8"))
            return
        except OSError:
            time.sleep(0.5)
    p.write_bytes(text.encode("utf-8"))


NOTE_RX = re.compile(r"(?<!their )(?<!Super )(?<!super )\b(actions?|events?) (\d{3})\b")


def note_fix(s):
    def rep(m):
        sp = "action" if m.group(1).startswith("action") else "event"
        n = int(m.group(2))
        return f"{m.group(1)} {MAP[sp][n]}" if n in MAP[sp] else m.group(0)
    t = NOTE_RX.sub(rep, s)
    # "numbers our cards never use: action 948" quotes the SUPER's numbers (import template flags): keep them
    return re.sub(r"never use: [^)\"]*", lambda m: re.sub(r"\b(action|event) 19(\d\d)\b", r"\1 9\2", m.group(0)), t)


def walk(obj):
    n = 0
    if isinstance(obj, dict):
        for k, v in list(obj.items()):
            last = k.split(".")[-1]
            if isinstance(v, int) and not isinstance(v, bool):
                if last == "action" and v in MAP["action"]:
                    obj[k] = MAP["action"][v]
                    n += 1
                elif last == "event" and v in MAP["event"]:
                    obj[k] = MAP["event"][v]
                    n += 1
                elif last == "subject" and v in MAP["history"] and obj.get(k[:-len("subject")] + "kind") == 1000:
                    obj[k] = MAP["history"][v]
                    n += 1
                elif last == "keyword" and v in KW_MAP:
                    obj[k] = KW_MAP[v]
                    n += 1
                elif re.search(r"filter[23]?$", last) and v in (8, 916) and obj.get(k + "_value") == 47:
                    obj[k + "_value"] = 147                      # "has / has no keyword-47 (in harmony) row"
                    n += 1
            elif isinstance(v, str) and k in ("_note", "_close"):
                t = note_fix(v)
                if t != v:
                    obj[k] = t
                    bump("spec notes")
            else:
                n += walk(v)
    elif isinstance(obj, list):
        for v in obj:
            n += walk(v)
    return n


def specs():
    for p in sorted([*(WORK / "sets").glob("*/cards/**/*.json"), *(WORK / "sets").glob("*/_data/super_hand.json")]):
        if p.relative_to(WORK / "sets").parts[0] in SKIP_SETS:
            continue
        raw = p.read_text(encoding="utf-8")
        if not re.search(r"\b(9[2-7]\d|370|4[67])\b", raw):
            continue
        d = json.loads(raw)
        before = json.dumps(d, ensure_ascii=False)
        n = walk(d)
        if json.dumps(d, ensure_ascii=False) != before:
            bump("spec values", n)
            bump("spec files")
            bump("set " + p.relative_to(WORK / "sets").parts[0])
            write(p, json.dumps(d, ensure_ascii=False, indent=2) + "\n")


def _m(space):
    return lambda m: m.group(1) + str(MAP[space].get(int(m.group(2)), int(m.group(2))))


SRC_RULES = [
    (re.compile(r"(\.action\"\s*:\s*)(\d{3})\b"), _m("action")),
    (re.compile(r"(\baction=)(\d{3})\b"), _m("action")),
    (re.compile(r"(\.event\"\s*:\s*)(\d{3})\b"), _m("event")),
    (re.compile(r"(\bevent=)(\d{3})\b"), _m("event")),
    (re.compile(r"(\{key: )(968)\b"), _m("action")),
    (re.compile(r"(_soul_row\(\w+, )(958|959)\b"), _m("event")),
    (re.compile(r"(subject\"\s*:\s*)(370)\b"), _m("history")),
    (re.compile(r"((?:target_)?filter_value\"\s*:\s*)(47)\b"), lambda m: m.group(1) + "147"),   # G-CB03 Ayna / Lauris: filter 8 / 916 = 47
    (re.compile(r"(filter (?:8|916) = )(47)\b"), lambda m: m.group(1) + "147"),
    (re.compile(r"(filter 8 )(47)( \(as)"), lambda m: m.group(1) + "147" + m.group(3)),
    (re.compile(r"(keyword-)(47)( row)"), lambda m: m.group(1) + "147" + m.group(3)),
    (re.compile(r"(_p3_cont\()(969|970)\b"), _m("action")),          # G-TCB02 hand_encodings: gc1.c P3 CONT rows
    (re.compile(r"(\baction == )(969)\b"), _m("action")),
    (re.compile(r"(hidden row \d \()(969|970)\b"), _m("action")),
    (re.compile(r"(\(970 -> 621; )(966 / 967 until)"), lambda m: "(1970 -> 621; 966 / 967 / 969 / 970 until"),
]


def sources():
    for p in sorted((WORK / "sets").glob("*/_data/*.py")):
        if p.parts[-3] in SKIP_SETS:
            continue
        s = p.read_text(encoding="utf-8")
        out = []
        for i, line in enumerate(s.split("\n")):
            t = line
            for rx, rep in SRC_RULES:
                t = rx.sub(rep, t)
            t = note_fix(t)
            if t != line:
                changed_lines.append(f"{p.relative_to(WORK)}:{i + 1}\n  - {line.strip()[:200]}\n  + {t.strip()[:200]}")
                bump("source lines")
            out.append(t)
        t = "\n".join(out)
        if t != s:
            bump("source files")
            write(p, t)


KW_MAP = {46: 146, 47: 147}   # Harmony mark / "in harmony" marker (his 46 = [Fantome Skill], 47 = his next keyword)


def _filter_paths(abilities):
    """every (filter, filter value) field pair of a row: the trigger slots + every step entry"""
    out = [(f"triggers[{t}].{f}", f"triggers[{t}].{f}_value") for t in range(3) for f in ("filter", "filter2")]
    for st in range(abilities.STEPS):
        for part, (_, _, slots, fields) in abilities.ARRAYS.items():
            out += [(f"steps[{st}].{part}[{i}].{f}", f"steps[{st}].{part}[{i}].{f}_value") for i in range(slots) for f in fields
                    if re.fullmatch(r"(cond_|target_)?filter[23]?", f) and f + "_value" in fields]
    return out


def super_rows():
    sys.path.insert(0, str(WORK / "tools" / "donor_modtool"))
    import abilities
    paths = _filter_paths(abilities)
    for p in sorted((WORK / "sets").glob("*/_data/super_rows.json")):
        raw = p.read_text(encoding="utf-8")
        d = json.loads(raw)
        n = 0
        for k, h in d.items():
            r = r0 = bytes.fromhex(h)
            if abilities.get(r, "keyword") in KW_MAP:
                bump(f"super rows keyword {abilities.get(r, 'keyword')}")
                r = abilities.put(r, "keyword", KW_MAP[abilities.get(r, "keyword")])   # returns a new row
            for f, v in paths:
                if abilities.get(r, f) in (8, 916) and abilities.get(r, v) == 47:
                    r = abilities.put(r, v, 147)
                    bump("super rows filter 8 / 916 value 47")
            if r != r0:
                assert len(r) == len(r0)
                d[k] = r.hex()
                n += 1
        if n:
            bump("super rows changed", n)
            write(p, json.dumps(d, ensure_ascii=False) + ("\n" if raw.endswith("\n") else ""))   # the file's own compact shape


def main():
    specs()
    sources()
    super_rows()
    if not DRY:
        BACKUP.mkdir(parents=True, exist_ok=True)
        (BACKUP / "number_map.json").write_text(json.dumps(MAP, indent=1) + "\n", encoding="utf-8")
    if SHOW:
        print("\n".join(changed_lines))
    print(("DRY RUN" if DRY else f"backup {BACKUP}") + "\n" + json.dumps(counts, indent=1))


if __name__ == "__main__":
    main()
