"""Which ZERO line a Dear Days 2 line takes, by what the line SAYS (user 2026-11-16: power plus said "Hmm???" / "Lock!", "we want
it to feel like a real life experience"). ZERO cue numbers are the same for every character only for calls (Ride, Attack, triggers,
skill names); its reactions (em*, wt*) and a few calls (fv07100 = "First check" for 52 characters, not "I got it") mean a different
thing per character, and a cue can sit in two folders (Emotes / Reactions em00000). So:
- CALLS: the first cue in the list the character has (as apply_zero_vomap.FIGHT always did), skipping em / wt cues there
- SAYS: a line whose words fit the moment, picked from the character's own reaction and thinking lines by their English text
  (file names "<cue> - <text>.ogg"; transcripts by zero_voice_transcribe.py, so "Lock" can read "6": calls never depend on text)
- voice_overrides.json {"<ZERO folder name>": {"FIGHT 75": "Reactions/em00000" or null}}: a pick by hand wins (null = silent)
review() writes one CSV per character (line, what DD2 says there, the pick, its words, why).

python -E -X utf8 voice_meaning.py ["113 Tetsu Shinjou" ...]     review sheets -> Modding Stuff/output/voice_review/
"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "output" / "voice_review"
OVERRIDES = HERE / "voice_overrides.json"

# what the Dear Days 2 line says (Aichi's lines; used for the review sheet)
DD2 = {1: "Stand up", 2: "Vanguard!", 13: "(sigh)", 14: "What should I do", 15: "It's only just begun", 16: "The fight isn't over yet",
       17: "My turn", 18: "My turn!", 19: "Turn end", 20: "Stand", 21: "Stand and draw!", 22: "Draw", 23: "Draw!",
       **{n: "Attack the vanguard" for n in range(24, 28)}, **{n: "Attack the rear-guard" for n in range(28, 32)},
       **{n: "Attack!" for n in range(32, 36)}, 38: "Ride", 39: "Ride", 40: "Ride!", 41: "Signature ride", 42: "Call", 43: "Call",
       44: "This one!", 45: "Call", 46: "Superior ride", 47: "Superior call!", 48: "Skill activated", 49: "Skill activated",
       50: "Skill activated!", 52: "Guard", 53: "Guard", 54: "Guard", 55: "Perfect guard", 56: "Perfect guard", 57: "No guard",
       58: "No guard", 59: "Intercept", 60: "Drive check", 61: "Drive check!", 62: "Damage check", 63: "Damage check",
       64: "Heal trigger", 65: "Alright, heal trigger!", 66: "Draw trigger", 67: "Alright! Draw trigger!", 68: "Critical trigger",
       69: "Alright! Critical trigger!", 70: "Front trigger", 71: "Front trigger", 72: "Over trigger", 73: "Stand trigger",
       74: "Stand trigger", 75: "Power plus", 76: "Power plus?", 77: "Critical plus", 78: "Critical plus", 79: "(hit) Wah!",
       80: "(hit) Not yet", 81: "(hit) Bwah!", 86: "Lock", 87: "Unlock!", 89: "Bind", 96: "Stride generation", 117: "Limit break",
       118: "Ultimate break", 119: "Break ride", 121: "Final turn!", 122: "Thank you, I won't lose next time", 123: "You're strong",
       126: "That was a good fight", 127: "That was fun", 128: "(win)", 129: "(greeting)", 130: "Signature ride", 131: "Signature ride",
       132: "Signature ride", 136: "Legion", 137: "Seek mate", 138: "Soul charge", 139: "2nd check", 140: "3rd check"}

GOOD = (r"\b(alright|all right|nice|well done|good|great|amazing|awesome|perfect|excellent|go for it|yes|yeah|very well|not bad|"
        r"i did it|that's it|this is it|wow|yay|here we go|let's go|fufu|hehe|as expected)\b|\(shout\) (ハッ|よし|よっしゃ|やった|ふふ)")
# "you're good" / "you have a good eye" praise the opponent; "nice to meet you" / "thank you" greet them
BAD_MOOD = r"\b(don'?t|not good|isn'?t|why|sorry|tough|bad|no way|what|you|you'?re|your|meet|thank|fight)\b"
# line -> (words that fit the moment, in order of preference; words that never fit). Picked from the reaction / thinking lines.
SAYS = {
    **{n: ([GOOD], BAD_MOOD) for n in (75, 76, 77, 78, 70, 71, 72)},          # power / critical plus pick first, then the triggers
    13: ([r"\(shout\) (はぁ|ふぅ|ふう)", r"hmm|umm|\(shout\) (うーん|んー|うん)"], None),
    14: ([r"what should i do", r"hmm|umm|let'?s see|in this case|\(shout\) (うーん|んー)"], None),
    15: ([r"not over|not yet|still|i can still|keep going|from here|it'?s not over|i won'?t lose|this is it"], r"\bwhy\b|sorry"),
    16: ([r"not over|isn'?t over|not yet|still|i won'?t lose|i can still|not giving up"], r"\bwhy\b|sorry"),
    52: ([r"do your best|i support|go for it|i'?m counting on you|protect|leave it to|i'?ll do it|i beg you|please"], r"don'?t"),
    53: ([r"do your best|i support|go for it|i'?m counting on you|protect|leave it to|i'?ll do it|i beg you|please"], r"don'?t"),
    54: ([r"do your best|i support|go for it|i'?m counting on you|protect|leave it to|i'?ll do it|i beg you|please"], r"don'?t"),
    57: ([r"bring it|come on|go ahead|i'?ll take|no problem|(it'?s|that'?s) fine|whatever|very well|understood",
          r"this is bad|this is tough|this is hard"], None),
    58: ([r"bring it|come on|go ahead|i'?ll take|no problem|(it'?s|that'?s) fine|whatever|very well|understood",
          r"this is bad|this is tough|this is hard|no way"], None),
    59: ([r"i'?m counting on you|i beg you|leave it to|go for it|please|i support"], r"don'?t"),
}
# the calls: the first cue the character has (apply_zero_vomap.FIGHT without its reaction lines and its fv07100 front trigger)
SKIP_CUES = re.compile(r"^(em|wt)")


def files(folder: Path, skin: str = "001", own_only: bool = False):
    """[(key 'Group/cue', cue, text, path)] of one skin, the skin's own first; skin 001 fills what it lacks (not with own_only)."""
    out, seen = [], set()
    for s in dict.fromkeys((skin,) if own_only else (skin, "001")):
        for f in sorted((folder / "Skins" / f"Skin {s}" / "Voices").rglob("*.ogg")):
            cue, _, text = f.stem.partition(" - ")
            key = f"{f.parent.name}/{cue}"
            if key not in seen:
                seen.add(key)
                out.append((key, cue, text, f))
    return out


