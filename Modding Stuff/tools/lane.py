"""Job lanes + work benches for the agent team (user 2026-11-24: "2 heavy lanes and 2 light lanes and a way they can
work on the same files for vgsim and add engine pieces to test before they get added to main").

LANES: 2 heavy slots (6000 MB each) + 2 light slots (1500 MB each). A job waits for a free slot of its kind, for enough
free RAM, and for nobody else holding one of its --targets (a set id, "I:", "engine", "vgsim-main", ...).
  python -E -X utf8 lane.py run heavy --who NAME --targets g_bt01,engine -- python -E -X utf8 script.py ...
  python -E -X utf8 lane.py status

BENCHES: a private copy of the vgsim code, our engine source or the add-on scripts, so several agents can change the
same files at once. vgsim benches get their own cache + runs, so test code never writes main's.
  python -E -X utf8 lane.py bench new NAME vgsim|engine|addon   -> Modding Stuff/bench_NAME/<kind>
  python -E -X utf8 lane.py bench build NAME AUTHOR_PACKAGE_DIR  bench engine -> output/engines/bench_NAME + self test
  python -E -X utf8 lane.py bench pull NAME                 main -> bench (3-way; conflict markers land in the bench only)
  python -E -X utf8 lane.py bench diff NAME                 what the bench changed
  python -E -X utf8 lane.py bench push NAME                 bench -> main (3-way; writes NOTHING on a conflict: pull, fix, push)
  python -E -X utf8 lane.py bench drop NAME                 remove the bench (unpushed changes are lost)
  python -E -X utf8 lane.py selftest
Run bench vgsim from inside bench_NAME (cwd first on sys.path): cd bench_NAME; python -E -X utf8 -m vgsim ...
"""
import ctypes
import filecmp
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import capped

TOOLS = Path(__file__).resolve().parent
WORK = TOOLS.parent
# same folder the hand-written heavy.lock / light.lock scripts use, so old scripts and this tool see each other
LOCKS = Path(os.environ.get("DD2_LANE_DIR", r"C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc"
                            r"\side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1"))
SLOTS = {"heavy": ("heavy.lock", "heavy2.lock"), "light": ("light.lock", "light2.lock")}
MB = {"heavy": 6000, "light": 1500}
SPARE_MB = 3000                         # free RAM that must stay after a job's whole cap is counted
# engine = OUR source; output/addon/engine/src is generated from it (+ the author's) by addon/make_addon_engine.py
KINDS = {"vgsim": TOOLS / "vgsim", "engine": WORK.parent / "Modding Stuff" / "engine" / "src",
         "addon": TOOLS / "addon"}
LINKED = {"vgsim": ("cache/art", "cache/lua_ai")}  # extracted game assets, no vgsim code in them: shared by junction
COPIED = {"vgsim": ("cache/carddb.pkl",)}          # the plain card db, so a new bench does not start with a rebuild
SKIP = {"__pycache__", "cache", "runs", "build"}
SKIP_EXT = (".pyc", ".obj", ".dll", ".exp", ".lib", ".map", ".exe", ".log")


