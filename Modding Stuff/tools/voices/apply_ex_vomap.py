"""Rebuild every fighter package's voices/DD2 from Vanguard EX lines, by what each line says (transcribed with Buzz, transcribe_voices.py: output/work/voice_text/text.json).
EX line numbers mean the same for every character. A Dear Days 2 line takes the first EX line in its list that has sound for this character; lines EX has no
equivalent for stay silent (Stride, orders, Overdress, stand trigger, power plus and other mechanics EX does not voice).

python -E -X utf8 apply_ex_vomap.py [--check] [KEY ...]     --check compares the map with the transcripts of Aichi, Kai and Ren and writes nothing
"""
import csv
import difflib
import io
import json
import re
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
EX = WORK / "analysis" / "extracted" / "Vanguard EX audio" / "Voices"
FIGHT_LINES, COM_LINES = 147, 20
QUIET_BYTES = 8000

FINISH = [20, 19, 18]
SIGNATURE = [29, 30, 31, 21]
FIGHT = {1: [93], 2: [94], **{n: [70] for n in range(3, 13)}, 13: [2], 14: [2],
         17: [4], 18: [4], 19: [5], 20: [6], 21: [7], 22: [8], 23: [8],
         24: [9], 25: [10], 26: [11], 27: [9], 28: [12], 29: [13], 30: [14], 31: [12], 32: [15], 33: [16], 34: [17], 35: [15],
         36: FINISH, 37: [19, 20, 18], 38: [21], 39: [22], 40: [23], 41: [31, 30, 29, 21],
         42: [24], 43: [25], 44: [26], 45: [24], 46: [27], 47: [28], 48: [32], 49: [33], 50: [32], 51: [33],
         52: [71], 53: [72], 54: [71], 55: [73], 56: [73], 57: [74], 58: [75], 59: [76], 60: [77], 61: [78], 62: [79], 63: [80],
         64: [81], 65: [82], 66: [83], 67: [84], 68: [85], 69: [86], 70: [87], 71: [88], 79: [91], 80: [92], 81: [91],
         86: [39], 87: [40], 88: [41], 89: [42], 121: [70], 122: [89], 123: [89], 124: [95], 125: [95], 126: [90], 127: [90], 128: [90], 129: [90],
         130: SIGNATURE, 131: [30, 29, 31, 21], 132: [31, 30, 29, 21], 133: FINISH, 134: [18, 19, 20], 135: [19, 18, 20]}
# ("F", n) = an EX fight line, n = an EX menu line. COM 1 is left silent: EX's says "Vanguard EX".
COM = {2: [7], 3: [2], 4: [5], 5: [("F", 4)], 6: [6], 7: [8], 8: [9], 9: [10], 11: [("F", 90)], 12: [("F", 1)], 13: [("F", 2)], 14: [("F", 1)], 15: [("F", 2)],
       16: [("F", 1)], 17: [("F", 2)], 18: [("F", 1)], 19: [("F", 2)], 20: [("F", 1)]}


def silent():
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(48000)
        w.writeframes(bytes(2 * 2400))
    return b.getvalue()


def ex_file(folder, ex_id, kind, n):
    sub, tag = ("Battle", "BTL") if kind == "F" else ("Common", "COM")
    return folder / sub / f"VO_{ex_id}_{tag}_{n:03d}.wav"


def pick(folder, ex_id, choices, default_kind):
    for c in choices:
        kind, n = c if isinstance(c, tuple) else (default_kind, c)
        f = ex_file(folder, ex_id, kind, n)
        if f.exists() and f.stat().st_size >= QUIET_BYTES:
            return f, kind, n
    return None, None, None


