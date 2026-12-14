# Job Status: dark-mode dashboard showing what DD2 modding jobs are doing right now, with process stop controls.
#   pythonw "I:\Dear Days 2 Modded\Modding Stuff\tools\job_status.pyw"
import ctypes
import ctypes.wintypes as wt
import hashlib
import json
import os
import re
import subprocess
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

GAME = Path(r"I:\Dear Days 2 Author")
TP = Path(r"I:\Dear Days 2 Author Package\Tester Pack")
MS = Path(r"I:\Dear Days 2 Modded\Modding Stuff")
LOCKS = Path(r"C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1")
LOG_DIRS = [
    TP / "logs",
    MS / "output" / "addon",
    MS / "output" / "donor224",
    MS / "output" / "kaleb" / "logs",
    MS / "output" / "job_logs",   # 2026-12-10: + Kaleb's logs + job_logs (tools/run_logged.ps1: a terminal run's own lines)
]
JOB_LOGS = MS / "output" / "job_logs"
ENGINES = {  # sha1 -> name of the engine on I:
    "9ff6886e2e3ca2cdc52463afa44d7a879642d632": "vt74 (1.8.25-T on DZ-BT12.3.1)",
    "9e831d321fb89f3123e38279a13278013bf25d14": "vt73 (1.8.23-T: Taiyou voice + GoldenKnight CPU + CPU G guard)",
    "56405c43ba76baeaed409df1ebe427e1f80124f2": "vt71 (1.8.22-T)",
    "a927f9d245c68255a64d3f07d5919073e3c9b4f6": "vt69gt = vt69 + G GUARD tab / G key card TEST",
    "3a6b2c6bc1f5ca07538ea7efa163e59a2ffcaf90": "vt69 (1.8.21-T normal)",
    "266a2cdf793597d497335de00d083a479c841936": "vt63 (1.8.18-T normal)",
    "86c643fb011200ea325a16d8fbf8de064589171a": "G guard glow-pick TEST",
    "378f945a5c1669ec5b8dcf0c743e0e92c65f2bd0": "vt63g3 = vt63 + G guard from the G zone TEST (round 3)",
    "66f10dfee4d1e4dd35aa9377807ef719b979d121": "vt63g2 = vt63 + G guard from the G zone TEST",
    "b529de782667a9451b466c57a5699c6b45ea6e68": "vt64 (testers' 1.8.18)",
}
JOB_WORDS = ("modding stuff", "tester pack", "dear days 2 author", "robocopy", "cl.exe", "selftest")
TRACKED_EXES = frozenset({
    "powershell.exe", "pwsh.exe", "python.exe", "pythonw.exe",
    "robocopy.exe", "cl.exe", "cmd.exe", "install-addon.exe", "modtool.exe",
})

# 2026-12-10 (user: "it dont show what u see"): what each job IS, in words (first match wins), and the step it is on
_RAW_STEPS = [
    (r"install_i_\S*\.ps1", "I: install (backup -> save check -> install folder -> add-on check -> author installer)"),
    (r"pack_kaleb\S*\.ps1", "Kaleb pack: 1.8.53-T pack with Kaleb on + the install checks"),
    (r"check_kaleb_pack\.ps1", "Kaleb pack: the install checks"),
    (r"pack_install_\S*\.ps1", "pack + install on I:"),
    (r"build_1_8_\d+\.ps1\s+pack", "building the add-on pack"),
    (r"build_1_8_\d+\.ps1\s+engine", "building the add-on engine"),
    (r"build_tristen_engine\.ps1|build_engine\.ps1", "building a test engine"),
    (r"build_set\.ps1", "building a set (run_set)"),
    (r"make_tester_addon\.py", "packing the add-on (every set, faces, decks)"),
    (r"make_addon_engine\.py", "building the add-on engine (C compile + self test)"),
    (r"check_addon_build\.py", "checking every add-on card the way the installer builds them (slow)"),
    (r"cab_1_8_\d+\.py", "add-on build check (check_addon_build)"),
    (r"gates_1_8_\d+\.py", "install gates (text-row gate, race rows, HD faces)"),
    (r"check_eot_gb_\S*\.py|check_ccgb_\S*\.py", "install gates (end-of-turn / GB / Counter Charge rows)"),
    (r"check_rp_faceplates\.py", "install gate (RP faceplates)"),
    (r"save_convert_\d+\.py", "save id check (already converted = fine)"),
    (r"fanmod|addon_install\.py|install-addon\.exe|install\.exe", "the author's installer (cards, icons, packs, fighters)"),
    (r"run_set\.py\s+(\S+)", "set build: {0}"),
    (r"-m\s+unittest\s+(\S+)", "vgsim tests: {0}"),
    (r"-m\s+vgsim\s+(\S+)", "vgsim {0}"),
    (r"selftest", "engine self test"),
    (r"cl\.exe", "compiling the engine (cl.exe)"),
    (r"robocopy\s+\"?([^\"]+?)\"?\s+\"?([A-Z]:[^\"]+?)\"?\s+/", "copying files: {0} -> {1}"),
    (r"lane\.py\s+run\s+(\w+)\s+--who\s+(\S+)", "lane job ({0} lane, {1})"),
]
STEPS = [(re.compile(pat, re.I), text) for pat, text in _RAW_STEPS]
PROGRESS = re.compile(r"^(.*?)(\d+)\s*/\s*(\d+)\s*$")
PCT_RE = re.compile(r"\[[#.]+\]\s*(\d+)\s*%")
PCT_RAW_RE = re.compile(r"\b(\d{1,3}(?:\.\d+)?)\s*%")
DLL_VER_RE = re.compile(rb"10\.6\.\d+\+vt\d+")

# Theme palette (Catppuccin Mocha / Tokyo Night inspired)
BG_BASE = "#13151c"
BG_SURFACE = "#1b1e29"
BG_ELEVATED = "#242837"
BG_INPUT = "#181a24"
BORDER = "#2f3549"
FG_TEXT = "#e2e6f3"
FG_MUTED = "#7f87a2"
ACCENT_BLUE = "#7aa2f7"
ACCENT_CYAN = "#7dcfff"
ACCENT_GREEN = "#9ece6a"
ACCENT_AMBER = "#e0af68"
ACCENT_RED = "#f7768e"
ACCENT_PURPLE = "#bb9af7"

# Win32 API setup for fast in-process enumeration (avoids spawning powershell.exe every refresh)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
_ntdll = ctypes.WinDLL("ntdll", use_last_error=True)
_TH32CS_SNAPPROCESS = 0x00000002
_PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
_PROCESS_COMMAND_LINE_INFORMATION = 60
_STATUS_INFO_LENGTH_MISMATCH = -1073741820
_EPOCH_DIFF_100NS = 116444736000000000