# ---------------------------------------------------------------- lanes
class MEMSTAT(ctypes.Structure):
    _fields_ = [("len", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in (
        "total", "avail", "tpage", "apage", "tvirt", "avirt", "aext")]


def free_mb():
    m = MEMSTAT(len=ctypes.sizeof(MEMSTAT))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.avail // (1024 * 1024)


def pid_alive(pid):
    k32 = ctypes.windll.kernel32
    k32.OpenProcess.restype = ctypes.c_void_p
    h = k32.OpenProcess(0x00100000, False, pid)           # SYNCHRONIZE
    if not h:
        return False
    alive = k32.WaitForSingleObject(ctypes.c_void_p(h), 0) == 0x102     # WAIT_TIMEOUT = still running
    k32.CloseHandle(ctypes.c_void_p(h))
    return alive


def held():
    """{lock file name: text} of every lane lock; a lock whose recorded pid is dead is removed (hand-made locks have no pid)."""
    out = {}
    for names in SLOTS.values():
        for n in names:
            p = LOCKS / n
            try:
                text = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            pid = text.rpartition(" pid=")[2].strip()
            if pid.isdigit() and not pid_alive(int(pid)):
                p.unlink(missing_ok=True)
                continue
            out[n] = text
    return out


def holds(text, target):
    """Does a lock's text claim target? Lane locks: only their targets= list (a script PATH on I: claimed "I:" before,
    2026-12-04); hand-made locks have no list: any mention counts (install scripts still block "I:")."""
    i = text.rfind(" targets=")   # the lane's own field comes after the job's command
    if i < 0:
        return target.lower() in text.lower()
    return target.lower() in {t.lower() for t in text[i + 9:].split(" ", 1)[0].split(",") if t}


def take(kind, who, targets, what):
    """Block until a slot of this kind is ours; return its path."""
    said = 0
    while True:
        why = None
        others = held()
        clash = [f"{t!r} is held by {n}: {x}" for n, x in others.items() for t in targets if holds(x, t)]
        if clash:
            why = clash[0]
        elif free_mb() < MB[kind] + SPARE_MB:
            why = f"only {free_mb()} MB RAM free"
        else:
            for n in SLOTS[kind]:
                try:
                    fd = os.open(LOCKS / n, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                except (FileExistsError, PermissionError):  # PermissionError = Windows delete-pending while the holder releases
                    continue
                os.write(fd, f"{who} {what} targets={','.join(targets)} {time.strftime('%Y-%m-%dT%H:%M:%S')} "
                             f"pid={os.getpid()}".encode())
                os.close(fd)
                # two starters can both pass the clash check: look again now that our lock is visible
                if any(holds(x, t) for m, x in held().items() if m != n for t in targets):
                    (LOCKS / n).unlink()
                    why = "target taken at the same moment"
                    break
                return LOCKS / n
            else:
                why = "both slots busy: " + " | ".join(others.get(n, "?") for n in SLOTS[kind])
        if time.time() - said > 60:
            print(f"[lane] {kind} waiting: {why}", flush=True)
            said = time.time()
        time.sleep(1 + random.random())


def run(argv):
    kind, argv = argv[0], argv[1:]
    who, targets, mb = "?", [], MB[kind]
    while argv and argv[0] != "--":
        flag, val, argv = argv[0], argv[1], argv[2:]
        if flag == "--who":
            who = val
        elif flag == "--targets":
            targets = [t for t in val.split(",") if t]
        elif flag == "--mb":
            mb = min(int(val), MB[kind])
        else:
            sys.exit(f"unknown flag {flag}")
    cmd = argv[1:]
    if not cmd:
        sys.exit(__doc__)
    sys.exit(in_lane(kind, who, targets, mb, cmd))


def in_lane(kind, who, targets, mb, cmd, env=None):
    lock = take(kind, who, targets, " ".join(map(str, cmd))[:120])
    print(f"[lane] {lock.name} taken by {who} (cap {mb} MB)", flush=True)
    try:
        job = capped.cap_this_process(mb)  # noqa: F841 (handle stays open while the command runs)
        return subprocess.run(cmd, env=env).returncode
    finally:
        lock.unlink(missing_ok=True)
        print(f"[lane] {lock.name} released", flush=True)
        try:
            import clean_temp       # old temp folders from crashed / killed jobs (193 GB in TEMP by 2026-11-29)
            clean_temp.sweep()
        except Exception as e:      # never fail a finished job over the sweep
            print(f"[lane] temp sweep skipped: {e}", flush=True)


def status():
    locks = held()
    for names in SLOTS.values():
        for n in names:
            print(f"{n:12} {locks.get(n, 'free')}")
    print(f"RAM free     {free_mb()} MB")
    for b in sorted(WORK.glob("bench_*")):
        print(f"bench        {b.name[6:]}: {', '.join(k for k in KINDS if (b / k).is_dir())}")


# ---------------------------------------------------------------- benches
def files(root):
    out = set()
    for d, dirs, names in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP]
        out |= {(Path(d) / n).relative_to(root).as_posix() for n in names if not n.lower().endswith(SKIP_EXT)}
    return out


def pmap(fn, items):
    """fn over items on 16 threads: per-file disk time, not Python, is what makes a bench slow."""
    with ThreadPoolExecutor(16) as ex:
        return list(ex.map(fn, items))


def data(p):
    return p.read_bytes() if p.is_file() else None


def put(p, b):
    if b is None:
        p.unlink(missing_ok=True)
    else:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b)


