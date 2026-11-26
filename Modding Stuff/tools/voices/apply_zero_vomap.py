"""Dear Days 2 voice files for a Vanguard ZERO character, by what each line says (ZERO Aichi / Kai / Ren transcribed with
transcribe_voices.py zero_101 zero_102 zero_112, read against the Dear Days 2 lines of output/work/voice_text/text.json).
ZERO names its fight lines by cue (fv06000 = "attack the vanguard", sk10000 = "Stride Generation", ...), the same for every
character and skin. A Dear Days 2 line takes the first cue in its list that this character has; lines ZERO never says (guard,
no guard, orders, power plus, D-era mechanics) stay silent. Menu (COM) lines only play for fighters up to 57.

python -E -X utf8 apply_zero_vomap.py "<ZERO Characters>/117 Christopher Lo" OUT_DIR [--skin 001]
writes OUT_DIR/VO_000_FIGHT_LLL.wav and VO_000_COM_LLL.wav (mono 16-bit 48 kHz; make_custom_fighter.py takes them for any number).
"""
import array
import hashlib
import shutil
import subprocess
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice_meaning  # noqa: E402  (2026-11-16: reactions picked by what they say; FIGHT's em / wt cues are not used for those)

# 2026-11-13: the user regrouped ZERO per character: Characters/<id name>/Skins/Skin NNN/Voices/<group>/<kind>/<cue> - <text>.ogg
# (the old "Vanguard ZERO Audio/Voices/<id name>/Skin NNN/<kind>/<cue>.ogg" is gone); unnamed ones sit in "Other unnamed/<id>"
ZERO = Path(r"B:\Cardfight Vanguard\Cardfight Vanguard Zero\Vanguard ZERO\Characters")
FINAL = ["em50000", "em00002"]
SIGNATURE = ["fv02001", "fv02002", "fv02003"]
FIGHT = {1: ["fv00000"], 2: ["fv00001"], **{n: FINAL for n in range(3, 13)},
         13: ["wt00000", "em40000"], 14: ["em40000", "wt00000"], 15: ["em00004", "wt00001", "wt00000"], 16: ["em00001", "em00004"],
         17: ["fv05000"], 18: ["fv05000", "fv05001"],
         20: ["fv01000"], 21: ["fv01000"], 22: ["fv01000"], 23: ["fv01000"],
         **{n: ["fv06000"] for n in range(24, 28)}, **{n: ["fv06100"] for n in range(28, 32)}, **{n: ["fv06200"] for n in range(32, 36)},
         36: FINAL, 37: FINAL, 38: ["fv02000"], 39: ["fv02000"], 40: ["fv02000"], 41: SIGNATURE,
         42: ["fv03001", "fv03000"], 43: ["fv03002", "fv03000"], 44: ["fv03000"], 45: ["fv03003", "fv03000"],
         46: ["sk01001"], 47: ["sk01000"], 48: ["fv04000"], 49: ["fv04000"], 50: ["fv04000"], 51: ["fv04000"],
         55: ["sk00000"], 56: ["sk00000"], 60: ["fv07000"], 61: ["fv07000"], 62: ["fv08000"], 63: ["fv08001", "fv08000"],
         64: ["fv09300"], 65: ["fv09400", "fv09300"], 66: ["fv09100"], 67: ["fv09100"], 68: ["fv09000"], 69: ["fv09000"],
         73: ["fv09200"], 74: ["fv09200"], 79: ["dm00001", "dm00000"], 80: ["dm00002", "dm00000"], 81: ["dm10000", "dm00003"],
         86: ["sk11000"], 87: ["sk11001"], 89: ["sk12000"], 96: ["sk10000"], 117: ["sk05000"], 118: ["sk08000"], 119: ["sk06000"],
         121: FINAL, 122: ["fe10000"], 123: ["fe10001", "fe10000"], 124: ["em30000"], 125: ["em30000"],
         126: ["fe00000"], 127: ["fe00002", "fe00001"], 128: ["fe00003", "fe00000"], 129: ["gt00001", "gt00000"],
         130: SIGNATURE, 131: ["fv02002", *SIGNATURE], 132: ["fv02003", *SIGNATURE], 133: FINAL, 134: ["fv10000", *FINAL],
         135: ["fv04000"],
         # 2026-11-13 (user: "find a place for all of them"): Dear Days 2 lines ZERO has no line of the same words for take the
         # reaction that fits the moment: guard = cheering the guardian on, no guard = bracing, intercept = sending the unit,
         # front / over trigger = the plain "I got it!", power / critical plus = a pleased shout
         52: ["em09000", "em17001"], 53: ["em09001", "em09000", "em17001"], 54: ["em17001", "em09000"],
         57: ["em08000", "em00001"], 58: ["em05000", "em08000", "em00001"], 59: ["em25000", "em17001"],
         70: ["fv07100"], 71: ["fv07100"], 72: ["fv07100"],
         75: ["em00000"], 76: ["em17000", "em00000"], 77: ["em03000", "em00000"], 78: ["em17000", "em03000"],
         # 2026-11-14, files past the game's lines: engine 10.6.160 plays them (skins.c) for a fighter that has one. No fallbacks:
         # a missing one keeps the game's line (drive check) or none. 136 Legion, 138 Soul Charge, 139 / 140 2nd / 3rd drive check
         136: ["sk07000"], 137: ["sk07001"], 138: ["sk02000"], 139: ["fv07200"], 140: ["fv07300"],
         # 2026-11-16 engine 10.6.187: the 1st check of a drive of 2+ ("First check!"; a single drive keeps 60 / 61)
         141: ["fv07100"]}
