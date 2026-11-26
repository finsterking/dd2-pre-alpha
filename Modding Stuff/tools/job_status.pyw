# Job Status: one small window that shows what the modding jobs are doing right now (user 2026-11-22: "make me a small app that
# shows me everything"). Read-only: it starts, stops and changes nothing. Refreshes every 5 s.
#   pythonw "I:\Dear Days 2 Modded\Modding Stuff\tools\job_status.pyw"
import hashlib, json, os, subprocess, threading, time, tkinter as tk
from pathlib import Path

GAME = Path(r"I:\Dear Days 2 Author")
TP = Path(r"I:\Dear Days 2 Author Package\Tester Pack")
MS = Path(r"I:\Dear Days 2 Modded\Modding Stuff")
LOCKS = Path(r"C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1")
LOG_DIRS = [TP / "logs", MS / "output" / "addon", MS / "output" / "donor224"]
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
JOB_WORDS = ("Modding Stuff", "Tester Pack", "Dear Days 2 Author", "robocopy", "cl.exe", "selftest")
PS = ("$p = Get-CimInstance Win32_Process; $p | Where-Object { $_.Name -match 'VGDD2' } | ForEach-Object { 'GAME' }; "
      "$p | Where-Object { $_.Name -match '^(powershell|pwsh|python|pythonw|robocopy|cl|install-addon|modtool)\\.exe$' -and $_.CommandLine } | "
      "ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.CreationDate.ToString('HH:mm'), $_.CommandLine }")

state = {"text": "reading..."}
# options (the bar on top of the window, 2026-11-25), kept in job_status_options.json next to this file
OPT_FILE = Path(__file__).with_name("job_status_options.json")
opts = {"group": True, "log_lines": 14, "refresh": 5, "top": False, "wrap": False, "font": 10}
try:
    opts.update({k: v for k, v in json.loads(OPT_FILE.read_text(encoding="utf-8")).items() if k in opts})
except (OSError, ValueError):
    pass
PROGRESS = __import__("re").compile(r"^(.*?)(\d+)\s*/\s*(\d+)\s*$")


def squeeze(lines):
    """runs of progress lines ("Building cards: 12/6395") become their last line + a bar"""
    out = []
    for t in lines:
        m = PROGRESS.match(t)
        if m and int(m.group(3)) > 0:
            n, of = int(m.group(2)), int(m.group(3))
            bar = "#" * (30 * n // of) + "." * (30 - 30 * n // of)
            line = f"{m.group(1)}{n}/{of}  [{bar}] {100 * n // of} %"
            pm = PROGRESS.match(out[-1].split("  [")[0]) if out else None
            if pm and pm.group(1) == m.group(1):
                out[-1] = line
                continue
            out.append(line)
        else:
            out.append(t)
    return out
_sha = {}


def sha1(p):
    try:
        st = p.stat()
    except OSError:
        return None
    key = (str(p), st.st_size, st.st_mtime)
    if key not in _sha:
        _sha[key] = hashlib.sha1(p.read_bytes()).hexdigest()
    return _sha[key]


def read_text(f):
    b = f.read_bytes()
    enc = "utf-16" if b[:2] in (bytes([255, 254]), bytes([254, 255])) else "utf-8-sig"
    return b.decode(enc, errors="replace")


def short_cmd(cmd):
    cmd = cmd.replace('"', "")
    for marker in (".ps1", ".py", "install-addon.exe", "install.exe", "robocopy", "cl.exe", "selftest"):   # exe: its name, not the folder path
        i = cmd.lower().find(marker.lower())
        if i >= 0:
            start = cmd.rfind("\\", 0, i) + 1
            return cmd[start:start + 110]
    return cmd[:110]


def collect():
    out = []
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", PS], capture_output=True, text=True, timeout=30,
                           creationflags=subprocess.CREATE_NO_WINDOW)
        lines = r.stdout.splitlines()
    except Exception as e:  # keep the window alive; show why
        lines = [f"|--|process list failed: {e}"]
    out.append("GAME:  " + ("RUNNING  (installs wait / stop while it is open)" if "GAME" in lines else "closed"))
    eng = sha1(GAME / "dinput8.dll")
    out.append("I: engine:  " + (ENGINES.get(eng, f"unknown {eng[:8]}") if eng else "missing"))
    out.append("")
    out.append("LOCKS (what the big / small job is doing):")
    for name in ("heavy.lock", "heavy2.lock", "light.lock", "light2.lock"):   # 2 + 2 lanes since 2026-11-24
        f = LOCKS / name
        if f.exists():
            age = int((time.time() - f.stat().st_mtime) / 60)
            out.append(f"  {name}: {read_text(f).strip()}   ({age} min ago)")
        else:
            out.append(f"  {name}: free")
    out.append("")
    out.append("RUNNING JOBS:")
    jobs = {}   # short text -> [first start, count]: the installer's picture workers are one line "x16", not 16 lines
    for ln in lines:
        if ln == "GAME":
            continue
        pid, started, cmd = (ln.split("|", 2) + ["", ""])[:3]
        if any(w.lower() in cmd.lower() for w in JOB_WORDS) and "mcp_server" not in cmd and "job_status" not in cmd and "Get-CimInstance Win32_Process" not in cmd:
            j = jobs.setdefault(short_cmd(cmd) if opts["group"] else f"{short_cmd(cmd)}   (pid {pid})", [started, 0])
            j[0], j[1] = min(j[0], started), j[1] + 1
    out += [f"  {st}  {name}" + (f"   x{n}" if n > 1 else "") for name, (st, n) in jobs.items()] or ["  none"]
    for d in TP.parent.parent.glob("DD2 Author backup *"):   # a backup being copied right now: show its size
        if time.time() - d.stat().st_mtime < 120:
            gb = sum(f.stat().st_size for f in d.rglob("*") if f.is_file()) / 2**30
            out.append(f"  copying backup {d.name}: {gb:.1f} GB")
    out.append("")
    logs = [f for d in LOG_DIRS if d.exists() for f in d.rglob("*.log")]
    logs.sort(key=lambda f: f.stat().st_mtime, reverse=True)
    if logs:
        f = logs[0]
        out.append(f"NEWEST LOG: {f.name}   (written {time.strftime('%H:%M:%S', time.localtime(f.stat().st_mtime))})")
        lines = [t for t in read_text(f).splitlines() if t.strip()]
        if "selftest" in f.name:   # its FAULT lines are deliberate test crashes: show the verdict only
            lines = [t for t in lines if "self test:" in t and "failed" in t]
        tail = squeeze(lines)[-int(opts["log_lines"]):]
        out += ["  " + t for t in tail]
    out.append("")
    out.append(f"updated {time.strftime('%H:%M:%S')}  (every {opts['refresh']} s, read-only)")
    return "\n".join(out)


