"""Dear Days 2 deck import: a small window that adds a Bushiroad Deck Log deck to the game.

Paste a Decklog deck code ("50Y33") or link (English or Japanese site) and press Import. The program
runs decklog_fetch.py, which shows the deck's Decklog page in a small window (Edge WebView2), reads the
deck there and closes; this program then checks every card (decklog_import.py rules) and appends the
deck to the deck library. Deck JSON already on the clipboard (the bookmarklet's) is used at once. The
game must be closed: it rewrites the deck library while it runs.
"""

from __future__ import annotations

import ctypes
import faulthandler
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import tkinter as tk
from collections import Counter
from pathlib import Path
from tkinter import font as tkfont, ttk

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decklog_import as dl  # noqa: E402

WAIT_SECONDS = 120
LOG = Path(__file__).resolve().parent / "dd2_deck_import.log"
FETCH = Path(__file__).resolve().parent / "decklog_fetch.py"

# The clipboard is read through Windows, not Tk: Tk 9.0's clipboard_get crashed the whole program
# (segmentation fault) on a deck JSON with Japanese text, which is what the userscript sends.
_user32 = ctypes.WinDLL("user32", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
_user32.OpenClipboard.argtypes = [ctypes.c_void_p]
_user32.OpenClipboard.restype = ctypes.c_bool
_user32.CloseClipboard.restype = ctypes.c_bool
_user32.GetClipboardData.argtypes = [ctypes.c_uint]
_user32.GetClipboardData.restype = ctypes.c_void_p
_kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
_kernel32.GlobalLock.restype = ctypes.c_void_p
_kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
_kernel32.GlobalSize.argtypes = [ctypes.c_void_p]
_kernel32.GlobalSize.restype = ctypes.c_size_t
CF_UNICODETEXT = 13


def clipboard_text() -> str:
    for _ in range(10):
        if _user32.OpenClipboard(None):
            break
        time.sleep(0.02)
    else:
        return ""
    try:
        handle = _user32.GetClipboardData(CF_UNICODETEXT)
        if not handle:
            return ""
        pointer = _kernel32.GlobalLock(handle)
        if not pointer:
            return ""
        try:
            size = _kernel32.GlobalSize(handle) // 2
            text = ctypes.wstring_at(pointer, size)
        finally:
            _kernel32.GlobalUnlock(handle)
        return text.split("\0", 1)[0]
    finally:
        _user32.CloseClipboard()


def classify(text: str):
    """('deck', dict) | ('code', (code, site)) | ('official', uri) | (None, None); site 'en', 'jp' or 'any'."""
    text = (text or "").strip()
    if text.startswith("{"):
        try:
            deck = json.loads(text)
        except ValueError:
            return None, None
        return ("deck", deck) if isinstance(deck, dict) and deck.get("deck_id") else (None, None)
    m = dl.OFFICIAL_RE.search(text)
    if m:
        return "official", m.group(1)
    m = re.search(r"decklog(-en)?\.bushiroad\.com/view/([A-Za-z0-9]+)", text)
    if m:
        return "code", (m.group(2).upper(), "en" if m.group(1) else "jp")
    if re.fullmatch(r"[A-Za-z0-9]{3,10}", text):
        return "code", (text.upper(), "any")
    return None, None


def deck_url(code: str, site: str) -> str:
    host = "decklog.bushiroad.com" if site == "jp" else "decklog-en.bushiroad.com"
    return f"https://{host}/view/{code}#{'dd2import-any' if site == 'any' else 'dd2import'}"


def remove_quietly(path: Path):
    """Delete a temp file; Windows may still hold it open for a moment (the Decklog window just closed,
    or a virus scanner), which is no reason to fail the import. Old leftovers are swept on the next start."""
    try:
        path.unlink(missing_ok=True)
    except OSError:
        pass
    for old in Path(tempfile.gettempdir()).glob("dd2_decklog_*.json*"):
        try:
            if time.time() - old.stat().st_mtime > 3600:
                old.unlink()
        except OSError:
            pass


# vgsim Studio's colours (vgsim_studio/ui), so the two tools look like one family
BG, PANEL, PANEL2, PANEL3, LINE = "#0b0d12", "#151922", "#1b202c", "#232a39", "#2a3142"
TEXT, MUTED, DIM = "#eef1f7", "#a3acbf", "#76809a"
ACCENT, ACCENT2, GOLD = "#f6bd45", "#9b7bff", "#ffd36b"
TONE = {"idle": MUTED, "busy": ACCENT2, "good": "#3ddc97", "bad": "#ff5d73", "warn": "#ffb547"}
UI, DISPLAY = "Segoe UI", "Segoe UI Variable Display"
SPIN = "◐◓◑◒"


def dark_title_bar(root: tk.Tk):
    """Windows 11 dark caption (DWMWA_USE_IMMERSIVE_DARK_MODE); older Windows keeps the light one."""
    try:
        hwnd = _user32.GetParent(root.winfo_id())
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(ctypes.c_int(1)), 4)
    except (AttributeError, OSError):
        pass


