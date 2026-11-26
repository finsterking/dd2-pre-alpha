"""Fully hands-off autoplay (2026-11-09): start the game, walk title -> MENU -> FIGHT MENU -> CPU FIGHT by itself, let the engine's
autoplay (10.6.113, auto=1, quit=1) play every fight, wait for the game to close, print the report.

    python -E -X utf8 -m vgsim autoplay drive [plan options]      (the plan must already be written with --auto --quit)

How it sees and presses: the game window is captured with PrintWindow (works while covered) and scaled to 800 x 450; held keys
(0.12 s, as the game polls input once a frame) go to the game with keybd_event after bringing it to the front. The screen is
known by its highlight, measured on the live game 2026-11-09:
  title      red bar in x 480-760: NEW GAME / LOAD GAME / QUIT; LOAD GAME's bar peaks near y 338. Enter is pressed ONLY when the
             bar is on LOAD GAME (NEW GAME would start a new save).
  MENU       red bar in x 0-380: STORY y 133, then one row every 44 px; FIGHT y 177.
  FIGHT MENU red outline: World Fight (88-396, 70-380), CPU Fight (404-714, 70-170), Fighter Log (404-714, 174-274); right from
             World Fight lands on Fighter Log, up from there is CPU Fight.
  CPU FIGHT  the engine takes over (auto=1): nothing more to press.
Every step is checked on the next screenshot; nothing is pressed on a screen it does not recognise.
"""
import ctypes
import ctypes.wintypes as wt
import subprocess
import time
from pathlib import Path

from . import carddb as cdb

u32 = ctypes.WinDLL("user32", use_last_error=True)
gdi = ctypes.WinDLL("gdi32", use_last_error=True)
EXE = cdb.GAME / "VGDD2.exe"
VK = {"up": 0x26, "down": 0x28, "left": 0x25, "right": 0x27, "enter": 0x0D}


def game_pid():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq VGDD2.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    return int(out.split(",")[1].strip('"')) if "VGDD2.exe" in out else None


def game_window(pid):
    found = []

    def cb(w, _):
        p = wt.DWORD()
        u32.GetWindowThreadProcessId(w, ctypes.byref(p))
        if p.value == pid and u32.IsWindowVisible(w) and u32.GetWindowTextLengthW(w) > 0:
            found.append(w)
        return True
    u32.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)(cb), 0)
    return found[0] if found else None


def capture(hwnd):
    """The client area as a PIL image scaled to 800 x 450 (PrintWindow: works while the window is covered)."""
    from PIL import Image
    r = wt.RECT()
    u32.GetClientRect(hwnd, ctypes.byref(r))
    w, h = r.right, r.bottom
    hdc = u32.GetDC(hwnd)
    mdc = gdi.CreateCompatibleDC(hdc)
    bmp = gdi.CreateCompatibleBitmap(hdc, w, h)
    gdi.SelectObject(mdc, bmp)
    u32.PrintWindow(hwnd, mdc, 3)

    class BIH(ctypes.Structure):
        _fields_ = [("biSize", wt.DWORD), ("biWidth", wt.LONG), ("biHeight", wt.LONG), ("biPlanes", wt.WORD),
                    ("biBitCount", wt.WORD), ("biCompression", wt.DWORD), ("biSizeImage", wt.DWORD), ("a", wt.LONG),
                    ("b", wt.LONG), ("c", wt.DWORD), ("d", wt.DWORD)]
    bih = BIH(ctypes.sizeof(BIH), w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bih), 0)
    gdi.DeleteObject(bmp)
    gdi.DeleteDC(mdc)
    u32.ReleaseDC(hwnd, hdc)
    return Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB").resize((800, 450))


def red(px, x0, y0, x1, y1, step=2):
    return sum(1 for x in range(x0, x1, step) for y in range(y0, y1, step)
               if px[x, y][0] > 170 and px[x, y][1] < 65 and px[x, y][2] < 65)


def bar_y(px, x0, x1, y0, y1):
    """y of the red highlight bar in the box (-1 = none)."""
    rows = [sum(1 for x in range(x0, x1) if px[x, y][0] > 170 and px[x, y][1] < 70 and px[x, y][2] < 70) for y in range(y0, y1)]
    best = max(range(len(rows)), key=lambda i: rows[i])
    return y0 + best if rows[best] > 20 else -1


def header(px):
    """(yellow pixels of 'MENU', yellow pixels right of it): MENU (450, 0), FIGHT MENU (410, 500), CPU FIGHT / title (0, 0)."""
    yel = lambda x0, x1: sum(1 for x in range(x0, x1) for y in range(12, 42)
                             if px[x, y][0] > 200 and px[x, y][1] > 150 and px[x, y][2] < 90)
    return yel(42, 136), yel(140, 240)