def overrides(name):
    try:
        return json.loads(OVERRIDES.read_text(encoding="utf-8")).get(name, {})
    except FileNotFoundError:
        return {}


def picks(folder: Path, calls: dict, com: dict, skin: str = "001", own_only: bool = False):
    """{(kind, line): (path or None, text, why)} for one ZERO character. calls / com = apply_zero_vomap.FIGHT / COM."""
    have = files(folder, skin, own_only)
    by_cue = {}
    for key, cue, text, path in have:
        by_cue.setdefault(cue, (key, text, path))          # Fight lines sort before Other lines: a call's own folder wins
    talk = [(key, text, path) for key, cue, text, path in have if SKIP_CUES.match(cue) and not text.startswith("(shout) ") or
            SKIP_CUES.match(cue) and re.search(r"\(shout\) (はぁ|ふぅ|ふう|うーん|んー|うん)", text)]
    out, used = {}, {}                 # words already given, per kind of moment (lines sharing one SAYS entry)
    for kind, table in (("FIGHT", calls), ("COM", com)):
        for line, wanted in table.items():
            if kind == "FIGHT" and line in SAYS:
                continue
            cue = next((c for c in wanted if c in by_cue and not SKIP_CUES.match(c) and (c != "fv07100" or line == 141)), None)
            if cue:
                key, text, path = by_cue[cue]
                out[(kind, line)] = (path, text, f"call {key}")
            elif kind == "COM" or line in (19,):
                cue = next((c for c in wanted if c in by_cue), None)          # menu greetings: em10000 "nice to meet you" etc.
                if cue:
                    key, text, path = by_cue[cue]
                    out[(kind, line)] = (path, text, f"call {key}")
    for line, (wants, never) in SAYS.items():
        found = None
        for want in wants:
            ok = [t for t in talk if re.search(want, t[1], re.I) and not (never and re.search(never, t[1], re.I))]
            taken = used.setdefault(str((wants, never)), set())
            found = next((t for t in ok if t[0] not in taken), None) or (ok[0] if ok else None)   # each line its own words if it can
            if found:
                break
        if found:
            used[str((wants, never))].add(found[0])
            out[("FIGHT", line)] = (found[2], found[1], f"says {found[0]}")
    for spec, key in overrides(folder.name).items():
        kind, line = spec.split()
        if key is None:
            out[(kind, int(line))] = (None, "", "silent by hand")
        else:
            hit = next(((k, t, p) for k, c, t, p in have if k == key), None)
            if hit:
                out[(kind, int(line))] = (hit[2], hit[1], f"by hand {key}")
    return out


def review(name, chosen, out_dir=OUT):
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.csv"
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kind", "line", "DD2 says", "picked", "its words", "why"])
        for (kind, line), (src, text, why) in sorted(chosen.items(), key=lambda kv: (kv[0][0] != "FIGHT", kv[0][1])):
            w.writerow([kind, line, DD2.get(line, "") if kind == "FIGHT" else "", src.name if src else "", text, why])
    return path


if __name__ == "__main__":
    import apply_zero_vomap as zv
    names = sys.argv[1:] or sorted(d.name for d in zv.ZERO.iterdir() if d.name[:3].isdigit())
    for n in names:
        chosen = picks(zv.ZERO / n, zv.FIGHT, zv.COM)
        print(review(n, chosen), len(chosen), "lines")
