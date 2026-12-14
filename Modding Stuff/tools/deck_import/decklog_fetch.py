"""Read one Decklog deck in a small window (Edge WebView2 via pywebview) and save it as JSON.

Usage: python -E decklog_fetch.py CODE SITE OUT.json      (SITE: en, jp or any = English, then Japanese)

Decklog's server answers only its own pages, so this opens the deck's real page in a visible window, asks
for the deck from inside that page exactly as the page itself does (POST /system/app/api/view/CODE), writes
the answer to OUT.json and closes. OUT.json is the Decklog deck with "_dd2": "deck", or
{"_dd2": "error", "deck_id": CODE, "message": ...}. Run by dd2_deck_import.pyw; needs pywebview (user site,
hence -E rather than -I).
"""

from __future__ import annotations

import json
import os
import re
import sys
import threading
import time

import webview

HOSTS = {
    "en": ["decklog-en.bushiroad.com"],
    "jp": ["decklog.bushiroad.com"],
    "any": ["decklog-en.bushiroad.com", "decklog.bushiroad.com"],
}
PAGE_TIMEOUT = 45
FETCH_TIMEOUT = 30

ASK_TEMPLATE = """
window.__dd2 = null;
fetch('/system/app/api/view/' + {code_json}, {{
  method: 'POST',
  headers: {{'Content-Type': 'application/json;charset=UTF-8'}},
  body: '{{}}'
}})
  .then(r => r.json())
  .then(d => {{ window.__dd2 = JSON.stringify(d); }})
  .catch(e => {{ window.__dd2 = JSON.stringify({{_error: String(e)}}); }});
true;
"""


def write_atomic(out: str, payload: dict) -> None:
    part = out + ".part"
    with open(part, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)
    os.replace(part, out)


def main() -> int:
    if len(sys.argv) < 4:
        sys.stderr.write("Usage: python -E decklog_fetch.py CODE SITE OUT.json\n")
        return 2
    code, site, out = sys.argv[1].strip().upper(), sys.argv[2].strip().lower(), sys.argv[3]
    if not re.fullmatch(r"[A-Z0-9]{3,12}", code):
        write_atomic(out, {"_dd2": "error", "deck_id": code, "message": f"Invalid Decklog code: {code}"})
        return 1

    result: dict = {"_dd2": "error", "deck_id": code, "message": f"No Decklog deck with code {code}"}
    loaded = threading.Event()
    hosts = HOSTS.get(site, HOSTS["any"])
    window = webview.create_window(
        f"Decklog {code} — DD2 Deck Import",
        f"https://{hosts[0]}/view/{code}",
        width=920,
        height=660,
        background_color="#0b0e16",
    )
    window.events.loaded += lambda: loaded.set()

    def work():
        nonlocal result
        try:
            ask_js = ASK_TEMPLATE.format(code_json=json.dumps(code))
            for i, host in enumerate(hosts):
                if i:
                    loaded.clear()
                    window.load_url(f"https://{host}/view/{code}")
                if not loaded.wait(PAGE_TIMEOUT):
                    result["message"] = f"Decklog did not load ({host})"
                    continue
                window.evaluate_js(ask_js)
                answer, deadline = None, time.time() + FETCH_TIMEOUT
                while answer is None and time.time() < deadline:
                    time.sleep(0.2)
                    answer = window.evaluate_js("window.__dd2")
                if not answer:
                    result["message"] = f"Decklog did not answer ({host})"
                    continue
                deck = json.loads(answer)
                if isinstance(deck, dict) and deck.get("_error"):
                    result["message"] = f"Decklog request failed ({host}): {deck['_error']}"
                    continue
                if isinstance(deck, dict) and deck.get("deck_id"):
                    if str(deck.get("game_title_id")) != "1":
                        result["message"] = f"Deck {code} is not a Cardfight!! Vanguard deck"
                        break
                    deck["_dd2"] = "deck"
                    deck["_source"] = f"https://{host}"
                    deck["deck_id"] = code
                    result = deck
                    break
        except Exception as e:  # noqa: BLE001 - reported to the program, which shows it
            result = {"_dd2": "error", "deck_id": code, "message": f"{type(e).__name__}: {e}"}
        finally:
            write_atomic(out, result)
            try:
                window.destroy()
            except Exception:  # noqa: BLE001
                pass

    # a kept profile (cookies, cache): later imports load faster, no temp profile left to delete
    profile = os.path.join(os.environ.get("LOCALAPPDATA", os.path.dirname(out)), "DD2DeckImport", "webview")
    os.makedirs(profile, exist_ok=True)
    webview.start(work, gui="edgechromium", private_mode=False, storage_path=profile)
    return 0 if result.get("_dd2") == "deck" else 1


if __name__ == "__main__":
    sys.exit(main())