def screen(img):
    """('title', bar y) / ('menu', bar y) / ('fight', box) / ('unknown', None). The header text tells the menus apart
    (yellow MENU, yellow FIGHT MENU, white CPU FIGHT), the red highlight where the cursor is."""
    px = img.load()
    left, right = header(px)
    if left > 300 and right > 300:
        boxes = {"world": red(px, 88, 70, 396, 380), "cpu": red(px, 404, 70, 714, 170), "log": red(px, 404, 174, 714, 274)}
        return ("fight", max(boxes, key=boxes.get)) if max(boxes.values()) > 150 else ("unknown", None)
    if left > 300:
        y = bar_y(px, 0, 380, 80, 400)
        return ("menu", y) if y > 0 else ("unknown", None)
    y = bar_y(px, 480, 760, 270, 400)
    if y > 0:
        return "title", y
    return "unknown", None


def press(hwnd, name, hold=0.12):
    fg = u32.GetForegroundWindow()
    if fg != hwnd:
        cur = ctypes.windll.kernel32.GetCurrentThreadId()
        other = u32.GetWindowThreadProcessId(fg, None)
        u32.AttachThreadInput(cur, other, True)
        u32.ShowWindow(hwnd, 9)
        u32.SetForegroundWindow(hwnd)
        u32.AttachThreadInput(cur, other, False)
        time.sleep(0.3)
    vk = VK[name]
    scan = u32.MapVirtualKeyW(vk, 0)
    ext = 1 if name in ("up", "down", "left", "right") else 0
    u32.keybd_event(vk, scan, ext, 0)
    time.sleep(hold)
    u32.keybd_event(vk, scan, ext | 2, 0)


def walk(hwnd, timeout=240):
    """Title -> CPU FIGHT. True once CPU Fight was opened."""
    t0, last = time.time(), None
    while time.time() - t0 < timeout:
        img = capture(hwnd)
        kind, where = screen(img)
        if (kind, where) != last:
            print(f"  screen: {kind} {where}")
            last = (kind, where)
        if kind == "title":
            if 325 <= where <= 350:
                press(hwnd, "enter")
                time.sleep(3)
            else:
                press(hwnd, "down" if where < 325 else "up")
                time.sleep(0.8)
        elif kind == "menu":
            if 165 <= where <= 190:
                press(hwnd, "enter")
                time.sleep(2.5)
            else:
                press(hwnd, "down" if where < 165 else "up")
                time.sleep(0.8)
        elif kind == "fight":
            if where == "cpu":
                press(hwnd, "enter")
                return True
            press(hwnd, "right" if where == "world" else "up")
            time.sleep(0.8)
        else:
            time.sleep(1)                       # loading, logos, an animation frame: look again
    return False


def drive(args):
    plan = cdb.GAME / "vgdd2_autoplay.txt"
    text = plan.read_text(encoding="utf-8") if plan.exists() else ""
    if "auto=1" not in text or "quit=1" not in text:
        raise SystemExit("write the plan first with --auto --quit (vgsim autoplay plan ... --auto --quit)")
    folder = Path.home() / "Saved Games" / "VGDD2" / "Autoplay"
    before = set(folder.glob("*.tsv")) if folder.exists() else set()
    pid = game_pid()
    if not pid:
        print("starting the game (Steam in the background, as the launcher does)")
        subprocess.run(["powershell", "-NoProfile", "-Command",
                        "$s = Get-ItemProperty 'HKCU:\\Software\\Valve\\Steam' -ErrorAction SilentlyContinue; "
                        "if ($s -and -not (Get-Process steam -ErrorAction SilentlyContinue)) { Start-Process $s.SteamExe -ArgumentList '-silent'; Start-Sleep 15 }"])
        subprocess.Popen([str(EXE)], cwd=str(cdb.GAME))
        for _ in range(120):
            time.sleep(1)
            pid = game_pid()
            if pid and game_window(pid):
                break
    hwnd = game_window(pid) if pid else None
    if not hwnd:
        raise SystemExit("the game window did not appear")
    print("walking to CPU FIGHT")
    if not walk(hwnd):
        raise SystemExit("could not reach CPU FIGHT (screenshots did not match a known screen)")
    print("CPU FIGHT open: the engine plays the plan; waiting for the game to close")
    while game_pid():
        time.sleep(5)
    new = sorted(set(folder.glob("*.tsv")) - before, key=lambda p: p.stat().st_mtime)
    if not new:
        raise SystemExit("the game closed without results")
    from .autoplay import report

    class A:
        tsv = str(new[-1])
    return report(A)
