"""Shop / deck builder texts of our packs and trial decks in the game's own style (mods/shared/data/shop_texts.json): names
and descriptions of supply_list.mbb (root = jp, language/en = en). build_presets.py applies them to every preset it builds,
so an add_pack.py / add_deck.py run (which writes its own text) cannot bring the old style back; run this file to fix the
shared files themselves too. Every other text of ours loses " (fan-made)" / "（ファンメイド）" and plain newlines become the
game's line break U+E001.

python -E -X utf8 shop_texts.py            (rewrites mods/shared/resources supply_list.mbb, en + jp)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "donor_modtool")]
import tbb  # noqa: E402

TEXTS = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "data" / "shop_texts.json"
FILES = {"jp": "table/common/supply/supply_list.mbb", "en": "language/en/table/common/supply/supply_list.mbb"}
FAN_MADE = (" (fan-made)", "(fan-made)", "（ファンメイド）")
BREAK = ""


def clean(text):
    for s in FAN_MADE:
        text = text.replace(s, "")
    return text.replace("\r\n", BREAK).replace("\n", BREAK)


def apply(data: bytes, lang: str) -> bytes:
    t = tbb.Tbb(data)
    spec = json.loads(TEXTS.read_text(encoding="utf-8"))
    for s in t.sections:                          # every text: no "(fan-made)", the game's line break
        if hasattr(s, "strings"):
            s.strings = [clean(x) if isinstance(x, str) else x for x in s.strings]
    for e in spec["texts"]:
        if lang in e:
            for key in e["keys"]:
                t.sections[e["section"]].set(key, e[lang])
    return t.build()


def main():
    root = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources"
    for lang, rel in FILES.items():
        p = root / rel
        old = p.read_bytes()
        new = apply(old, lang)
        if new != old:
            p.write_bytes(new)
        print(f"{rel}: {'rewritten' if new != old else 'already right'}")


if __name__ == "__main__":
    main()
