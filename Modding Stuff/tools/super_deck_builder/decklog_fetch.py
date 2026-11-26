"""Read one Decklog deck in a small window (Edge WebView2 via pywebview) and save it as JSON.

Usage: python -E decklog_fetch.py CODE SITE OUT.json      (SITE: en, jp or any = English, then Japanese)

Decklog's server answers only its own pages, so this opens the deck's real page in a visible window, asks
for the deck from inside that page exactly as the page itself does (POST /system/app/api/view/CODE), writes
the answer to OUT.json and closes. OUT.json is the Decklog deck with "_dd2": "deck", or
{"_dd2": "error", "deck_id": CODE, "message": ...}. Run by super_deck_builder.pyw; needs pywebview (user site,
hence -E rather than -I).
"""

from __future__ import annotations

import json
import os
import sys
import threading
import time

import webview

HOSTS = {"en": ["decklog-en.bushiroad.com"], "jp": ["decklog.bushiroad.com"],
         "any": ["decklog-en.bushiroad.com", "decklog.bushiroad.com"]}
PAGE_TIMEOUT = 45
FETCH_TIMEOUT = 30

ASK = """
window.__dd2 = null;
fetch('/system/app/api/view/%s', {method: 'POST', headers: {'Content-Type': 'application/json;charset=UTF-8'}, body: '{}'})
  .then(r => r.json()).then(d => { window.__dd2 = JSON.stringify(d); })
  .catch(e => { window.__dd2 = JSON.stringify({_error: String(e)}); });
true;
"""


def main() -> int:
    code, site, out = sys.argv[1].upper(), sys.argv[2], sys.argv[3]
    result = {"_dd2": "error", "deck_id": code, "message": f"No Decklog deck with code {code}"}
    loaded = threading.Event()
    hosts = HOSTS.get(site, HOSTS["any"])
    window = webview.create_window(f"Decklog {code} - Dear Days 2 deck import", f"https://{hosts[0]}/view/{code}",
                                   width=900, height=650)
    window.events.loaded += lambda: loaded.set()

    def work():
        nonlocal result
        try:
            for i, host in enumerate(hosts):
                if i:
                    loaded.clear()
                    window.load_url(f"https://{host}/view/{code}")
                if not loaded.wait(PAGE_TIMEOUT):
                    result["message"] = f"Decklog did not load ({host})"
                    continue
                window.evaluate_js(ASK % code)
                answer, deadline = None, time.time() + FETCH_TIMEOUT
                while answer is None and time.time() < deadline:
                    time.sleep(0.25)
                    answer = window.evaluate_js("window.__dd2")
                if not answer:
                    result["message"] = f"Decklog did not answer ({host})"
                    continue
                deck = json.loads(answer)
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
            # write beside it, then rename: the program only ever sees a complete, closed file
            part = out + ".part"
            with open(part, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False)
            os.replace(part, out)
            window.destroy()

    # a kept profile (cookies, cache): later imports load faster, no temp profile left to delete
    profile = os.path.join(os.environ.get("LOCALAPPDATA", os.path.dirname(out)), "DD2DeckImport", "webview")
    os.makedirs(profile, exist_ok=True)
    webview.start(work, gui="edgechromium", private_mode=False, storage_path=profile)
    return 0 if result.get("_dd2") == "deck" else 1


if __name__ == "__main__":
    sys.exit(main())