def style(root: tk.Tk):
    root.configure(background=BG)
    s = ttk.Style(root)
    s.theme_use("clam")
    flat = dict(bordercolor=LINE, lightcolor=PANEL2, darkcolor=PANEL2)
    s.configure(".", background=BG, foreground=TEXT, font=(UI, 10), troughcolor=PANEL, focuscolor=ACCENT2, **flat)
    s.configure("Panel.TFrame", background=PANEL)
    s.configure("Panel.TLabel", background=PANEL, foreground=DIM, font=(UI, 9, "bold"))
    s.configure("Title.TLabel", foreground=GOLD, font=(DISPLAY, 20, "bold"))
    s.configure("Sub.TLabel", foreground=DIM)
    s.configure("Deck.TLabel", font=(DISPLAY, 14, "bold"))
    s.configure("Chip.TLabel", background=PANEL3, foreground=MUTED, font=(UI, 9), padding=(9, 2))
    s.configure("Status.TLabel", font=(UI, 10, "bold"))
    s.configure("Foot.TLabel", foreground=DIM, font=(UI, 8))
    s.configure("TEntry", fieldbackground=PANEL2, foreground=TEXT, insertcolor=GOLD, padding=(8, 5), **flat)
    s.map("TEntry", bordercolor=[("focus", ACCENT2)], lightcolor=[("focus", ACCENT2)])
    s.configure("TButton", background=PANEL3, padding=(14, 5), **flat)
    s.map("TButton", background=[("disabled", PANEL2), ("active", LINE)], foreground=[("disabled", DIM)])
    s.configure("Accent.TButton", background=ACCENT, foreground="#1a1406", font=(UI, 10, "bold"),
                bordercolor=ACCENT, lightcolor=ACCENT, darkcolor=ACCENT)
    s.map("Accent.TButton", background=[("disabled", PANEL3), ("active", GOLD)], foreground=[("disabled", DIM)])
    s.configure("Panel.TCheckbutton", background=PANEL, foreground=MUTED, indicatorbackground=PANEL2,
                indicatorforeground=GOLD, upperbordercolor=LINE, lowerbordercolor=LINE)
    s.map("Panel.TCheckbutton", background=[("active", PANEL)], foreground=[("active", TEXT)],
          indicatorbackground=[("selected", PANEL2), ("active", PANEL3)])
    rows = tkfont.Font(root, font=(UI, 10)).metrics("linespace") + 8
    s.configure("Treeview", background=PANEL, fieldbackground=PANEL, rowheight=rows, borderwidth=0,
                bordercolor=PANEL, lightcolor=PANEL, darkcolor=PANEL)
    s.map("Treeview", background=[("selected", "#2c2550")], foreground=[("selected", TEXT)])
    s.configure("Treeview.Heading", background=PANEL2, foreground=DIM, font=(UI, 9, "bold"), relief="flat",
                padding=(6, 4), **flat)
    s.map("Treeview.Heading", background=[("active", PANEL3)])
    s.configure("Vertical.TScrollbar", background=PANEL3, arrowcolor=MUTED, bordercolor=PANEL,
                lightcolor=PANEL3, darkcolor=PANEL3, gripcount=0)
    s.map("Vertical.TScrollbar", background=[("active", LINE)])


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.db = None
        self.waiting = None                       # (code, deadline, fetch process, its output file)
        self.spin = 0
        root.title("DD2 Deck Import")
        root.minsize(780, 600)
        style(root)
        outer = ttk.Frame(root, padding=(22, 16, 22, 10))
        outer.pack(fill="both", expand=True)

        head = ttk.Frame(outer)
        head.pack(fill="x")
        ttk.Label(head, text="DD2 Deck Import", style="Title.TLabel").pack(side="left")
        ttk.Label(head, text="Decklog  →  Vanguard Dear Days 2", style="Sub.TLabel").pack(side="left", padx=(14, 0),
                                                                                           pady=(9, 0))

        card = ttk.Frame(outer, style="Panel.TFrame", padding=(16, 12))
        card.pack(fill="x", pady=(14, 10))
        ttk.Label(card, text="DECKLOG CODE OR LINK  ·  OR OFFICIAL DECK RECIPE LINK (EN / JP)", style="Panel.TLabel").pack(anchor="w")
        row = ttk.Frame(card, style="Panel.TFrame")
        row.pack(fill="x", pady=(6, 10))
        self.entry = ttk.Entry(row, font=(UI, 13))
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda e: self.start())
        ttk.Button(row, text="Paste", command=self.paste).pack(side="left", padx=(10, 0), fill="y")
        self.button = ttk.Button(row, text="Import", style="Accent.TButton", command=self.start)
        self.button.pack(side="left", padx=(8, 0), fill="y")
        self.force = tk.BooleanVar(value=False)
        ttk.Checkbutton(card, text="Add even with problems (fix it in the deck editor)", variable=self.force,
                        style="Panel.TCheckbutton").pack(anchor="w")
        self.replace = tk.BooleanVar(value=False)
        ttk.Checkbutton(card, text="Replace my deck with the same name (refills a short deck; its in-game edits are lost)",
                        variable=self.replace, style="Panel.TCheckbutton").pack(anchor="w", pady=(4, 0))

        self.status = ttk.Label(outer, style="Status.TLabel")
        self.status.pack(anchor="w", pady=(2, 10))

        top = ttk.Frame(outer)
        top.pack(fill="x")
        self.deck_title = ttk.Label(top, text="No deck yet", style="Deck.TLabel")
        self.deck_title.pack(side="left")
        self.chips = ttk.Frame(top)
        self.chips.pack(side="right")

        table = ttk.Frame(outer)
        table.pack(fill="both", expand=True, pady=(8, 8))
        self.tree = ttk.Treeview(table, columns=("qty", "grade", "code", "name"), selectmode="browse")
        for col, text, width, anchor in (("#0", "ZONE", 130, "w"), ("qty", "QTY", 54, "center"),
                                         ("grade", "GRADE", 64, "center"), ("code", "CARD NO.", 150, "w"),
                                         ("name", "NAME", 320, "w")):
            self.tree.heading(col, text=text, anchor=anchor)
            self.tree.column(col, width=width, minwidth=40, anchor=anchor, stretch=col == "name")
        self.tree.tag_configure("section", foreground=GOLD, font=(UI, 10, "bold"))
        self.tree.tag_configure("first", foreground=ACCENT2)
        bar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=bar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        bar.pack(side="left", fill="y")

        self.out = tk.Text(outer, height=6, wrap="word", background=PANEL, foreground=MUTED, font=(UI, 10),
                           relief="flat", borderwidth=0, padx=12, pady=8, highlightthickness=0,
                           selectbackground="#2c2550", insertbackground=GOLD)
        self.out.pack(fill="x")
        for tone, color in TONE.items():
            self.out.tag_configure(tone, foreground=color)
        self.out.configure(state="disabled")
        ttk.Label(outer, text=f"Deck library: {dl.LIBRARY}", style="Foot.TLabel").pack(anchor="w", pady=(8, 0))

        self.say("Ready")
        self.write("Close the game, copy a Decklog code or link, then press Import.")
        self.paste(quiet=True)
        self.entry.focus_set()

    # ---- output -------------------------------------------------------------------------------
    def say(self, status: str, tone: str = "idle", mark: str = "●"):
        self.status.configure(text=f"{mark}  {status}", foreground=TONE[tone])

    def write(self, text: str, clear: bool = False, tone: str | None = None):
        self.out.configure(state="normal")
        if clear:
            self.out.delete("1.0", "end")
        if text or not clear:
            self.out.insert("end", text + "\n", (tone,) if tone else ())
        self.out.see("end")
        self.out.configure(state="disabled")

    def show_deck(self, d: dict):
        reg = {1: "Standard", 2: "Vintage"}.get(d["regulation"], str(d["regulation"]))
        self.deck_title.configure(text=d["title"])
        for chip in self.chips.winfo_children():
            chip.destroy()
        for text in (d["code"], reg, f"{len(d['main'])} main", f"{len(d['ride'])} ride" if d["ride"] else "",
                     f"{len(d['g_zone'])} G zone" if d["g_zone"] else ""):
            if text:
                ttk.Label(self.chips, text=text, style="Chip.TLabel").pack(side="left", padx=(6, 0))
        self.tree.delete(*self.tree.get_children())
        for label, cards, grouped in (("Ride deck", d["ride"], False), ("Main deck", d["main"], True),
                                      ("G zone", d["g_zone"], True)):
            if not cards:
                continue
            section = self.tree.insert("", "end", text=label, values=(len(cards), "", "", ""), open=True,
                                       tags=("section",))
            for c, n in (Counter(cards).items() if grouped else ((c, 1) for c in cards)):
                first = c is d.get("first")
                name = (c.name or c.name_jp) + ("   ★ first vanguard" if first else "")
                self.tree.insert(section, "end", values=(f"{n}×", f"G{c.grade}", c.code, name),
                                 tags=("first",) if first else ())
        self.write("", clear=True)
        for n in d["notes"]:
            self.write("note  " + n, tone="warn")
        for p in d["problems"]:
            self.write("problem  " + p, tone="bad")
        if not d["notes"] and not d["problems"]:
            self.write("Every card matched exactly.", tone="good")

    def clipboard(self) -> str:
        try:
            return clipboard_text()
        except OSError:
            return ""

    def paste(self, quiet: bool = False):
        kind, value = classify(self.clipboard())
        if kind == "official":
            self.entry.delete(0, "end")
            self.entry.insert(0, "https://" + value)
        elif kind == "code":
            self.entry.delete(0, "end")
            self.entry.insert(0, value[0] if value[1] == "any" else deck_url(value[0], value[1]).split("#")[0])
        elif not quiet:
            self.say("The clipboard holds no Decklog code or link.", "bad")

    # ---- import -------------------------------------------------------------------------------
    def start(self):
        if self.waiting:
            return
        text = self.entry.get().strip() or self.clipboard()
        kind, value = classify(text)
        if kind is None:
            kind, value = classify(self.clipboard())
        if kind is None:
            self.say("Enter a Decklog deck code (like 50Y33), a deck link or an official deck recipe link.", "bad")
            return
        if dl.game_running():
            self.say("Close Vanguard Dear Days 2 first: it rewrites the deck library while it runs.", "bad")
            return
        if kind == "deck":
            self.take(value)
            return
        if kind == "official":
            self.official(value)
            return
        code, site = value
        out = Path(tempfile.gettempdir()) / f"dd2_decklog_{code}_{os.getpid()}.json"
        remove_quietly(out)
        try:
            # -E: pywebview lives in the user site-packages (this program runs isolated, -I)
            with open(LOG, "a", encoding="utf-8") as log:
                proc = subprocess.Popen([sys.executable, "-E", str(FETCH), code, site, str(out)],
                                        stdout=log, stderr=log, creationflags=subprocess.CREATE_NO_WINDOW)
        except OSError as e:
            self.say(f"Cannot start the Decklog window: {e}", "bad")
            return
        self.waiting = (code, time.time() + WAIT_SECONDS, proc, out)
        self.button.configure(state="disabled")
        self.write(f"Reading deck {code} from Decklog: a small Decklog window opens and closes by itself.", clear=True)
        self.root.after(0, self.poll)

    def official(self, uri: str):
        """An official deck recipe page (en.cf-vanguard.com or the Japanese cf-vanguard.com): every deck on it (team pages have 3) is checked and added."""
        self.say(f"Reading deck recipe {uri} from the official site ...", "busy")
        self.root.update_idletasks()
        try:
            decks = dl.official_decks(uri)
        except (OSError, ValueError) as e:
            self.say(f"Official site: {e}", "bad")
            return
        if not decks:
            self.say(f"Deck recipe {uri} has no decks.", "bad")
            return
        results = []
        for deck in decks:
            self.take(deck)
            results.append((deck["title"], self.status.cget("text"), str(self.status.cget("foreground"))))
        if len(decks) > 1:                          # the table shows the last deck; list what happened to each
            self.say(f"{len(decks)} decks on {uri}: see the list below.", "idle")
            tones = {v: k for k, v in TONE.items()}
            for title, status, color in results:
                self.write(f"{title}: {status.lstrip('● ')}", tone=tones.get(color))

    def poll(self):
        if not self.waiting:
            return
        code, deadline, proc, out = self.waiting
        self.spin += 1
        self.say(f"Reading deck {code} from Decklog ...", "busy", SPIN[self.spin % len(SPIN)])
        deck = None
        if out.exists():                            # written before the window closes
            try:
                deck = json.loads(out.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                deck = None                         # still being written
        if deck is not None:
            self.stop_waiting()
            remove_quietly(out)                     # may still be held open for a moment (WinError 32)
            if deck.get("_dd2") == "error":
                self.say("Decklog: " + str(deck.get("message") or "no such deck"), "bad")
                self.write(str(deck.get("message") or "No such deck."), tone="bad")
            else:
                self.root.lift()
                self.take(deck)
            return
        if proc.poll() is not None and not out.exists():
            self.stop_waiting()
            self.say("The Decklog window closed without a deck.", "bad")
            self.write("Is pywebview installed for this Python (python -m pip install --user pywebview)?\n"
                       f"Details may be in {LOG.name}.")
            return
        if time.time() > deadline:
            proc.kill()
            self.stop_waiting()
            self.say("Decklog did not answer in time.", "bad")
            return
        self.root.after(300, self.poll)

    def stop_waiting(self):
        self.waiting = None
        self.button.configure(state="normal")

    def take(self, deck: dict):
        if str(deck.get("game_title_id", "1")) != "1":
            self.say(f"Deck {deck.get('deck_id')} is not a Cardfight!! Vanguard deck.", "bad")
            return
        if self.db is None:
            self.say("Reading the game's card list ...", "busy")
            self.root.update_idletasks()
            self.db = dl.CardDB(dl.GAME_DEFAULT)
        self.say("Checking the cards (missing triggers are looked up on DingDongDB) ...", "busy")
        self.root.update_idletasks()
        d = dl.build_deck(self.db, deck, None)
        self.show_deck(d)
        if not d["main"]:
            self.say("Nothing to add.", "bad")
            return
        if d["problems"] and not self.force.get():
            self.say("Not added: see the problems below (or tick 'Add even with problems').", "bad")
            return
        if dl.game_running():
            self.say("Close Vanguard Dear Days 2 first: it rewrites the deck library while it runs.", "bad")
            return
        if not dl.LIBRARY.exists():
            self.say("No deck library yet: start the game with the mod loader once.", "bad")
            return
        lib = dl.Library(dl.LIBRARY)
        record = dl.deck_record(d)
        same = lib.find_same(record)
        if same is not None and not self.force.get():
            self.say(f"Deck {d['code']} is already in your decks.", "warn")
            return
        named = next((i for i, r in lib.decks if dl.deck_name(r) == d["title"]), None)
        if self.replace.get():
            if named is None:
                self.say(f"No deck named \"{d['title']}\" to replace: untick Replace to add it.", "bad")
                return
            backup = dl.replace_deck(named, record)
            self.say(f"Replaced your deck \"{d['title']}\" with Decklog {d['code']}.", "good")
            self.write(f"Previous save + deck library saved in {backup}")
            return
        if named is not None and not self.force.get():
            self.say(f"You already have a deck named \"{d['title']}\": tick Replace to refill it, "
                     "or Add even with problems to add a second one.", "warn")
            return
        lib.append(record)
        backup = lib.save()
        self.say(f"Added deck {d['code']}. Start the game: it is at the end of the ALL tab.", "good")
        self.write(f"Previous deck library saved as {backup}")


def main():
    # pythonw has no console: errors go to dd2_deck_import.log (a hard crash too, via faulthandler)
    log = open(LOG, "a", encoding="utf-8", buffering=1)
    faulthandler.enable(log)
    sys.stderr = log
    root = tk.Tk()
    try:
        root.tk.call("tk", "scaling", root.winfo_fpixels("1i") / 72)
    except tk.TclError:
        pass
    app = App(root)
    root.update_idletasks()
    dark_title_bar(root)

    def on_error(kind, value, tb):
        import traceback
        log.write(time.strftime("%Y-%m-%d %H:%M:%S ") + "".join(traceback.format_exception(kind, value, tb)))
        app.stop_waiting()
        app.say(f"Error: {value} (details in {LOG.name})", "bad")

    root.report_callback_exception = on_error
    root.mainloop()


if __name__ == "__main__":
    main()