def check():
    text = json.loads((WORK / "output" / "work" / "voice_text" / "text.json").read_text(encoding="utf-8"))

    def clean(s):
        s = "" if "視聴" in s else s
        return re.sub(r"[\s!！?？、。…・~ー-]", "", s).replace("ヴァ", "バ")

    report, good, total = [], 0, 0
    for ex_set, dd_set in (("ex_02", "dd_048"), ("ex_03", "dd_049"), ("ex_06", "dd_050")):
        for table, kind in ((FIGHT, "FIGHT"), (COM, "COM")):
            for n, choices in table.items():
                c = choices[0]
                src_kind, m = c if isinstance(c, tuple) else ("F" if kind == "FIGHT" else "C", c)
                a = clean(text[dd_set][kind].get(str(n), ""))
                b = clean(text[ex_set]["FIGHT" if src_kind == "F" else "COM"].get(str(m), ""))
                if not a or not b:
                    continue
                r = difflib.SequenceMatcher(None, a, b).ratio()
                total += 1
                good += r >= 0.6
                if r < 0.6:
                    report.append(f"{dd_set} {kind} {n}: {a[:24]} <> {ex_set} {m}: {b[:24]} ({r:.2f})")
    print(f"same words on {good} of {total} line pairs (at least 60% alike)")
    print("\n".join(report[:50]))
    print("mapped", len(FIGHT), "of", FIGHT_LINES, "fight lines,", len(COM), "of", COM_LINES, "menu lines")


def main():
    args = sys.argv[1:]
    if "--check" in args:
        return check()
    keys = args or sorted(p.name for p in (WORK / "sets" / "fighters").iterdir()
                          if (p / "voices" / "voice_map.json").is_file())     # no map: no EX source (Tristen, Hao)
    rows = []
    quiet = silent()
    for key in keys:
        folder = WORK / "sets" / "fighters" / key
        spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
        old = json.loads((folder / "voices" / "voice_map.json").read_text(encoding="utf-8"))
        sources = old.get("available_source_characters", [])
        if not sources:
            rows.append([key, "", 0, FIGHT_LINES + COM_LINES])
            print(key, "no EX voices", flush=True)
            continue
        ex_dir = EX / sources[0]["folder"]
        ex_id = f"{sources[0]['source_id']:02d}"
        out = folder / "voices" / "DD2"
        out.mkdir(parents=True, exist_ok=True)
        lines, filled = [], 0
        number = spec.get("number", 57)          # the importer reads VO_<its slot>_...: 58+ for the DD2_Rp fighters
        for kind, count, table, default, name in (("FIGHT", FIGHT_LINES, FIGHT, "F", f"VO_{number:03d}_FIGHT_{{:03d}}.wav"),
                                                  ("COM", COM_LINES, COM, "C", f"VO_{number:03d}_COM_{{:03d}}.wav")):
            for n in range(1, count + 1):
                f, src_kind, m = pick(ex_dir, ex_id, table.get(n, []), default)
                if f:
                    (out / name.format(n)).write_bytes(f.read_bytes())
                    filled += 1
                    lines.append({"kind": kind, "dd2_line": n, "source": str(f.relative_to(EX)), "silent": False})
                else:
                    (out / name.format(n)).write_bytes(quiet)
                    lines.append({"kind": kind, "dd2_line": n, "source": None, "silent": True})
        (folder / "voices" / "voice_map.json").write_text(json.dumps({
            "game": "Vanguard EX", "mapping": "by what each line says, tools/voices/apply_ex_vomap.py; lines with no EX equivalent are silent",
            "available_source_characters": sources, "lines": lines}, ensure_ascii=False, indent=1), encoding="utf-8")
        rows.append([key, ex_dir.name, filled, FIGHT_LINES + COM_LINES - filled])
        print(key, filled, "of", FIGHT_LINES + COM_LINES, "lines voiced", flush=True)
    with open(WORK / "output" / "reports" / "ex_voice_lines.csv", "w", newline="", encoding="utf-8-sig") as h:
        w = csv.writer(h)
        w.writerow(["Fighter", "EX source", "Voiced lines", "Silent lines"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
