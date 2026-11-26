"""Transcribe voice lines with Buzz's bundled whisper-cli (large-v3-turbo, Japanese) -> output/work/voice_text/text.json {set: {"FIGHT"|"COM": {line: text}}}. Resumes.

Sets: ex_NN = Vanguard EX character NN (BTL = FIGHT, COM); dd_NNN = Dear Days 2 slot NNN from the fighters mod, or the retail game;
zero_NNN = Vanguard ZERO character NNN, skin 001 (FIGHT / OTHER / HOME keyed by cue name, e.g. "fv02000"; .ogg through ffmpeg).
python -E -X utf8 transcribe_voices.py SET [SET ...]
"""
import json
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = WORK.parent
sys.path[:0] = [str(WORK / "tools" / "mod_pipeline"), str(WORK / "tools"), str(WORK / "tools" / "donor_modtool")]
import make_cpu_art  # noqa: E402
import make_mod  # noqa: E402
import modtool  # noqa: E402

CLI = r"E:\Program Files (x86)\Buzz\_internal\buzz\whisper_cpp\whisper-cli.exe"
MODEL = r"F:\Buzz\Cache\models\models--ggerganov--whisper.cpp\blobs\1fc70f774d38eb169993ac391eea357ef47c88757ef72ee5943879b7e8e2bc69"
EX = WORK / "analysis" / "extracted" / "Vanguard EX audio" / "Voices"
ZERO = Path(r"B:\Cardfight Vanguard\Cardfight Vanguard Zero\Vanguard ZERO Audio\Voices")
OUT = WORK / "output" / "work" / "voice_text"
BATCH = 30
FIGHT, COM = 147, 20


def is_silent(data):
    return len(data) < 8000


def ex_lines(ex_id):
    folder = next(p for p in EX.iterdir() if p.name.startswith(ex_id + " "))
    for kind, sub, tag in (("FIGHT", "Battle", "BTL"), ("COM", "Common", "COM")):
        for f in sorted((folder / sub).glob(f"VO_{ex_id}_{tag}_*.wav")):
            yield kind, int(f.stem[-3:]), f.read_bytes()


def zero_lines(zero_id):
    folder = next(p for p in ZERO.iterdir() if p.name.startswith(zero_id + " ")) / "Skin 001"
    for kind, sub in (("FIGHT", "2 Fight lines"), ("OTHER", "3 Other lines"), ("HOME", "1 Home lines")):
        for f in sorted((folder / sub).glob("*.ogg")):
            wav = subprocess.run(["ffmpeg", "-v", "quiet", "-i", str(f), "-ac", "1", "-ar", "16000", "-f", "wav", "-"], capture_output=True).stdout
            yield kind, f.stem, wav


def dd_lines(slot, files, arc):
    for kind, count, pattern in (("FIGHT", FIGHT, "sound/vo/vo_{s:03d}_fight/VO_{s:03d}_FIGHT_{n:03d}.wav"), ("COM", COM, "sound/vo/common/VO_{s:03d}_COM_{n:03d}.wav")):
        for n in range(1, count + 1):
            path = pattern.format(s=slot, n=n)
            key = tuple(make_mod.path_hash(path.lower())) if False else tuple(make_mod.path_hash(path))
            data = files[key][1] if key in files else None
            if data is None:
                try:
                    data = arc.read(arc.by_path(path))
                except Exception:
                    data = None
            if data is not None:
                yield kind, n, data


def main():
    store = OUT / "text.json"
    OUT.mkdir(parents=True, exist_ok=True)
    text = json.loads(store.read_text(encoding="utf-8")) if store.exists() else {}
    files = make_cpu_art.package()
    modtool.set_home(tempfile.mkdtemp(prefix="vt_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    for name in sys.argv[1:]:
        lines = list(ex_lines(name[3:]) if name.startswith("ex_") else zero_lines(name[5:]) if name.startswith("zero_") else
                     dd_lines(int(name[3:]), files, arc))
        done = text.setdefault(name, {})
        for kind, *_ in lines:
            done.setdefault(kind, {})
        todo = []
        for kind, n, data in lines:
            if str(n) in done[kind]:
                continue
            if is_silent(data):
                done[kind][str(n)] = ""
                continue
            todo.append((kind, n, data))
        print(name, len(lines), "lines,", len(todo), "to do", flush=True)
        for at in range(0, len(todo), BATCH):
            with tempfile.TemporaryDirectory(prefix="vt_") as tmp:
                tmp = Path(tmp)
                args = [CLI, "-m", MODEL, "-l", "ja", "-otxt", "-np", "-nt"]
                chunk = todo[at:at + BATCH]
                for kind, n, data in chunk:
                    f = tmp / f"{kind}_{n:03d}.wav" if isinstance(n, int) else tmp / f"{kind}_{n}.wav"
                    f.write_bytes(data)
                    args += ["-f", str(f)]
                subprocess.run(args, capture_output=True, cwd=tmp)
                for kind, n, _ in chunk:
                    t = tmp / (f"{kind}_{n:03d}.wav.txt" if isinstance(n, int) else f"{kind}_{n}.wav.txt")
                    done[kind][str(n)] = t.read_text(encoding="utf-8", errors="replace").strip() if t.exists() else "?"
            store.write_text(json.dumps(text, ensure_ascii=False, indent=0), encoding="utf-8")
            print(" ", name, min(at + BATCH, len(todo)), "of", len(todo), flush=True)
    print("DONE", {k: sum(1 for v in d.get("FIGHT", {}).values() if v) for k, d in text.items()}, flush=True)


if __name__ == "__main__":
    main()