def worker():
    while True:
        try:
            state["text"] = collect()
        except Exception as e:
            state["text"] = f"error: {e}"
        for _ in range(int(opts["refresh"]) * 4):   # short naps: "Refresh now" and a new interval act at once
            if state.pop("now", None):
                break
            time.sleep(0.25)


def main():
    root = tk.Tk()
    root.title("DD2 Job Status")
    root.geometry("900x560")
    bar = tk.Frame(root, bg="#2d2d2d")
    bar.pack(fill="x")
    txt = tk.Text(root, font=("Consolas", opts["font"]), bg="#1e1e1e", fg="#e0e0e0", wrap="word" if opts["wrap"] else "none")
    txt.pack(fill="both", expand=True)
    v = {k: (tk.BooleanVar(value=opts[k]) if isinstance(opts[k], bool) else tk.IntVar(value=opts[k])) for k in opts}

    def apply(*_):
        for k in opts:
            try:
                opts[k] = v[k].get()
            except tk.TclError:      # a half-typed number
                return
        opts["refresh"], opts["log_lines"], opts["font"] = max(1, opts["refresh"]), max(1, opts["log_lines"]), max(6, opts["font"])
        root.attributes("-topmost", opts["top"])
        txt.config(wrap="word" if opts["wrap"] else "none", font=("Consolas", opts["font"]))
        state["now"] = True
        try:
            OPT_FILE.write_text(json.dumps(opts), encoding="utf-8")
        except OSError:
            pass

    look = {"bg": "#2d2d2d", "fg": "#e0e0e0"}
    for key, label in (("group", "Group same jobs"), ("wrap", "Wrap long lines"), ("top", "Always on top")):
        tk.Checkbutton(bar, text=label, variable=v[key], command=apply, selectcolor="#1e1e1e", activebackground="#2d2d2d",
                       activeforeground="#ffffff", **look).pack(side="left", padx=4)
    for key, label, lo, hi in (("log_lines", "Log lines", 3, 60), ("refresh", "Refresh (s)", 1, 60), ("font", "Text size", 7, 20)):
        tk.Label(bar, text=label, **look).pack(side="left", padx=(10, 2))
        tk.Spinbox(bar, from_=lo, to=hi, width=3, textvariable=v[key], command=apply).pack(side="left")
        v[key].trace_add("write", apply)
    tk.Button(bar, text="Refresh now", command=lambda: state.__setitem__("now", True)).pack(side="right", padx=4)
    root.attributes("-topmost", opts["top"])
    txt.tag_config("hot", foreground="#ffb347")

    def show():
        if state["text"] == state.get("shown"):      # nothing new: keep the scroll position and any selection
            root.after(500, show)
            return
        state["shown"] = state["text"]
        y = txt.yview()[0]
        txt.config(state="normal")
        txt.delete("1.0", "end")
        txt.insert("1.0", state["text"])
        txt.yview_moveto(y)
        for word in ("RUNNING", "unknown", "TEST", "failed", "STOP", "error"):
            i = "1.0"
            while (i := txt.search(word, i, "end")):
                txt.tag_add("hot", i, f"{i}+{len(word)}c")
                i = f"{i}+1c"
        txt.config(state="disabled")
        root.after(500, show)

    threading.Thread(target=worker, daemon=True).start()
    show()
    root.mainloop()


if __name__ == "__main__":
    main()