class _PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wt.DWORD),
        ("cntUsage", wt.DWORD),
        ("th32ProcessID", wt.DWORD),
        ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
        ("th32ModuleID", wt.DWORD),
        ("cntThreads", wt.DWORD),
        ("th32ParentProcessID", wt.DWORD),
        ("pcPriClassBase", ctypes.c_long),
        ("dwFlags", wt.DWORD),
        ("szExeFile", wt.WCHAR * 260),
    ]


class _UNICODE_STRING(ctypes.Structure):
    _fields_ = [("Length", wt.USHORT), ("MaximumLength", wt.USHORT), ("Buffer", wt.LPWSTR)]


def _snapshot_processes():
    """Return (game_running, procs_dict) using Win32 Toolhelp32 + NtQueryInformationProcess."""
    game_running = False
    procs = {}
    snap = _kernel32.CreateToolhelp32Snapshot(_TH32CS_SNAPPROCESS, 0)
    if snap == wt.HANDLE(-1).value:
        raise OSError(ctypes.get_last_error(), "CreateToolhelp32Snapshot failed")
    try:
        pe = _PROCESSENTRY32W()
        pe.dwSize = ctypes.sizeof(pe)
        ok = _kernel32.Process32FirstW(snap, ctypes.byref(pe))
        ft_create, ft_exit, ft_kern, ft_user = wt.FILETIME(), wt.FILETIME(), wt.FILETIME(), wt.FILETIME()
        buf = ctypes.create_string_buffer(8192)
        ret_len = wt.DWORD()
        while ok:
            exe = pe.szExeFile.lower()
            if "vgdd2" in exe:
                game_running = True
            elif exe in TRACKED_EXES:
                pid = pe.th32ProcessID
                h = _kernel32.OpenProcess(_PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
                if h:
                    try:
                        st = _ntdll.NtQueryInformationProcess(
                            h, _PROCESS_COMMAND_LINE_INFORMATION, buf, len(buf), ctypes.byref(ret_len)
                        )
                        if st == _STATUS_INFO_LENGTH_MISMATCH and ret_len.value > len(buf):
                            buf = ctypes.create_string_buffer(ret_len.value)
                            st = _ntdll.NtQueryInformationProcess(
                                h, _PROCESS_COMMAND_LINE_INFORMATION, buf, len(buf), ctypes.byref(ret_len)
                            )
                        cmd = _UNICODE_STRING.from_buffer(buf).Buffer if st == 0 else None
                        if cmd:
                            cmd_l = cmd.lower()
                            if (
                                any(w in cmd_l for w in JOB_WORDS)
                                and "mcp_server" not in cmd_l
                                and "job_status" not in cmd_l
                                and "get-ciminstance win32_process" not in cmd_l
                            ):
                                start_ts = time.time()
                                if _kernel32.GetProcessTimes(
                                    h, ctypes.byref(ft_create), ctypes.byref(ft_exit), ctypes.byref(ft_kern), ctypes.byref(ft_user)
                                ):
                                    raw = (ft_create.dwHighDateTime << 32) | ft_create.dwLowDateTime
                                    start_ts = (raw - _EPOCH_DIFF_100NS) / 10_000_000.0
                                procs[pid] = (pe.th32ParentProcessID, start_ts, cmd)
                    finally:
                        _kernel32.CloseHandle(h)
            ok = _kernel32.Process32NextW(snap, ctypes.byref(pe))
    finally:
        _kernel32.CloseHandle(snap)
    return game_running, procs


def what(cmd):
    c = cmd.replace('"', "")
    for pat, text in STEPS:
        m = pat.search(cmd) or pat.search(c)
        if m:
            groups = [g or "" for g in m.groups()]
            return text.format(*(groups if "copying" in text else [g.split("\\")[-1] for g in groups]))
    return None


def took(start_ts):
    sec = max(0, int(time.time() - start_ts))
    return f"{sec // 3600}h{sec % 3600 // 60:02d}m" if sec >= 3600 else f"{sec // 60}m{sec % 60:02d}s"


def squeeze(lines):
    """runs of progress lines ("Building cards: 12/6395") become their last line + a bar"""
    out = []
    for t in lines:
        m = PROGRESS.match(t)
        if m and int(m.group(3)) > 0:
            n, of = int(m.group(2)), int(m.group(3))
            fill = min(30, max(0, 30 * n // of))
            bar = "#" * fill + "." * (30 - fill)
            line = f"{m.group(1)}{n}/{of}  [{bar}] {100 * n // of} %"
            pm = PROGRESS.match(out[-1].split("  [")[0]) if out else None
            if pm and pm.group(1) == m.group(1):
                out[-1] = line
                continue
            out.append(line)
        else:
            out.append(t)
    return out


def read_text(f):
    b = f.read_bytes()
    enc = "utf-16" if b[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    return b.decode(enc, errors="replace")


def read_tail_text(f, size, max_bytes=262144):
    """Read full file if small, or only the trailing max_bytes for large log files."""
    if size <= max_bytes:
        return read_text(f)
    with f.open("rb") as fp:
        bom = fp.read(2)
        if bom == b"\xff\xfe":
            enc, start = "utf-16-le", max(2, (size - max_bytes) & ~1)
        elif bom == b"\xfe\xff":
            enc, start = "utf-16-be", max(2, (size - max_bytes) & ~1)
        else:
            enc, start = "utf-8", max(0, size - max_bytes)
        fp.seek(start)
        text = fp.read().decode(enc, errors="replace")
    return text.split("\n", 1)[-1] if "\n" in text else text


def short_cmd(cmd):
    cmd = cmd.replace('"', "")
    cmd_l = cmd.lower()
    for marker in (".ps1", ".py", "install-addon.exe", "install.exe", "robocopy", "cl.exe", "selftest"):
        i = cmd_l.find(marker)
        if i >= 0:
            start = cmd.rfind("\\", 0, i) + 1
            return cmd[start:start + 110]
    return cmd[:110]


def _scan_dir_size(path):
    total = 0
    stack = [str(path)]
    while stack:
        cur = stack.pop()
        try:
            with os.scandir(cur) as it:
                for entry in it:
                    if entry.is_dir(follow_symlinks=False):
                        stack.append(entry.path)
                    elif entry.is_file(follow_symlinks=False):
                        total += entry.stat(follow_symlinks=False).st_size
        except OSError:
            pass
    return total


def _iter_logs(root_dir):
    found = []
    stack = [str(root_dir)]
    while stack:
        cur = stack.pop()
        try:
            with os.scandir(cur) as it:
                for entry in it:
                    if entry.is_dir(follow_symlinks=False):
                        stack.append(entry.path)
                    elif entry.name.lower().endswith(".log") and entry.is_file(follow_symlinks=False):
                        st = entry.stat(follow_symlinks=False)
                        found.append((st.st_mtime, Path(entry.path), st.st_size))
        except OSError:
            pass
    return found


_engine_cache = {}
_install_cache = {}
_log_cache = {}
_progress_tracker = {}


def _fmt_eta(sec):
    sec = max(0, int(sec))
    if sec >= 3600:
        return f"~{sec // 3600}h{sec % 3600 // 60:02d}m"
    if sec >= 60:
        return f"~{sec // 60}m{sec % 60:02d}s"
    return f"~{sec}s"


def _compute_progress(log_path, tail_lines, now_ts):
    """Extract latest progress (n/of or %) and compute smoothed ETA from observed rate."""
    for ln in reversed(tail_lines):
        base = ln.split("  [")[0]
        m = PROGRESS.match(base)
        if m and int(m.group(3)) > 0:
            label = m.group(1).strip(" :-") or "Progress"
            n, of = int(m.group(2)), int(m.group(3))
            pct = min(100, max(0, 100 * n // of))
            tkey = (log_path, label)
            tr = _progress_tracker.get(tkey)
            if tr is None or n < tr["last_n"]:
                tr = {"t0": now_ts, "n0": n, "last_t": now_ts, "last_n": n, "rate": None}
                _progress_tracker[tkey] = tr
            elif n > tr["last_n"]:
                dt = now_ts - tr["t0"]
                if dt >= 0.5:
                    tr["rate"] = (n - tr["n0"]) / dt
                tr["last_t"] = now_ts
                tr["last_n"] = n

            if n >= of:
                eta_str = "done"
            elif tr["rate"] and tr["rate"] > 0:
                rem = max(0.0, (of - n) / tr["rate"] - (now_ts - tr["last_t"]))
                eta_str = f"ETA {_fmt_eta(rem)}"
            else:
                eta_str = "ETA calc..."
            return {
                "label": label, "n": n, "of": of, "pct": pct,
                "rate": tr["rate"], "eta_str": eta_str,
            }

        pm = PCT_RAW_RE.search(ln)
        if pm:
            pct = min(100, max(0, int(float(pm.group(1)))))
            return {"label": "Progress", "n": None, "of": None, "pct": pct, "rate": None, "eta_str": ""}
    return None

OPT_FILE = Path(__file__).with_name("job_status_options.json")
ICON_FILE = Path(__file__).with_name("job_status.ico")
opts = {
    "group": True, "log_lines": 14, "log_files": 2, "refresh": 5,
    "top": False, "wrap": False, "font": 10, "geometry": "1120x760",
}
try:
    opts.update({k: v for k, v in json.loads(OPT_FILE.read_text(encoding="utf-8")).items() if k in opts})
except (OSError, ValueError):
    pass

_state_lock = threading.Lock()
_wake_event = threading.Event()
state = {"snapshot": None}


def _get_engine_info():
    p = GAME / "dinput8.dll"
    try:
        st = p.stat()
    except OSError:
        return "missing"
    key = (st.st_size, st.st_mtime)
    if key not in _engine_cache:
        _engine_cache.clear()
        b = p.read_bytes()
        eng = hashlib.sha1(b).hexdigest()
        if eng in ENGINES:
            label = ENGINES[eng]
        else:
            m = DLL_VER_RE.search(b)
            label = (m.group().decode() if m else f"unknown {eng[:8]}") + (
                "  + Kaleb's Customs pieces" if b"kaleb: X-Access" in b else ""
            )
        _engine_cache[key] = label
    return _engine_cache[key]


def _get_last_install_info():
    il = GAME / "fanmod" / "install.log"
    try:
        st = il.stat()
    except OSError:
        return None
    key = (st.st_size, st.st_mtime)
    if key not in _install_cache:
        _install_cache.clear()
        last = [t for t in read_text(il).splitlines() if "all of it" in t][-1:]
        _install_cache[key] = (
            time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime))
            + (f" ({last[0].split(':', 1)[-1].strip()})" if last else "")
        )
    return _install_cache[key]


def collect(opts_snap):
    t0 = time.perf_counter()
    proc_err = None
    try:
        game_running, procs = _snapshot_processes()
    except Exception as e:
        game_running, procs = False, {}
        proc_err = f"process list failed: {e}"

    engine_label = _get_engine_info()
    last_install = _get_last_install_info()
    now_ts = time.time()

    locks = []
    for name in ("heavy.lock", "heavy2.lock", "light.lock", "light2.lock"):
        f = LOCKS / name
        try:
            st = f.stat()
            age = int((now_ts - st.st_mtime) / 60)
            locks.append((name, True, read_text(f).strip(), age))
        except OSError:
            locks.append((name, False, "free", 0))

    kids = {}
    for pid, (ppid, _, _) in procs.items():
        kids.setdefault(ppid, []).append(pid)
    tops = [p for p, (pp, _, _) in procs.items() if pp not in procs]
    group_same = opts_snap["group"]

    grouped_jobs = {}
    for top in sorted(tops, key=lambda p: procs[p][1]):
        ppid, started_ts, cmd = procs[top]
        name = what(cmd) or short_cmd(cmd)
        hm = time.strftime("%H:%M", time.localtime(started_ts))
        elapsed = took(started_ts)
        line = f"  {hm}  {name}   ({elapsed})"

        desc, stack = [], list(kids.get(top, []))
        while stack:
            k = stack.pop()
            desc.append(k)
            stack += kids.get(k, [])
        steps = [d for d in sorted(desc, key=lambda d: procs[d][1]) if what(procs[d][2])]
        now_pid = steps[-1] if steps else None
        now_step = what(procs[now_pid][2]) if now_pid else None
        if now_step and now_step != name:
            line += f"\n        now: {now_step}   ({took(procs[now_pid][1])})"
            if not group_same:
                line += f"\n        {short_cmd(procs[now_pid][2])}"
        key = line if group_same else f"{line}   (pid {top})"
        grouped_jobs[key] = grouped_jobs.get(key, 0) + 1

    all_procs = []
    for pid, (ppid, started_ts, cmd) in sorted(procs.items(), key=lambda item: item[1][1]):
        all_procs.append((
            pid, ppid, time.strftime("%H:%M:%S", time.localtime(started_ts)),
            took(started_ts), what(cmd) or short_cmd(cmd), cmd,
        ))

    backups = []
    try:
        for d in TP.parent.parent.glob("DD2 Author backup *"):
            if now_ts - d.stat().st_mtime < 120:
                gb = _scan_dir_size(d) / 2**30
                backups.append((d.name, gb))
    except OSError:
        pass

    logs = []
    for d in LOG_DIRS:
        if d.exists():
            logs.extend(_iter_logs(d))
    il = GAME / "fanmod" / "install.log"
    try:
        il_st = il.stat()
        logs.append((il_st.st_mtime, il, il_st.st_size))
    except OSError:
        pass
    logs.sort(key=lambda item: item[0], reverse=True)

    n_files = int(opts_snap["log_files"])
    n_lines = int(opts_snap["log_lines"])
    log_entries = []
    best_progress = None
    for mtime, f, size in logs[:n_files]:
        age = int((now_ts - mtime) / 60)
        ckey = (str(f), size, mtime, n_lines)
        tail = _log_cache.get(ckey)
        if tail is None:
            if "selftest" in f.name.lower():
                raw_lines = [t for t in read_text(f).splitlines() if "self test:" in t and "failed" in t]
            else:
                raw_lines = [t for t in read_tail_text(f, size).splitlines() if t.strip()]
            tail = squeeze(raw_lines)[-n_lines:]
            if len(_log_cache) > 48:
                _log_cache.clear()
            _log_cache[ckey] = tail
        prog = _compute_progress(str(f), tail, now_ts)
        if best_progress is None and prog is not None:
            best_progress = prog
        log_entries.append({
            "name": f.name,
            "path": str(f),
            "parent": str(f.parent),
            "mtime": mtime,
            "written": time.strftime("%H:%M:%S", time.localtime(mtime)),
            "age": age,
            "tail": tail,
            "progress": prog,
        })

    # Attach active task label & progress summary
    active_task = None
    if tops:
        top0 = sorted(tops, key=lambda p: procs[p][1])[0]
        _, top_ts, top_cmd = procs[top0]
        active_task = {
            "name": what(top_cmd) or short_cmd(top_cmd),
            "elapsed": took(top_ts),
        }

    # Build formatted overview text
    out = [
        "GAME:  " + ("RUNNING  (installs wait / stop while it is open)" if game_running else "closed"),
        f"I: engine:  {engine_label}",
    ]
    if last_install:
        out.append(f"I: last install:  {last_install}")
    out.append("")
    out.append("LOCKS (what the big / small job is doing):")
    for name, busy, text, age in locks:
        out.append(f"  {name}: {text}   ({age} min ago)" if busy else f"  {name}: free")
    out.append("")
    out.append("RUNNING JOBS (what each one is, how long, the step it is on now):")
    if proc_err:
        out.append(f"  {proc_err}")
    out += [k + (f"   x{n}" if n > 1 else "") for k, n in grouped_jobs.items()] or ([] if proc_err else ["  none"])
    for bname, gb in backups:
        out.append(f"  copying backup {bname}: {gb:.1f} GB")
    out.append("")
    for le in log_entries:
        out.append(f"LOG: {le['name']}   (written {le['written']}, {le['age']} min ago)   {le['parent']}")
        out += ["  " + t for t in le["tail"]]
        out.append("")
    updated_at = time.strftime("%H:%M:%S")
    out.append(f"updated {updated_at}  (every {opts_snap['refresh']} s, read-only)")

    return {
        "game_running": game_running,
        "engine_label": engine_label,
        "last_install": last_install,
        "locks": locks,
        "job_count": len(tops),
        "active_task": active_task,
        "all_procs": all_procs,
        "proc_err": proc_err,
        "logs": log_entries,
        "best_progress": best_progress,
        "overview_text": "\n".join(out),
        "updated_at": updated_at,
        "collect_ms": (time.perf_counter() - t0) * 1000.0,
    }


def worker():
    while True:
        with _state_lock:
            opts_snap = dict(opts)
        try:
            snap = collect(opts_snap)
        except Exception as e:
            snap = {
                "game_running": False, "engine_label": "error", "last_install": None,
                "locks": [], "job_count": 0, "active_task": None, "all_procs": [], "proc_err": str(e),
                "logs": [], "best_progress": None, "overview_text": f"error: {e}",
                "updated_at": time.strftime("%H:%M:%S"), "collect_ms": 0.0,
            }
        with _state_lock:
            state["snapshot"] = snap
        _wake_event.wait(timeout=max(1, int(opts_snap["refresh"])))
        _wake_event.clear()


def _save_opts():
    try:
        with _state_lock:
            payload = json.dumps(opts)
        OPT_FILE.write_text(payload, encoding="utf-8")
    except OSError:
        pass


def _setup_ttk_theme(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", background=BG_BASE, foreground=FG_TEXT, fieldbackground=BG_INPUT, bordercolor=BORDER)
    style.configure("TFrame", background=BG_BASE)
    style.configure("Surface.TFrame", background=BG_SURFACE)
    style.configure("TNotebook", background=BG_BASE, borderwidth=0, tabmargins=[4, 4, 0, 0])
    style.configure("TNotebook.Tab", background=BG_SURFACE, foreground=FG_MUTED, padding=[14, 6], borderwidth=0, font=("Segoe UI", 9, "bold"))
    style.map("TNotebook.Tab", background=[("selected", BG_ELEVATED)], foreground=[("selected", ACCENT_CYAN)])
    style.configure("Treeview", background=BG_SURFACE, foreground=FG_TEXT, fieldbackground=BG_SURFACE, borderwidth=0, rowheight=24, font=("Consolas", 9))
    style.configure("Treeview.Heading", background=BG_ELEVATED, foreground=ACCENT_BLUE, borderwidth=0, font=("Segoe UI", 9, "bold"))
    style.map("Treeview", background=[("selected", "#2d3b59")], foreground=[("selected", "#ffffff")])
    style.configure("TScrollbar", background=BG_ELEVATED, troughcolor=BG_BASE, bordercolor=BG_BASE, arrowcolor=FG_MUTED)
    style.configure("Accent.Horizontal.TProgressbar", troughcolor=BG_INPUT, background=ACCENT_BLUE, bordercolor=BORDER, thickness=8)
    style.configure("TCombobox", fieldbackground=BG_INPUT, background=BG_ELEVATED, foreground=FG_TEXT, arrowcolor=FG_TEXT)


def main():
    root = tk.Tk()
    root.title("DD2 Job Status")
    root.configure(bg=BG_BASE)
    try:
        root.geometry(opts.get("geometry", "1120x760"))
    except tk.TclError:
        root.geometry("1120x760")
    root.minsize(780, 520)
    if ICON_FILE.exists():
        try:
            root.iconbitmap(str(ICON_FILE))
        except tk.TclError:
            pass

    _setup_ttk_theme(root)

    # 1. Top Header Banner (Live Status Pills)
    header = tk.Frame(root, bg=BG_SURFACE, highlightbackground=BORDER, highlightthickness=1, padx=12, pady=8)
    header.pack(fill="x", padx=8, pady=(8, 4))

    title_lbl = tk.Label(header, text="DD2 JOB STATUS", bg=BG_SURFACE, fg=ACCENT_CYAN, font=("Segoe UI", 12, "bold"))
    title_lbl.pack(side="left")

    live_pill = tk.Label(header, text="● CONNECTING", bg=BG_ELEVATED, fg=FG_MUTED, font=("Segoe UI", 9, "bold"), padx=10, pady=3)
    live_pill.pack(side="left", padx=(12, 6))

    game_pill = tk.Label(header, text="GAME: ...", bg=BG_ELEVATED, fg=FG_MUTED, font=("Segoe UI", 9, "bold"), padx=10, pady=3)
    game_pill.pack(side="left", padx=4)

    engine_pill = tk.Label(header, text="ENGINE: ...", bg=BG_ELEVATED, fg=ACCENT_BLUE, font=("Segoe UI", 9), padx=10, pady=3)
    engine_pill.pack(side="left", padx=4)

    install_pill = tk.Label(header, text="", bg=BG_SURFACE, fg=FG_MUTED, font=("Segoe UI", 8))
    install_pill.pack(side="right", padx=4)

    # 2. Lane / Lock Cards Strip
    lanes_frame = tk.Frame(root, bg=BG_BASE)
    lanes_frame.pack(fill="x", padx=8, pady=4)
    lane_cards = {}
    for idx, lname in enumerate(("heavy.lock", "heavy2.lock", "light.lock", "light2.lock")):
        card = tk.Frame(lanes_frame, bg=BG_SURFACE, highlightbackground=BORDER, highlightthickness=1, padx=10, pady=6)
        card.pack(side="left", fill="both", expand=True, padx=(0 if idx == 0 else 4, 0))
        top_row = tk.Frame(card, bg=BG_SURFACE)
        top_row.pack(fill="x")
        lbl_name = tk.Label(top_row, text=lname.replace(".lock", "").upper(), bg=BG_SURFACE, fg=FG_MUTED, font=("Segoe UI", 8, "bold"))
        lbl_name.pack(side="left")
        lbl_badge = tk.Label(top_row, text="FREE", bg="#1f2d24", fg=ACCENT_GREEN, font=("Segoe UI", 8, "bold"), padx=6, pady=1)
        lbl_badge.pack(side="right")
        lbl_desc = tk.Label(card, text="idle", bg=BG_SURFACE, fg=FG_MUTED, font=("Consolas", 9), anchor="w", justify="left")
        lbl_desc.pack(fill="x", pady=(3, 0))
        lane_cards[lname] = (card, lbl_badge, lbl_desc)

    # 3. Controls & Filter Toolbar
    bar = tk.Frame(root, bg=BG_ELEVATED, highlightbackground=BORDER, highlightthickness=1, padx=8, pady=5)
    bar.pack(fill="x", padx=8, pady=4)

    paused_var = tk.BooleanVar(value=False)
    v = {
        k: (tk.BooleanVar(value=opts[k]) if isinstance(opts[k], bool) else tk.IntVar(value=opts[k]))
        for k in ("group", "wrap", "top", "log_files", "log_lines", "refresh", "font")
    }

    def apply(*_):
        need_collect = False
        with _state_lock:
            old_opts = dict(opts)
            for k, var in v.items():
                try:
                    opts[k] = var.get()
                except tk.TclError:
                    return
            opts["refresh"] = max(1, opts["refresh"])
            opts["log_lines"] = max(1, opts["log_lines"])
            opts["log_files"] = max(1, opts["log_files"])
            opts["font"] = max(6, opts["font"])
            need_collect = any(opts[k] != old_opts[k] for k in ("group", "log_lines", "log_files", "refresh"))
            wrap_on, top_on, font_sz = opts["wrap"], opts["top"], opts["font"]

        root.attributes("-topmost", top_on)
        for tw in (txt_overview, txt_log):
            tw.config(wrap="word" if wrap_on else "none", font=("Consolas", font_sz))
        if wrap_on:
            ov_xscroll.pack_forget()
        elif not ov_xscroll.winfo_ismapped():
            txt_overview.pack_forget()
            ov_xscroll.pack(side="bottom", fill="x")
            txt_overview.pack(side="left", fill="both", expand=True)
        if need_collect:
            _wake_event.set()
        _save_opts()

    def refresh_now(*_):
        _wake_event.set()

    def toggle_pause(*_):
        root.title("DD2 Job Status (PAUSED)" if paused_var.get() else "DD2 Job Status")

    def copy_overview():
        root.clipboard_clear()
        root.clipboard_append(txt_overview.get("1.0", "end-1c"))
        copy_btn.config(text="Copied!")
        root.after(1200, lambda: copy_btn.config(text="Copy"))

    def open_logs_dir():
        target = JOB_LOGS if JOB_LOGS.exists() else MS
        os.startfile(str(target))

    chk_style = {"bg": BG_ELEVATED, "fg": FG_TEXT, "selectcolor": BG_INPUT, "activebackground": BG_ELEVATED, "activeforeground": "#ffffff", "font": ("Segoe UI", 9)}
    for key, label in (("group", "Group"), ("wrap", "Wrap"), ("top", "On top")):
        tk.Checkbutton(bar, text=label, variable=v[key], command=apply, **chk_style).pack(side="left", padx=3)

    for key, label, lo, hi in (("log_files", "Logs", 1, 8), ("log_lines", "Lines", 3, 80), ("refresh", "Refresh", 1, 60), ("font", "Font", 7, 20)):
        tk.Label(bar, text=label, bg=BG_ELEVATED, fg=FG_MUTED, font=("Segoe UI", 9)).pack(side="left", padx=(8, 2))
        tk.Spinbox(
            bar, from_=lo, to=hi, width=3, textvariable=v[key], command=apply,
            bg=BG_INPUT, fg=FG_TEXT, buttonbackground=BG_SURFACE, insertbackground=FG_TEXT, relief="flat",
        ).pack(side="left")
        v[key].trace_add("write", apply)

    btn_style = {"bg": BG_SURFACE, "fg": FG_TEXT, "activebackground": BORDER, "activeforeground": "#ffffff", "relief": "flat", "padx": 8, "pady": 2, "font": ("Segoe UI", 9)}
    tk.Button(bar, text="Refresh (F5)", command=refresh_now, bg="#2b3a55", fg=ACCENT_CYAN, activebackground="#3a4d70", activeforeground="#ffffff", relief="flat", padx=8, pady=2, font=("Segoe UI", 9, "bold")).pack(side="right", padx=3)
    copy_btn = tk.Button(bar, text="Copy", command=copy_overview, **btn_style)
    copy_btn.pack(side="right", padx=3)
    tk.Button(bar, text="Logs Folder", command=open_logs_dir, **btn_style).pack(side="right", padx=3)
    tk.Checkbutton(bar, text="Pause", variable=paused_var, command=toggle_pause, **chk_style).pack(side="right", padx=4)

    # Filter bar + live progress bar
    sub_bar = tk.Frame(root, bg=BG_BASE)
    sub_bar.pack(fill="x", padx=8, pady=(0, 4))
    tk.Label(sub_bar, text="Filter:", bg=BG_BASE, fg=FG_MUTED, font=("Segoe UI", 9)).pack(side="left", padx=(2, 4))
    filter_var = tk.StringVar()
    filter_entry = tk.Entry(sub_bar, textvariable=filter_var, width=28, bg=BG_INPUT, fg=FG_TEXT, insertbackground=FG_TEXT, relief="flat", highlightbackground=BORDER, highlightthickness=1, font=("Consolas", 9))
    filter_entry.pack(side="left", padx=(0, 4), ipady=2)
    tk.Button(sub_bar, text="×", command=lambda: filter_var.set(""), bg=BG_SURFACE, fg=FG_MUTED, relief="flat", padx=5).pack(side="left")

    prog_lbl = tk.Label(sub_bar, text="Idle", bg=BG_BASE, fg=FG_MUTED, font=("Segoe UI", 9, "bold"))
    prog_lbl.pack(side="right", padx=(6, 2))
    prog_bar = ttk.Progressbar(sub_bar, style="Accent.Horizontal.TProgressbar", mode="determinate", length=240, maximum=100)
    prog_bar.pack(side="right", padx=4)
    prog_state = {"indeterminate": False}

    # 4. Tabbed Content Area
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=8, pady=(0, 4))

    # Tab 1: Overview
    tab_ov = tk.Frame(notebook, bg=BG_SURFACE)
    notebook.add(tab_ov, text="  Overview  ")
    ov_yscroll = ttk.Scrollbar(tab_ov, orient="vertical")
    ov_xscroll = ttk.Scrollbar(tab_ov, orient="horizontal")
    txt_overview = tk.Text(
        tab_ov, font=("Consolas", opts["font"]), bg=BG_SURFACE, fg=FG_TEXT,
        insertbackground=FG_TEXT, selectbackground="#2d3b59", relief="flat", padx=10, pady=8,
        wrap="word" if opts["wrap"] else "none", yscrollcommand=ov_yscroll.set, xscrollcommand=ov_xscroll.set,
    )
    ov_yscroll.config(command=txt_overview.yview)
    ov_xscroll.config(command=txt_overview.xview)
    ov_yscroll.pack(side="right", fill="y")
    if not opts["wrap"]:
        ov_xscroll.pack(side="bottom", fill="x")
    txt_overview.pack(side="left", fill="both", expand=True)

    # Tab 2: Live Logs
    tab_logs = tk.Frame(notebook, bg=BG_SURFACE)
    notebook.add(tab_logs, text="  Live Logs  ")
    log_top = tk.Frame(tab_logs, bg=BG_ELEVATED, padx=8, pady=5)
    log_top.pack(fill="x")
    tk.Label(log_top, text="Log file:", bg=BG_ELEVATED, fg=FG_MUTED, font=("Segoe UI", 9)).pack(side="left", padx=(0, 6))
    log_choice = tk.StringVar()
    log_combo = ttk.Combobox(log_top, textvariable=log_choice, state="readonly", width=48)
    log_combo.pack(side="left", padx=(0, 8))
    log_meta_lbl = tk.Label(log_top, text="", bg=BG_ELEVATED, fg=FG_MUTED, font=("Segoe UI", 9))
    log_meta_lbl.pack(side="left")

    log_yscroll = ttk.Scrollbar(tab_logs, orient="vertical")
    txt_log = tk.Text(
        tab_logs, font=("Consolas", opts["font"]), bg=BG_SURFACE, fg=FG_TEXT,
        insertbackground=FG_TEXT, selectbackground="#2d3b59", relief="flat", padx=10, pady=8,
        wrap="word" if opts["wrap"] else "none", yscrollcommand=log_yscroll.set,
    )
    log_yscroll.config(command=txt_log.yview)
    log_yscroll.pack(side="right", fill="y")
    txt_log.pack(side="left", fill="both", expand=True)

    # Tab 3: Processes
    tab_procs = tk.Frame(notebook, bg=BG_SURFACE)
    notebook.add(tab_procs, text="  Processes (0)  ")

    proc_bar = tk.Frame(tab_procs, bg=BG_ELEVATED, padx=8, pady=5)
    proc_bar.pack(fill="x")

    def _selected_proc():
        sel = proc_tree.selection()
        if not sel:
            return None
        vals = proc_tree.item(sel[0], "values")
        if not vals:
            return None
        return int(vals[0]), vals[4], vals[6]

    def _stop_proc(tree=False):
        item = _selected_proc()
        if not item:
            messagebox.showinfo("Stop Process", "Select a process row in the table first.", parent=root)
            return
        pid, step, cmd = item
        if pid == os.getpid():
            messagebox.showwarning("Stop Process", "Cannot stop the DD2 Job Status window itself.", parent=root)
            return
        mode = "process tree (PID + all child processes)" if tree else "process"
        if not messagebox.askyesno(
            "Confirm Stop Process",
            f"Stop {mode}?\n\nPID: {pid}\nJob: {step}\n\nCommand:\n{cmd[:220]}",
            icon="warning",
            parent=root,
        ):
            return
        args = ["taskkill", "/PID", str(pid)] + (["/T"] if tree else []) + ["/F"]
        try:
            r = subprocess.run(args, capture_output=True, text=True, timeout=10, creationflags=subprocess.CREATE_NO_WINDOW)
            if r.returncode == 0:
                status_left.config(text=f"Stopped PID {pid}{' (tree)' if tree else ''}")
                _wake_event.set()
            else:
                err = (r.stderr or r.stdout or f"exit code {r.returncode}").strip()
                messagebox.showerror("Stop Process Failed", f"Could not stop PID {pid}:\n{err}", parent=root)
        except Exception as e:
            messagebox.showerror("Stop Process Failed", f"Error stopping PID {pid}:\n{e}", parent=root)

    def _copy_proc_cmd():
        item = _selected_proc()
        if item:
            root.clipboard_clear()
            root.clipboard_append(item[2])
            status_left.config(text=f"Copied command for PID {item[0]}")

    tk.Button(
        proc_bar, text="Stop Process", command=lambda: _stop_proc(tree=False),
        bg="#4a252d", fg=ACCENT_RED, activebackground="#63303b", activeforeground="#ffffff",
        relief="flat", padx=10, pady=2, font=("Segoe UI", 9, "bold"),
    ).pack(side="left", padx=(0, 6))
    tk.Button(
        proc_bar, text="Stop Process Tree", command=lambda: _stop_proc(tree=True),
        bg="#5c222c", fg="#ff9aa9", activebackground="#782c39", activeforeground="#ffffff",
        relief="flat", padx=10, pady=2, font=("Segoe UI", 9, "bold"),
    ).pack(side="left", padx=(0, 6))
    tk.Button(
        proc_bar, text="Copy Command", command=_copy_proc_cmd, **btn_style
    ).pack(side="left", padx=(0, 6))
    tk.Label(
        proc_bar, text="Select a row and click Stop (or right-click / Delete)",
        bg=BG_ELEVATED, fg=FG_MUTED, font=("Segoe UI", 8),
    ).pack(side="right")

    proc_yscroll = ttk.Scrollbar(tab_procs, orient="vertical")
    proc_tree = ttk.Treeview(
        tab_procs, columns=("pid", "ppid", "started", "elapsed", "step", "eta", "cmd"),
        show="headings", yscrollcommand=proc_yscroll.set,
    )
    proc_yscroll.config(command=proc_tree.yview)
    proc_yscroll.pack(side="right", fill="y")
    proc_tree.pack(side="left", fill="both", expand=True)

    proc_menu = tk.Menu(root, tearoff=0, bg=BG_ELEVATED, fg=FG_TEXT, activebackground="#2d3b59", activeforeground="#ffffff")
    proc_menu.add_command(label="Stop Process", command=lambda: _stop_proc(tree=False))
    proc_menu.add_command(label="Stop Process Tree (with children)", command=lambda: _stop_proc(tree=True))
    proc_menu.add_separator()
    proc_menu.add_command(label="Copy Command Line", command=_copy_proc_cmd)

    def _on_proc_rclick(event):
        row = proc_tree.identify_row(event.y)
        if row:
            proc_tree.selection_set(row)
            proc_menu.tk_popup(event.x_root, event.y_root)

    proc_tree.bind("<Button-3>", _on_proc_rclick)
    proc_tree.bind("<Delete>", lambda *_: _stop_proc(tree=True))
    for col, title, w, anc in (
        ("pid", "PID", 65, "e"),
        ("ppid", "PPID", 65, "e"),
        ("started", "Started", 75, "center"),
        ("elapsed", "Elapsed", 75, "e"),
        ("step", "Job / Step", 310, "w"),
        ("eta", "Progress / ETA", 160, "w"),
        ("cmd", "Command Line", 360, "w"),
    ):
        proc_tree.heading(col, text=title)
        proc_tree.column(col, width=w, anchor=anc)

    # 5. Bottom Status Bar
    status_bar = tk.Frame(root, bg=BG_SURFACE, highlightbackground=BORDER, highlightthickness=1, padx=10, pady=3)
    status_bar.pack(fill="x", padx=8, pady=(0, 8))
    status_left = tk.Label(status_bar, text="Starting...", bg=BG_SURFACE, fg=FG_MUTED, font=("Segoe UI", 8))
    status_left.pack(side="left")
    status_right = tk.Label(status_bar, text="Monitor & Process Control  |  F5 / Ctrl+R: Refresh", bg=BG_SURFACE, fg=FG_MUTED, font=("Segoe UI", 8))
    status_right.pack(side="right")

    root.attributes("-topmost", opts["top"])
    root.bind("<F5>", refresh_now)
    root.bind("<Control-r>", refresh_now)

    for tw in (txt_overview, txt_log):
        tw.tag_config("header", foreground=ACCENT_BLUE, font=("Consolas", opts["font"], "bold"))
        tw.tag_config("ok", foreground=ACCENT_GREEN)
        tw.tag_config("err", foreground=ACCENT_RED)
        tw.tag_config("hot", foreground=ACCENT_AMBER)
        tw.tag_config("dim", foreground=FG_MUTED)
        tw.tag_config("match", background="#3d3522", foreground="#ffd580")

    tag_rules = (
        ("err", ("missing", "failed", "FAIL", "error", "STOP", "process list failed")),
        ("hot", ("RUNNING", "unknown", "TEST", "now:", "Kaleb")),
    )

    def _apply_tags(tw, content, flt):
        flt_l = flt.lower()
        for lineno, ln in enumerate(content.splitlines(), start=1):
            if ln.startswith(("GAME:", "I: engine:", "I: last install:", "LOCKS ", "RUNNING JOBS ", "LOG: ")):
                colon = ln.find(":")
                tw.tag_add("header", f"{lineno}.0", f"{lineno}.{colon + 1 if colon >= 0 else len(ln)}")
            elif ln.startswith("updated ") or ln == "  none":
                tw.tag_add("dim", f"{lineno}.0", f"{lineno}.end")
            elif ln.endswith(": free") or ln.endswith("closed"):
                start = len(ln) - (4 if ln.endswith("free") else 6)
                tw.tag_add("ok", f"{lineno}.{start}", f"{lineno}.end")
            for tag, words in tag_rules:
                for w in words:
                    pos = 0
                    while (idx := ln.find(w, pos)) >= 0:
                        tw.tag_add(tag, f"{lineno}.{idx}", f"{lineno}.{idx + len(w)}")
                        pos = idx + len(w)
            if flt_l:
                ln_l = ln.lower()
                pos = 0
                while (idx := ln_l.find(flt_l, pos)) >= 0:
                    tw.tag_add("match", f"{lineno}.{idx}", f"{lineno}.{idx + len(flt_l)}")
                    pos = idx + len(flt_l)

    rendered_sig = {"key": None}

    def _render_snapshot(snap, force=False):
        flt = filter_var.get().strip()
        sig = (snap["updated_at"], snap["overview_text"], flt, log_choice.get())
        if not force and sig == rendered_sig["key"]:
            return
        rendered_sig["key"] = sig

        # Header pills
        if paused_var.get():
            live_pill.config(text="⏸ PAUSED", bg="#332c1d", fg=ACCENT_AMBER)
        elif snap["job_count"] > 0:
            live_pill.config(text=f"● {snap['job_count']} ACTIVE", bg="#1f2d3d", fg=ACCENT_CYAN)
        else:
            live_pill.config(text="● IDLE", bg="#1f2d24", fg=ACCENT_GREEN)

        if snap["game_running"]:
            game_pill.config(text="GAME: RUNNING", bg="#3b2329", fg=ACCENT_RED)
        else:
            game_pill.config(text="GAME: CLOSED", bg="#1f2d24", fg=ACCENT_GREEN)

        eng = snap["engine_label"]
        engine_pill.config(text=f"ENGINE: {eng[:46]}{'...' if len(eng) > 46 else ''}")
        install_pill.config(text=f"Last install: {snap['last_install']}" if snap["last_install"] else "")

        # Lane cards
        for lname, busy, text, age in snap["locks"]:
            card, badge, desc = lane_cards[lname]
            if busy:
                card.config(highlightbackground=ACCENT_AMBER)
                badge.config(text=f"BUSY ({age}m)", bg="#382d1b", fg=ACCENT_AMBER)
                short_txt = text if len(text) <= 44 else text[:41] + "..."
                desc.config(text=short_txt, fg=FG_TEXT)
            else:
                card.config(highlightbackground=BORDER)
                badge.config(text="FREE", bg="#1f2d24", fg=ACCENT_GREEN)
                desc.config(text="idle", fg=FG_MUTED)

        # Progress bar & ETA
        bp = snap["best_progress"]
        if bp is not None:
            if prog_state["indeterminate"]:
                prog_bar.stop()
                prog_bar.config(mode="determinate")
                prog_state["indeterminate"] = False
            prog_bar["value"] = bp["pct"]
            parts = [f"{bp['label']}:"]
            if bp["n"] is not None:
                parts.append(f"{bp['n']:,}/{bp['of']:,} ({bp['pct']}%)")
            else:
                parts.append(f"{bp['pct']}%")
            if bp["rate"] and bp["rate"] > 0:
                parts.append(f"{bp['rate']:.1f}/s")
            if bp["eta_str"]:
                parts.append(bp["eta_str"])
            prog_lbl.config(text="  •  ".join(parts), fg=ACCENT_GREEN if bp["pct"] >= 100 else ACCENT_AMBER)
        elif snap["job_count"] > 0:
            if not prog_state["indeterminate"]:
                prog_bar.config(mode="indeterminate")
                prog_bar.start(18)
                prog_state["indeterminate"] = True
            at = snap["active_task"]
            t_txt = f"{at['name'][:38]} ({at['elapsed']})  •  ETA: waiting for counter" if at else "Running..."
            prog_lbl.config(text=t_txt, fg=ACCENT_CYAN)
        else:
            if prog_state["indeterminate"]:
                prog_bar.stop()
                prog_bar.config(mode="determinate")
                prog_state["indeterminate"] = False
            prog_bar["value"] = 0
            prog_lbl.config(text="Idle", fg=FG_MUTED)

        # Overview text
        ov_text = snap["overview_text"]
        if flt:
            flt_l = flt.lower()
            ov_text = "\n".join(
                ln for ln in ov_text.splitlines()
                if flt_l in ln.lower() or ln.startswith(("GAME:", "I:", "LOCKS", "RUNNING", "LOG:", "updated "))
            )
        y, x = txt_overview.yview()[0], txt_overview.xview()[0]
        txt_overview.config(state="normal")
        txt_overview.delete("1.0", "end")
        txt_overview.insert("1.0", ov_text)
        _apply_tags(txt_overview, ov_text, flt)
        txt_overview.yview_moveto(y)
        txt_overview.xview_moveto(x)
        txt_overview.config(state="disabled")

        # Live Logs tab
        log_names = [le["name"] for le in snap["logs"]]
        log_combo["values"] = log_names
        if log_names:
            if log_choice.get() not in log_names:
                log_choice.set(log_names[0])
            sel = next((le for le in snap["logs"] if le["name"] == log_choice.get()), snap["logs"][0])
            log_meta_lbl.config(text=f"written {sel['written']} ({sel['age']} min ago)  |  {sel['parent']}")
            lines = [ln for ln in sel["tail"] if not flt or flt.lower() in ln.lower()]
            log_body = "\n".join(lines)
            ly = txt_log.yview()[0]
            txt_log.config(state="normal")
            txt_log.delete("1.0", "end")
            txt_log.insert("1.0", log_body)
            _apply_tags(txt_log, log_body, flt)
            txt_log.yview_moveto(ly)
            txt_log.config(state="disabled")
        else:
            log_meta_lbl.config(text="no logs found")

        # Processes tab
        notebook.tab(tab_procs, text=f"  Processes ({len(snap['all_procs'])})  ")
        proc_tree.delete(*proc_tree.get_children())
        eta_col = ""
        if bp is not None:
            eta_col = f"{bp['pct']}% {bp['eta_str']}".strip()
        elif snap["job_count"] > 0:
            eta_col = "running..."
        for idx_p, (pid, ppid, started_hm, elapsed, step, cmd) in enumerate(snap["all_procs"]):
            if not flt or flt.lower() in step.lower() or flt.lower() in cmd.lower():
                proc_tree.insert("", "end", values=(pid, ppid, started_hm, elapsed, step, eta_col if idx_p == 0 else "", cmd))

        status_left.config(
            text=f"Updated {snap['updated_at']}  |  Refresh every {opts['refresh']}s  |  Scan: {snap['collect_ms']:.0f} ms"
        )

    filter_var.trace_add("write", lambda *_: state["snapshot"] and _render_snapshot(state["snapshot"], force=True))
    log_combo.bind("<<ComboboxSelected>>", lambda *_: state["snapshot"] and _render_snapshot(state["snapshot"], force=True))

    def show():
        if not paused_var.get():
            with _state_lock:
                snap = state["snapshot"]
            if snap is not None:
                _render_snapshot(snap)
        root.after(250, show)

    def on_close():
        with _state_lock:
            opts["geometry"] = root.geometry()
        _save_opts()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    threading.Thread(target=worker, daemon=True).start()
    show()
    root.mainloop()


if __name__ == "__main__":
    main()
