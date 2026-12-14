"""Dear Days 2 Deck Import: modern native window (Edge WebView2 via pywebview) backed by a local API server.

Paste a Decklog code ("50Y33"), Decklog link (EN/JP), official Vanguard deck recipe link (EN/JP),
or Decklog JSON to inspect, preview, and add decks to Vanguard Dear Days 2's deck library, or browse
and manage existing decks in your library.

Launched by "DD2 Deck Import.cmd" (pythonw -E -X utf8 dd2_deck_import.pyw).
"""

from __future__ import annotations

import ctypes
import faulthandler
import json
import mimetypes
import os
import re
import struct
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import uuid
from ctypes import wintypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
UI_DIR = HERE / "ui"
LOG = HERE / "dd2_deck_import.log"
FETCH = HERE / "decklog_fetch.py"
WAIT_SECONDS = 120

sys.path.insert(0, str(HERE))
import decklog_import as dl  # noqa: E402

# ---- Win32 clipboard (thread-safe, UTF-16LE) --------------------------------------------------

_user32 = ctypes.WinDLL("user32", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
_user32.OpenClipboard.argtypes = [ctypes.c_void_p]
_user32.OpenClipboard.restype = ctypes.c_bool
_user32.CloseClipboard.restype = ctypes.c_bool
_user32.EmptyClipboard.restype = ctypes.c_bool
_user32.GetClipboardData.argtypes = [ctypes.c_uint]
_user32.GetClipboardData.restype = ctypes.c_void_p
_user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
_user32.SetClipboardData.restype = wintypes.HANDLE
_kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
_kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
_kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
_kernel32.GlobalLock.restype = ctypes.c_void_p
_kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
_kernel32.GlobalSize.argtypes = [ctypes.c_void_p]
_kernel32.GlobalSize.restype = ctypes.c_size_t
CF_UNICODETEXT = 13


def clipboard_get() -> str:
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


def clipboard_set(text: str) -> bool:
    data = (text + "\0").encode("utf-16-le")
    handle = _kernel32.GlobalAlloc(0x0042, len(data))  # GMEM_MOVEABLE | GMEM_ZEROINIT
    if not handle:
        return False
    ptr = _kernel32.GlobalLock(handle)
    if not ptr:
        return False
    try:
        ctypes.memmove(ptr, data, len(data))
    finally:
        _kernel32.GlobalUnlock(handle)
    for _ in range(10):
        if _user32.OpenClipboard(None):
            break
        time.sleep(0.02)
    else:
        return False
    try:
        _user32.EmptyClipboard()
        return bool(_user32.SetClipboardData(CF_UNICODETEXT, handle))
    finally:
        _user32.CloseClipboard()


# ---- input classification & temp cleanup ------------------------------------------------------

def classify(text: str) -> tuple[str | None, object]:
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
    if re.fullmatch(r"[A-Za-z0-9]{3,12}", text):
        return "code", (text.upper(), "any")
    return None, None


def deck_url(code: str, site: str) -> str:
    host = "decklog.bushiroad.com" if site == "jp" else "decklog-en.bushiroad.com"
    return f"https://{host}/view/{code}"


def remove_quietly(path: Path) -> None:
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


# ---- application state & background workers ---------------------------------------------------

class AppState:
    def __init__(self):
        self._lock = threading.RLock()
        self.db: dl.CardDB | None = None
        self.catalog: dl.AccessoryCatalog | None = None
        self.db_state: str = "loading"
        self.db_error: str = ""
        self.jobs: dict[str, dict] = {}
        self.tokens: dict[str, dict] = {}           # token -> raw Decklog-shaped dict for instant commit
        self._procs: dict[str, subprocess.Popen] = {}
        self._db_ready = threading.Event()
        threading.Thread(target=self._load_db, daemon=True, name="CardDBLoader").start()

    def _load_db(self) -> None:
        try:
            db = dl.CardDB(dl.GAME_DEFAULT)
            catalog = dl.AccessoryCatalog(dl.GAME_DEFAULT)
            with self._lock:
                self.db = db
                self.catalog = catalog
                self.db_state = "ready"
                self.db_error = ""
        except Exception as e:  # noqa: BLE001
            with self._lock:
                self.db_state = "error"
                self.db_error = str(e)
        finally:
            self._db_ready.set()

    def require_catalog(self) -> dl.AccessoryCatalog:
        self._db_ready.wait()
        with self._lock:
            if self.catalog is not None:
                return self.catalog
            self.catalog = dl.AccessoryCatalog(dl.GAME_DEFAULT)
            return self.catalog

    def require_db(self) -> dl.CardDB:
        self._db_ready.wait()
        with self._lock:
            if self.db is not None:
                return self.db
            raise dl.DeckImportError(self.db_error or "Card database failed to load.")

    def status_payload(self) -> dict:
        slot = dl.save_slot()
        lib_path = dl.library_path_for(slot)
        dl.SLOT = slot
        dl.LIBRARY = lib_path
        lib_exists = lib_path.exists()
        lib_count = 0
        if lib_exists:
            try:
                lib_count = len(dl.Library(lib_path).decks)
            except Exception:  # noqa: BLE001
                lib_count = 0
        with self._lock:
            db_state = self.db_state
            db_cards = len(self.db.cards) if self.db else 0
            db_error = self.db_error
        return {
            "db_state": db_state,
            "db_cards": db_cards,
            "db_error": db_error,
            "slot": slot,
            "slot_label": "Main Save" if not slot else f"SAVE {slot + 1}",
            "library_path": str(lib_path),
            "library_exists": lib_exists,
            "library_count": lib_count,
            "game_path": str(dl.GAME_DEFAULT),
            "game_running": dl.game_running(),
        }

    def list_library(self) -> list[dict]:
        slot = dl.save_slot()
        lib_path = dl.library_path_for(slot)
        dl.SLOT = slot
        dl.LIBRARY = lib_path
        if not lib_path.exists():
            return []
        lib = dl.Library(lib_path)
        items = []
        for deck_id, rec in lib.decks:
            reg = struct.unpack_from("<i", rec, 0x1D4)[0]
            nat = struct.unpack_from("<i", rec, 0x150)[0]
            main_count = sum(1 for k in range(60) if struct.unpack_from("<I", rec, 4 * k)[0])
            ride_count = sum(1 for k in range(10) if struct.unpack_from("<I", rec, 0xF0 + 4 * k)[0])
            g_count = sum(1 for k in range(dl.G_ZONE_MAX) if struct.unpack_from("<I", rec, dl.G_ZONE + 4 * k)[0])
            y, mo, day, hh, mm, _ss = struct.unpack_from("<6H", rec, 0x1F0)
            items.append({
                "deck_id": deck_id,
                "title": dl.deck_name(rec),
                "regulation": reg,
                "regulation_name": dl.REGULATION_NAMES.get(reg, str(reg)),
                "nation": nat,
                "nation_name": dl.NATION_NAMES.get(nat, f"Nation {nat}"),
                "main_count": main_count,
                "ride_count": ride_count,
                "g_count": g_count,
                "created": f"{y:04d}-{mo:02d}-{day:02d} {hh:02d}:{mm:02d}" if y else "",
            })
        items.reverse()  # newest first
        return items

    def inspect_library_deck(self, deck_id: int) -> dict:
        db = self.require_db()
        slot = dl.save_slot()
        lib_path = dl.library_path_for(slot)
        lib = dl.Library(lib_path)
        rec = next((r for i, r in lib.decks if i == deck_id), None)
        if rec is None:
            raise dl.DeckImportError(f"Deck #{deck_id} not found in library.")
        return dl.serialize_deck(dl.inspect_record(db, deck_id, rec))

    def delete_library_deck(self, deck_id: int) -> dict:
        if dl.game_running():
            raise dl.DeckImportError("Close Vanguard Dear Days 2 first: it rewrites the deck library while it runs.")
        backup = dl.remove_deck(deck_id)
        return {"ok": True, "deck_id": deck_id, "backup": str(backup)}

    def rename_library_deck(self, deck_id: int, new_name: str) -> dict:
        if dl.game_running():
            raise dl.DeckImportError("Close Vanguard Dear Days 2 first: it rewrites the deck library while it runs.")
        backup = dl.rename_deck(deck_id, new_name)
        return {"ok": True, "deck_id": deck_id, "title": new_name.strip(), "backup": str(backup)}

    def update_library_accessories(self, deck_id: int, accessories: dict) -> dict:
        if dl.game_running():
            raise dl.DeckImportError("Close Vanguard Dear Days 2 first: it rewrites the deck library while it runs.")
        backup = dl.update_deck_accessories(deck_id, accessories)
        return {"ok": True, "deck_id": deck_id, "accessories": accessories, "backup": str(backup)}

    def recommend_for_library(self, deck_id: int) -> dict:
        db = self.require_db()
        cat = self.require_catalog()
        slot = dl.save_slot()
        lib = dl.Library(dl.library_path_for(slot))
        rec = next((r for i, r in lib.decks if i == deck_id), None)
        if rec is None:
            raise dl.DeckImportError(f"Deck #{deck_id} not found in library.")
        info = dl.inspect_record(db, deck_id, rec)
        return dl.recommend_accessories(cat, info)

    def recommend_for_token(self, token: str, name_override: str | None = None) -> dict:
        with self._lock:
            raw = self.tokens.get(token)
        if raw is None:
            raise dl.DeckImportError("Preview expired.")
        db = self.require_db()
        cat = self.require_catalog()
        built = dl.build_deck(db, raw, (name_override or "").strip() or None)
        return dl.recommend_accessories(cat, built)

    def commit_raw(self, raw_deck: dict, name_override: str | None, force: bool, replace: bool,
                   preview_only: bool = False, accessories: dict | None = None,
                   auto_accessories: bool = True) -> dict:
        if str(raw_deck.get("game_title_id", "1")) != "1":
            return {
                "ok": False,
                "saved": False,
                "tone": "bad",
                "message": f"Deck {raw_deck.get('deck_id')} is not a Cardfight!! Vanguard deck.",
                "deck": None,
            }
        db = self.require_db()
        cat = self.require_catalog()
        clean_name = (name_override or "").strip() or None
        built = dl.build_deck(db, raw_deck, clean_name)
        ai_rec = dl.recommend_accessories(cat, built)
        chosen_acc = accessories if accessories else (ai_rec if auto_accessories else None)
        built["accessories"] = {
            k: int(chosen_acc[k]) for k in dl.ACCESSORY_FIELDS if chosen_acc and k in chosen_acc
        } if chosen_acc else None
        serialized = dl.serialize_deck(built)
        serialized["recommended_accessories"] = ai_rec

        token = uuid.uuid4().hex[:12]
        with self._lock:
            self.tokens[token] = raw_deck
            if len(self.tokens) > 40:
                oldest = next(iter(self.tokens))
                self.tokens.pop(oldest, None)

        base = {"token": token, "deck": serialized, "backup": ""}

        if preview_only:
            if built["problems"]:
                return {**base, "ok": True, "saved": False, "tone": "warn",
                        "message": f"Preview ready for \"{built['title']}\" ({len(built['problems'])} problem(s) found)."}
            return {**base, "ok": True, "saved": False, "tone": "idle",
                    "message": f"Preview ready for \"{built['title']}\". Click Add to Library to save it."}

        if not built["main"]:
            return {**base, "ok": False, "saved": False, "tone": "bad", "message": "Nothing to add (empty main deck)."}
        if built["problems"] and not force:
            return {**base, "ok": False, "saved": False, "tone": "bad",
                    "message": "Not added: fix the problems below, or enable 'Add even with problems'."}
        if dl.game_running():
            return {**base, "ok": False, "saved": False, "tone": "bad",
                    "message": "Close Vanguard Dear Days 2 first: it rewrites the deck library while it runs."}

        slot = dl.save_slot()
        lib_path = dl.library_path_for(slot)
        dl.SLOT = slot
        dl.LIBRARY = lib_path
        if not lib_path.exists():
            return {**base, "ok": False, "saved": False, "tone": "bad",
                    "message": "No deck library yet: start the game with the mod loader once first."}

        lib = dl.Library(lib_path)
        record = dl.deck_record(built, accessories=chosen_acc)
        same = lib.find_same(record)
        if same is not None and not force and not replace:
            return {**base, "ok": False, "saved": False, "tone": "warn",
                    "message": f"Deck \"{built['title']}\" ({built['code']}) is already in your library."}

        named = dl.named_deck(lib, built)
        if replace:
            if named is None:
                return {**base, "ok": False, "saved": False, "tone": "bad",
                        "message": f"No deck named \"{built['title']}\" to replace — disable Replace to add it as new."}
            backup = dl.replace_deck(named, record)
            return {**base, "ok": True, "saved": True, "tone": "good", "backup": str(backup),
                    "message": f"Replaced \"{built['title']}\" with {built['code']}."}

        if named is not None and not force:
            return {**base, "ok": False, "saved": False, "tone": "warn",
                    "message": f"You already have a deck named \"{built['title']}\". Enable Replace to update it, or Add even with problems to keep both."}

        lib.append(record)
        backup = lib.save()
        return {**base, "ok": True, "saved": True, "tone": "good", "backup": str(backup),
                "message": f"Added \"{built['title']}\" ({built['code']}) to your deck library."}

    def commit_by_token(self, token: str, name_override: str | None, force: bool, replace: bool,
                        accessories: dict | None = None, auto_accessories: bool = True) -> dict:
        with self._lock:
            raw = self.tokens.get(token)
        if raw is None:
            raise dl.DeckImportError("Preview expired. Please fetch the deck again.")
        return self.commit_raw(raw, name_override, force, replace, preview_only=False,
                               accessories=accessories, auto_accessories=auto_accessories)

    def start_import_job(self, text: str, site_override: str, name_override: str | None,
                         force: bool, replace: bool, preview_only: bool,
                         auto_accessories: bool = True) -> dict:
        raw_input = (text or "").strip()
        kind, value = classify(raw_input)
        if kind is None:
            clip = clipboard_get()
            kind, value = classify(clip)
        if kind is None:
            raise dl.DeckImportError("Enter a Decklog code (e.g. 50Y33), a Decklog link, an official deck recipe link, or paste Decklog JSON.")

        if not preview_only and dl.game_running():
            raise dl.DeckImportError("Close Vanguard Dear Days 2 first: it rewrites the deck library while it runs.")

        job_id = uuid.uuid4().hex[:12]
        job = {
            "job_id": job_id,
            "state": "running",
            "phase": "starting",
            "tone": "busy",
            "message": "Starting import…",
            "results": [],
            "cancelled": False,
        }
        with self._lock:
            self.jobs[job_id] = job

        threading.Thread(
            target=self._run_job,
            args=(job_id, kind, value, site_override, name_override, force, replace, preview_only, auto_accessories),
            daemon=True,
            name=f"ImportJob-{job_id}",
        ).start()
        return {"job_id": job_id}

    def _update_job(self, job_id: str, **fields) -> None:
        with self._lock:
            if job_id in self.jobs:
                self.jobs[job_id].update(fields)

    def get_job(self, job_id: str) -> dict | None:
        with self._lock:
            job = self.jobs.get(job_id)
            return dict(job) if job else None

    def cancel_job(self, job_id: str) -> bool:
        with self._lock:
            job = self.jobs.get(job_id)
            if not job or job["state"] != "running":
                return False
            job["cancelled"] = True
            proc = self._procs.pop(job_id, None)
        if proc and proc.poll() is None:
            try:
                proc.kill()
            except OSError:
                pass
        self._update_job(job_id, state="cancelled", phase="cancelled", tone="warn", message="Import cancelled.")
        return True

    def stop_all(self) -> None:
        with self._lock:
            procs = list(self._procs.values())
            self._procs.clear()
        for proc in procs:
            if proc.poll() is None:
                try:
                    proc.kill()
                except OSError:
                    pass

    def _run_job(self, job_id: str, kind: str, value: object, site_override: str,
                 name_override: str | None, force: bool, replace: bool, preview_only: bool,
                 auto_accessories: bool = True) -> None:
        try:
            if kind == "deck":
                self._update_job(job_id, phase="checking", message="Checking cards against the game database…")
                res = self.commit_raw(value, name_override, force, replace, preview_only=preview_only,
                                      auto_accessories=auto_accessories)  # type: ignore[arg-type]
                self._update_job(job_id, state="done", phase="done", tone=res["tone"],
                                 message=res["message"], results=[res])
                return

            if kind == "official":
                uri = str(value)
                self._update_job(job_id, phase="fetching", message=f"Fetching official deck recipe ({uri})…")
                decks = dl.official_decks(uri)
                if not decks:
                    self._update_job(job_id, state="error", phase="error", tone="bad",
                                     message=f"Official recipe {uri} contains no decks.")
                    return
                results = []
                for idx, deck in enumerate(decks, 1):
                    if self.get_job(job_id).get("cancelled"):  # type: ignore[union-attr]
                        return
                    self._update_job(job_id, phase="checking",
                                     message=f"Checking deck {idx} of {len(decks)}…")
                    override = name_override if len(decks) == 1 else None
                    results.append(self.commit_raw(deck, override, force, replace, preview_only=preview_only,
                                                   auto_accessories=auto_accessories))
                if len(results) == 1:
                    r0 = results[0]
                    self._update_job(job_id, state="done", phase="done", tone=r0["tone"],
                                     message=r0["message"], results=results)
                else:
                    saved = sum(1 for r in results if r.get("saved"))
                    if preview_only:
                        msg = f"Loaded {len(results)} decks from {uri}. Select any deck below to inspect or add."
                        tone = "idle"
                    else:
                        msg = f"Processed {len(results)} decks from {uri}: {saved} added/updated."
                        tone = "good" if saved == len(results) else ("warn" if saved else "bad")
                    self._update_job(job_id, state="done", phase="done", tone=tone, message=msg, results=results)
                return

            # Decklog code fetch via decklog_fetch.py subprocess
            code, detected_site = value  # type: ignore[misc]
            site = detected_site if detected_site in ("en", "jp") else (site_override if site_override in ("en", "jp", "any") else "any")
            out = Path(tempfile.gettempdir()) / f"dd2_decklog_{code}_{os.getpid()}_{job_id[:6]}.json"
            remove_quietly(out)
            self._update_job(job_id, phase="fetching",
                             message=f"Opening Decklog for {code}… the small Decklog window closes automatically.")
            with open(LOG, "a", encoding="utf-8") as log:
                proc = subprocess.Popen(
                    [sys.executable, "-E", str(FETCH), code, site, str(out)],
                    stdout=log,
                    stderr=log,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
            with self._lock:
                self._procs[job_id] = proc

            deadline = time.time() + WAIT_SECONDS
            deck = None
            try:
                while time.time() < deadline:
                    job_snap = self.get_job(job_id)
                    if not job_snap or job_snap.get("cancelled"):
                        return
                    if out.exists():
                        try:
                            deck = json.loads(out.read_text(encoding="utf-8"))
                            break
                        except (OSError, ValueError):
                            deck = None
                    if proc.poll() is not None and not out.exists():
                        self._update_job(
                            job_id, state="error", phase="error", tone="bad",
                            message=f"The Decklog window closed without returning a deck. Check {LOG.name} if pywebview failed.",
                        )
                        return
                    time.sleep(0.25)
                else:
                    if proc.poll() is None:
                        proc.kill()
                    self._update_job(job_id, state="error", phase="error", tone="bad",
                                     message=f"Decklog timed out after {WAIT_SECONDS}s for {code}.")
                    return
            finally:
                with self._lock:
                    self._procs.pop(job_id, None)
                remove_quietly(out)

            if not isinstance(deck, dict) or deck.get("_dd2") == "error":
                msg = str((deck or {}).get("message") or f"No Decklog deck found for {code}.")
                self._update_job(job_id, state="error", phase="error", tone="bad", message=f"Decklog: {msg}")
                return

            self._update_job(job_id, phase="checking",
                             message=f"Checking cards for {code} (looking up any missing triggers on DingDongDB)…")
            res = self.commit_raw(deck, name_override, force, replace, preview_only=preview_only,
                                  auto_accessories=auto_accessories)
            self._update_job(job_id, state="done", phase="done", tone=res["tone"],
                             message=res["message"], results=[res])
        except Exception as e:  # noqa: BLE001
            with open(LOG, "a", encoding="utf-8") as f:
                f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + traceback.format_exc())
            self._update_job(job_id, state="error", phase="error", tone="bad", message=str(e))


# ---- local HTTP server ------------------------------------------------------------------------

def make_server(state: AppState, port: int = 0) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):  # noqa: ARG002
            return  # keep logs clean

        def _send_json(self, data: object, status: int = 200) -> None:
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _read_json(self) -> dict:
            length = int(self.headers.get("Content-Length") or 0)
            if not length:
                return {}
            raw = self.rfile.read(length).decode("utf-8", "replace")
            return json.loads(raw) if raw.strip() else {}

        def _serve_file(self, rel_path: str) -> None:
            rel = "index.html" if rel_path in ("", "/") else rel_path.lstrip("/")
            target = (UI_DIR / rel).resolve()
            if not str(target).startswith(str(UI_DIR.resolve())) or not target.is_file():
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            mime, _ = mimetypes.guess_type(str(target))
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", f"{mime or 'application/octet-stream'}; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            try:
                if path == "/api/status":
                    self._send_json(state.status_payload())
                elif path == "/api/accessories":
                    self._send_json(state.require_catalog().to_dict())
                elif path == "/api/clipboard":
                    text = clipboard_get()
                    kind, val = classify(text)
                    display = ""
                    site = "any"
                    if kind == "official":
                        display = "https://" + str(val)
                    elif kind == "code":
                        code, site = val  # type: ignore[misc]
                        display = code if site == "any" else deck_url(code, site)
                    elif kind == "deck":
                        display = text
                    self._send_json({"text": text, "kind": kind, "display": display, "site": site})
                elif path == "/api/library":
                    self._send_json({"decks": state.list_library()})
                elif path.startswith("/api/library/"):
                    deck_id = int(path.rsplit("/", 1)[-1])
                    self._send_json({"deck": state.inspect_library_deck(deck_id)})
                elif path.startswith("/api/job/"):
                    job_id = path.rsplit("/", 1)[-1]
                    job = state.get_job(job_id)
                    if job is None:
                        self._send_json({"error": "Job not found"}, 404)
                    else:
                        self._send_json(job)
                else:
                    self._serve_file(path)
            except Exception as e:  # noqa: BLE001
                self._send_json({"error": str(e)}, 400)

        def do_POST(self) -> None:
            path = urlparse(self.path).path
            try:
                body = self._read_json()
                if path == "/api/copy":
                    ok = clipboard_set(str(body.get("text", "")))
                    self._send_json({"ok": ok})
                elif path == "/api/import":
                    res = state.start_import_job(
                        text=str(body.get("input", "")),
                        site_override=str(body.get("site", "any")),
                        name_override=body.get("name"),
                        force=bool(body.get("force", False)),
                        replace=bool(body.get("replace", False)),
                        preview_only=bool(body.get("preview_only", False)),
                        auto_accessories=bool(body.get("auto_accessories", True)),
                    )
                    self._send_json(res)
                elif path == "/api/commit":
                    res = state.commit_by_token(
                        token=str(body.get("token", "")),
                        name_override=body.get("name"),
                        force=bool(body.get("force", False)),
                        replace=bool(body.get("replace", False)),
                        accessories=body.get("accessories"),
                        auto_accessories=bool(body.get("auto_accessories", True)),
                    )
                    self._send_json(res)
                elif path == "/api/accessories/recommend":
                    if body.get("deck_id") is not None:
                        self._send_json(state.recommend_for_library(int(body["deck_id"])))
                    else:
                        self._send_json(state.recommend_for_token(str(body.get("token", "")), body.get("name")))
                elif path.startswith("/api/library/") and path.endswith("/accessories"):
                    deck_id = int(path.split("/")[3])
                    self._send_json(state.update_library_accessories(deck_id, body.get("accessories") or {}))
                elif path.startswith("/api/job/") and path.endswith("/cancel"):
                    job_id = path.split("/")[3]
                    self._send_json({"ok": state.cancel_job(job_id)})
                elif path.startswith("/api/library/") and path.endswith("/delete"):
                    deck_id = int(path.split("/")[3])
                    self._send_json(state.delete_library_deck(deck_id))
                elif path.startswith("/api/library/") and path.endswith("/rename"):
                    deck_id = int(path.split("/")[3])
                    self._send_json(state.rename_library_deck(deck_id, str(body.get("name", ""))))
                else:
                    self._send_json({"error": "Not found"}, 404)
            except Exception as e:  # noqa: BLE001
                self._send_json({"error": str(e)}, 400)

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.daemon_threads = True
    return server


def main() -> None:
    log = open(LOG, "a", encoding="utf-8", buffering=1)
    faulthandler.enable(log)
    sys.stderr = log

    state = AppState()
    server = make_server(state, port=0)
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/"
    threading.Thread(target=server.serve_forever, daemon=True, name="HTTPServer").start()

    if "--serve-only" in sys.argv:
        print(url, flush=True)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        finally:
            state.stop_all()
            server.shutdown()
        return

    import webview

    window = webview.create_window(
        "DD2 Deck Import",
        url,
        width=1180,
        height=820,
        min_size=(880, 620),
        background_color="#0b0e16",
    )

    def on_closed():
        state.stop_all()
        server.shutdown()

    window.events.closed += on_closed
    webview.start(gui="edgechromium")


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + traceback.format_exc())
        raise
