"""Known gaps of a set, printed at the end of its hunt report (2026-11-09: Thing Saver's soul Legion was marked GUESS in its
encoding and the delete face-down was "Not done" in delete.c; both were installed and found by the user). Sources: the set's
hand_encodings.py (GUESS / APPROX / TODO / Not done in a card's _note / _close) and the engine sources ("Not done")."""
import re
from pathlib import Path

MARK = re.compile(r"GUESS|APPROX|TODO|Not done")
CODE = re.compile(r'^\s{4}"([A-Z0-9-]+/[0-9A-Z]+)": \{')


def encoding_gaps(path):
    """[(code, line)] for the marked lines of hand_encodings.py, under the card whose block they are in."""
    out, code = [], None
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        m = CODE.match(ln)
        if m:
            code = m.group(1)
        if code and MARK.search(ln) and not ln.lstrip().startswith("#"):
            out.append((code, ln.strip().strip('",')))
    return out


def engine_gaps(native):
    out = []
    for p in sorted(Path(native).glob("*.c")):
        for n, ln in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if "Not done" in ln:
                out.append((f"{p.name}:{n}", ln.strip(" *").strip()))
    return out


def print_gaps(encodings, native):
    enc = encoding_gaps(encodings) if Path(encodings).exists() else []
    eng = engine_gaps(native) if Path(native).exists() else []
    kinds = {k: sum(1 for _c, ln in enc if k in ln) for k in ("GUESS", "APPROX", "TODO", "Not done")}
    print(f"known gaps: {len(enc)} in the encodings ({', '.join(f'{k} {v}' for k, v in kinds.items() if v)}), "
          f"{len(eng)} 'Not done' in the engine - test these first")
    for code, ln in enc:
        print(f"  GAP {code}: {ln[:150]}")
    for where, ln in eng:
        print(f"  GAP engine {where}: {ln[:150]}")