def merge3(mine, base, theirs):
    """(bytes, clean) from git merge-file; binary or added/deleted on both sides = not clean, mine kept."""
    if None in (mine, base, theirs) or b"\0" in mine or b"\0" in theirs:
        return mine, False
    with tempfile.TemporaryDirectory() as t:
        for n, b in (("mine", mine), ("base", base), ("theirs", theirs)):
            Path(t, n).write_bytes(b)
        r = subprocess.run([next((g for g in (r"C:\Program Files\Git\cmd\git.exe", r"C:\Program Files\Git\bin\git.exe") if os.path.exists(g)), "git"),   # not devkitPro's msys2 git (2026-11-29)
                            "merge-file", "-p", "-L", "dst", "-L", "base", "-L", "src",
                            str(Path(t, "mine")), str(Path(t, "base")), str(Path(t, "theirs"))], capture_output=True)
    if r.returncode < 0 or r.returncode > 127:
        sys.exit("git merge-file failed: " + r.stderr.decode(errors="replace"))
    return r.stdout, r.returncode == 0


def sync(dst, src, base, markers):
    """Bring src's changes since base into dst. Returns (changed files, conflict files).
    markers=False (push to main): any conflict = nothing is written at all."""
    todo, conflicts = {}, []
    for f, d, s, b in pmap(lambda f: (f, data(dst / f), data(src / f), data(base / f)),
                           sorted(files(dst) | files(src) | files(base))):
        if s == b or s == d:
            continue
        if d == b:
            todo[f] = s
            continue
        merged, clean = merge3(d, b, s)
        if not clean:
            conflicts.append(f)
            if not markers:
                continue
        todo[f] = merged
    if conflicts and not markers:
        return [], conflicts
    for f, b in todo.items():
        put(dst / f, b)
    return sorted(todo), conflicts


def mirror(src, dst):
    """dst becomes a copy of src (only the files() view: cache / runs / pyc are left alone)."""
    want = files(src)
    for f in files(dst) - want:
        (dst / f).unlink()

    def one(f):
        if not (dst / f).is_file() or not filecmp.cmp(src / f, dst / f, shallow=False):
            put(dst / f, (src / f).read_bytes())
    pmap(one, want)


def bench(argv):
    verb, name = argv[0], argv[1]
    root = WORK / f"bench_{name}"
    if verb == "new":
        kind = argv[2]
        main, mine, base = KINDS[kind], root / kind, root / f".base_{kind}"
        if mine.exists():
            sys.exit(f"{mine} already exists")
        mirror(main, mine)
        mirror(main, base)
        if kind == "vgsim":
            (mine / "cache").mkdir(exist_ok=True)       # private: bench code never writes main's card db or run outputs
            (mine / "runs").mkdir(exist_ok=True)
        for n in LINKED.get(kind, ()):
            if (main / n).is_dir():
                subprocess.run(["cmd.exe", "/c", "mklink", "/J", str(mine / n), str(main / n)], check=True,
                               stdout=subprocess.DEVNULL)
        for n in COPIED.get(kind, ()):
            if (main / n).is_file():
                shutil.copy2(main / n, mine / n)        # copy2 keeps the time stamp the staleness check reads
        print(f"bench ready: {mine}")
        return
    kinds = [k for k in KINDS if (root / k).is_dir()]
    if not kinds:
        sys.exit(f"no bench {root}")
    if verb == "drop":
        for kind in kinds:
            for n in LINKED.get(kind, ()):
                if (root / kind / n).exists():
                    os.rmdir(root / kind / n)      # removes the junction only, never main's cache / runs
        shutil.rmtree(root)
        print(f"bench {name} removed")
        return
    if verb == "build":
        out = WORK / "output" / "engines" / f"bench_{name}"
        script = root / "addon" / "make_addon_engine.py"
        env = dict(os.environ)
        if (root / "engine").is_dir():
            env["DD2_ENGINE_SRC"] = str(root / "engine")
        rc = in_lane("heavy", name, [f"bench_{name}"], MB["heavy"],
                     [sys.executable, "-E", "-X", "utf8", str(script if script.is_file() else TOOLS / "addon" / script.name),
                      str(Path(argv[2]).resolve()), str(out)], env)
        if rc:
            sys.exit(rc)
        log = out / "selftest.log"
        subprocess.run([str(WORK / "output" / "addon" / "engine" / "selftest.exe"), str(out / "dinput8.dll"),
                        str(WORK.parent / "VGDD2.exe"), str(log)], capture_output=True)
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines() if log.is_file() else ["no self test log"]
        fails = [x for x in lines if x.startswith("  FAIL")] or ([] if lines[-1].endswith(" 0 failed") else [lines[-1]])
        for x in fails or [f"{lines[-1]} ({out / 'dinput8.dll'})"]:
            print(x)
        sys.exit(1 if fails else 0)
    bad = False
    for kind in kinds:
        main, mine, base = KINDS[kind], root / kind, root / f".base_{kind}"
        if verb == "diff":
            ch = sorted(filter(None, pmap(lambda f: f if data(mine / f) != data(base / f) else None,
                                          files(mine) | files(base))))
            print(f"{kind}: {len(ch)} changed" + "".join(f"\n  {f}" for f in ch))
        elif verb == "pull":
            ch, conf = sync(mine, main, base, markers=True)
            mirror(main, base)
            print(f"{kind}: pulled {len(ch)} file(s) from main" + "".join(f"\n  CONFLICT (markers in bench): {f}" for f in conf))
        elif verb == "push":
            # engine / addon source feeds every engine + add-on build: wait for those jobs, not only for other pushes
            lock = take("light", f"push-{name}", [f"{kind}-main"] if kind == "vgsim" else ["engine", "addon"],
                        f"bench push {name}")
            try:
                left = [f for f in files(mine) if b"<<<<<<< dst" in (mine / f).read_bytes()]
                if left:
                    ch, conf = [], left
                else:
                    ch, conf = sync(main, mine, base, markers=False)
                if conf:
                    bad = True
                    print(f"{kind}: NOT pushed, nothing written. Run 'bench pull {name}', fix these, test, push again:"
                          + "".join(f"\n  {f}" for f in conf))
                else:
                    mirror(main, mine)      # main now holds both sides: the bench and its base catch up
                    mirror(main, base)
                    print(f"{kind}: pushed {len(ch)} file(s) to main" + "".join(f"\n  {f}" for f in ch))
            finally:
                lock.unlink(missing_ok=True)
        else:
            sys.exit(__doc__)
    sys.exit(1 if bad else 0)