# 2026-11-14 (user: "all the zero and ex to have all voice lines we can find even if we need to make some"): a fight line no source
# has takes another line of the same fighter that fits the moment (orders / equip / D-era mechanics = the skill line, over trigger =
# front trigger, 2nd / 3rd check = drive check, EX stand trigger = EX's "Stand!", EX power / critical plus = EX's "Lucky!").
# Soul Charge 138, 141 (1st check) and the free 142-147 stay empty without a source: the engine keeps the game's line or none.
# 2026-11-16: power / critical plus took 86 = EX "ロック!" (Lock!; one transcript misheard it as "Lucky!"): now the skill line, which
# is what raises the power
FALLBACK = {15: [13, 14], 16: [14, 13], 57: [58], 58: [57], 59: [52, 53], 72: [71, 70], 73: [20], 74: [20],
            **{n: [48, 49] for n in (75, 76, 77, 78)},
            **{n: [48, 49] for n in (82, 83, 84, 85, 88, *range(90, 120), 120, 136)}, 139: [61, 60], 140: [60, 61]}
# COM 1 says the game's title: silent. 2-9 are menu prompts ZERO has no equal for.
COM = {5: ["gt00001"], 10: ["em10000"], 11: ["fe00002"], 12: ["gt00000"], 13: ["gt00005", "gt00001"], 14: ["gt00001"],
       15: ["gt00002", "gt00001"], 16: ["em10000"], 17: ["gt00003", "gt00001"], 18: ["gt00001"], 19: ["gt00004", "gt00001"],
       20: ["gt00001"]}


def cues(folder: Path, skin: str, own_only: bool = False):
    """{cue: .ogg} of one skin; cues the skin lacks come from skin 001 (not with own_only: an outfit's lines over the fighter's)."""
    out = {}
    for s in dict.fromkeys((skin,) if own_only else ("001", skin)):
        for f in (folder / "Skins" / f"Skin {s}" / "Voices").rglob("*.ogg"):
            out[f.stem.split(" - ")[0]] = f
    return out


def quiet(wav: Path) -> bool:
    """missing, or a placeholder (EX: all-zero 4844 bytes; DD1 ports: 0.22 s near-silence)"""
    if not wav.exists():
        return True
    with wave.open(str(wav)) as w:
        if w.getsampwidth() != 2:
            return False
        samples = array.array("h", w.readframes(w.getnframes()))
    return max(map(abs, samples), default=0) < 200


CACHE = Path(__file__).resolve().parents[2] / "output" / "cache" / "zero_wav"


def convert(src: Path, dst: Path):
    """ogg -> mono 16-bit 48 kHz wav; kept in CACHE by source path / size / date (2026-11-14: one ffmpeg per line was ~10 min of
    every build_ex_fighters run for the 36 ZERO sets)"""
    st = src.stat()
    cached = CACHE / (hashlib.sha1(f"{src}|{st.st_size}|{st.st_mtime_ns}".encode()).hexdigest() + ".wav")
    if not cached.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = cached.with_suffix(".tmp.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ac", "1", "-ar", "48000", "-sample_fmt", "s16", str(tmp)],
                       check=True)
        tmp.replace(cached)
    shutil.copyfile(cached, dst)


def fill(out: Path, folder: Path = None) -> int:
    """Lines missing or silent in OUT (a fighter's voices/DD2): first FOLDER's ZERO cue (an EX fighter ZERO has too), then FALLBACK.
    Only empty lines are written, so it can run on every build."""
    names = sorted(out.glob("VO_*_*_*.wav"))
    prefix = names[0].name[:6] if names else "VO_000"
    path = lambda kind, line: out / f"{prefix}_{kind}_{line:03d}.wav"
    n = 0
    if folder:
        for (kind, line), (src, _, _) in voice_meaning.picks(folder, FIGHT, COM).items():
            if src and quiet(path(kind, line)):
                convert(src, path(kind, line))
                n += 1
    for line, others in FALLBACK.items():
        src = next((path("FIGHT", o) for o in others if not quiet(path("FIGHT", o))), None)
        if src and quiet(path("FIGHT", line)):
            shutil.copyfile(src, path("FIGHT", line))
            n += 1
    return n


def build(folder: Path, out: Path, skin: str = "001", own_only: bool = False) -> int:
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for (kind, line), (src, _, _) in voice_meaning.picks(folder, FIGHT, COM, skin, own_only).items():
        if src:
            convert(src, out / f"VO_000_{kind}_{line:03d}.wav")
            n += 1
    return n if own_only else n + fill(out)     # an outfit's missing lines are the fighter's own


if __name__ == "__main__":
    args = sys.argv[1:]
    skin = args[args.index("--skin") + 1] if "--skin" in args else "001"
    print(build(Path(args[0]), Path(args[1]), skin), "lines written")
