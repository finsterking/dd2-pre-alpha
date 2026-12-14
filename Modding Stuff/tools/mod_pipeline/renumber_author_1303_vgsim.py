"""vgsim half of renumber_author_1303.py (ids-sprites 2026-11-27): the same map in vgsim's code and tests, by line shape only
(dynamic numbers 950-964 = `count == N` / dyn_count, store kind RES_PUT_DAMAGE 950, retail EVENT 370 and Buddyfight 922-943 are
other spaces and never match). Run on a bench, read the diff, run the suite by name, push.

python -E -X utf8 renumber_author_1303_vgsim.py VGSIM_DIR [--dry-run]
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from renumber_author_1303 import MAP, note_fix  # noqa: E402

A, E = MAP["action"], MAP["event"]


def sub_nums(text, m_):
    return re.sub(r"\b(\d{3})\b", lambda m: str(m_.get(int(m.group(1)), int(m.group(1)))), text)


def rule(rx, space):
    m_ = MAP[space]
    return re.compile(rx), (lambda m: m.group(1) + str(m_.get(int(m.group(2)), int(m.group(2)))))


RULES = [
    rule(r"(\ba (?:==|!=) )(\d{3})\b", "action"),
    rule(r"(\bact (?:==|!=) )(\d{3})\b", "action"),
    rule(r"(\baction (?:==|!=) )(\d{3})\b", "action"),
    rule(r"([\"']action[\"']\s*:\s*)(\d{3})\b", "action"),
    rule(r"(\(\"action\",\s*)(\d{3})\b", "action"),
    rule(r"(\bevents?\s*==\s*)(\d{3})\b", "event"),
    rule(r"(\btev (?:==|!=) )(\d{3})\b", "event"),
    rule(r"(\b_?fire\()(\d{3})\b", "event"),
    rule(r"([\"']event[\"']\s*:\s*)(\d{3})\b", "event"),
    rule(r"(\(\"event\",\s*)(\d{3})\b", "event"),
    rule(r"(\.hist\(\w+, )(370)\b", "history"),
    rule(r"(r\[0\] == )(370)\b", "history"),
    rule(r"([\"']subject[\"']\s*:\s*)(370)\b", "history"),
    rule(r"(\(\"history\",\s*)(370)\b", "history"),
    rule(r"(assert(?:Not)?In\()(\d{3})(, E\.SELF_EVENTS)", "event"),
    rule(r"(assert(?:Not)?In\(\()(\d{3})(, \w+(?:, None)?\), fired)", "event"),
]
LIST_A = re.compile(r"(\ba in \()([\d, ]+)(\))")
SELF_EV = re.compile(r"^(SELF_EVENTS \|= \{)([\d, ]+)(\})")


def fix_line(line, fname, in_actions, in_events):
    t = line
    for rx, rep in RULES:
        t = rx.sub(lambda m, rep=rep: rep(m) + (m.group(3) if m.re.groups >= 3 else ""), t)
    t = LIST_A.sub(lambda m: m.group(1) + sub_nums(m.group(2), A) + m.group(3), t)
    t = SELF_EV.sub(lambda m: m.group(1) + sub_nums(m.group(2), E) + m.group(3), t)
    if in_actions:
        t = re.sub(r"^(    )(\d{3})(: \()", lambda m: m.group(1) + str(A.get(int(m.group(2)), int(m.group(2)))) + m.group(3), t)
    if in_events:
        t = re.sub(r"^(    )(\d{3})(: \")", lambda m: m.group(1) + str(E.get(int(m.group(2)), int(m.group(2)))) + m.group(3), t)
    return note_fix(t)          # "action N" / "event N" phrases in comments, docstrings and messages (not after their / Super)


def main():
    root = Path(sys.argv[1])
    dry = "--dry-run" in sys.argv
    files = [*root.glob("*.py"), *(root / "tests").glob("test_*.py")]
    nfiles = nlines = 0
    for p in sorted(files):
        if p.name.startswith("test_number_clash"):
            continue
        s = p.read_text(encoding="utf-8")
        out, in_a, in_e, changed = [], False, False, False
        for i, line in enumerate(s.split("\n")):
            if p.name == "interp.py":
                if line.startswith("ACTIONS = {"):
                    in_a = True
                elif line.startswith("EVENTS = {"):
                    in_a, in_e = False, True
                elif line.startswith("}"):
                    in_a = in_e = False
            t = fix_line(line, p.name, in_a, in_e)
            if t != line:
                changed = True
                nlines += 1
                print(f"{p.name}:{i + 1}\n  - {line.strip()[:190]}\n  + {t.strip()[:190]}")
            out.append(t)
        if changed:
            nfiles += 1
            if not dry:
                p.write_bytes("\n".join(out).encode("utf-8"))
    print(("DRY RUN " if dry else "") + f"{nlines} lines in {nfiles} files")


if __name__ == "__main__":
    main()