# ---------------------------------------------------------------- self-check
def selftest():
    global LOCKS
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        LOCKS = t
        a = take("heavy", "a", ["set_x"], "job")
        b = take("heavy", "b", ["set_y"], "job")
        assert {a.name, b.name} == set(SLOTS["heavy"]) and len(held()) == 2
        lane_lock = r"c python I:\x\cab.py targets=cab_testers 2026-12-04T03:00:00 pid=1"
        assert not holds(lane_lock, "I:") and holds(lane_lock, "cab_testers")       # a path is no claim
        assert holds("adopt-13 install I: 1.8.42-T step checks", "I:")              # hand-made lock: any mention
        (t / "light.lock").write_text("dead job pid=999999", encoding="utf-8")      # dead holder is cleared
        assert "light.lock" not in held()
        a.unlink(), b.unlink()
        main, mine, base = t / "main", t / "mine", t / "base"
        put(main / "f.py", b"one\ntwo\nthree\nfour\nfive\n")
        put(main / "g.py", b"g\n")
        mirror(main, mine), mirror(main, base)
        put(mine / "f.py", b"ONE\ntwo\nthree\nfour\nfive\n")          # bench edits the top
        put(main / "f.py", b"one\ntwo\nthree\nfour\nFIVE\n")          # main edits the bottom of the same file
        put(mine / "new.py", b"n\n")
        assert sync(main, mine, base, markers=False) == (["f.py", "new.py"], [])
        assert data(main / "f.py") == b"ONE\ntwo\nthree\nfour\nFIVE\n" and data(main / "new.py") == b"n\n"
        mirror(main, mine), mirror(main, base)
        put(mine / "g.py", b"bench\n")
        put(main / "g.py", b"main\n")                                    # same line both sides
        assert sync(main, mine, base, markers=False) == ([], ["g.py"]) and data(main / "g.py") == b"main\n"
        ch, conf = sync(mine, main, base, markers=True)
        assert conf == ["g.py"] and b"<<<<<<< dst" in data(mine / "g.py")
    print("lane selftest ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["run"] and len(a) > 1 and a[1] in SLOTS:
        run(a[1:])
    elif a[:1] == ["status"]:
        status()
    elif a[:1] == ["bench"] and len(a) >= (4 if a[1] in ("new", "build") else 3):
        bench(a[1:])
    elif a[:1] == ["selftest"]:
        selftest()
    else:
        sys.exit(__doc__)
