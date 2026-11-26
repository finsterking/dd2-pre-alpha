"""Every EB06 / EB09 card with its full printed text and current encoding, by clan (read this before encoding).

python -E -X utf8 dump_cards.py [clan ...]
"""
import json
import sys
from pathlib import Path

CARDS = Path(__file__).resolve().parent.parent / "cards"
for folder in sorted(p for p in CARDS.iterdir() if p.is_dir()):
    if sys.argv[1:] and folder.name not in sys.argv[1:]:
        continue
    print(f"\n######## {folder.name}")
    specs = [json.loads(p.read_text(encoding="utf-8")) for p in folder.glob("*.json")]
    for s in sorted(specs, key=lambda s: s["code"]):
        if s.get("_printing_of"):
            continue
        t = s["stats"]
        print(f"\n{s['code']} G{t['grade']} {s['name']} P{t['power']} S{t['shield']} rar{t['rarity']} skill{t['skill']} trig{t['trigger']} race{t['race']}"
              + (f" REPRINT {s['_reprint']}" if s.get("_reprint") else ""))
        for i, a in enumerate(s["abilities"]):
            how = "PLACEHOLDER" if a.get("_placeholder") else (a.get("_auto") or a.get("_preview") or a.get("from") or "?")
            print(f"  #{i} [{how}]\n     {a['text']}")
