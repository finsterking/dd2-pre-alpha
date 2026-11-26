"""Visual check (2026-11-09, user: "do all 4"): what a player SEES of a mod card, checked without the game.
1. Faces: every card of the mod has its face textures (EN + JP, 256 + 512) in the mod's assets.lpkg
   (a rebuild after patch_mod_faces drops patched faces; a missing entry shows the game's blank card).
2. Text: every markup token ({...}) of the mod's printed texts is one retail texts use or one of our icon codes; brackets
   balance; no raw source markup ([Power], [Critical] left from DingDongDB; <<clan>> is retail form) - these show as raw text in game.

    python -E -X utf8 -m vgsim visual [--mod MOD ...]       (default: every built mod in <game>/mods)
"""
import json
import re
import sys
from pathlib import Path

from . import carddb as cdb

TOKEN = re.compile(r"\{[^{}]*\}")
# tags the loader turns into icons (modloader/native/card_text_markup.h icon()); others print as written
LOADER = re.compile(r"\{(?:AUTO|CONT|ACT|VC|RC|GC|COST|REST|1/TURN|STAND|POWER|CRIT|SHIELD|(?:CB|SB|CC|SC|EB|EC|GB|i|LB):\d+)\}")
# a counted cost left as words inside a cost box ("[Counter-Blast 1-card with ...]", "[{CB:1} & Soul-Blast 1]"): no icon in game
COST_WORDS = re.compile(r"\[[^\[\]]*?(?:Counter|Soul)-(?:Blast|Charge) \d[^\[\]]*\]")
RAW = re.compile(r"\[(?:Power|Critical|Shield|Stand|Rest|Counter-?Blast|Soul-?Blast)\]|\(\s*\)", re.I)


def retail_tokens(db):
    toks = set()
    for c in db["cards"].values():
        if not c.mod and c.text:
            toks.update(TOKEN.findall(c.text))
    return toks


def icon_tokens():
    """Our own card-text badge codes ({i:N}, modding/icons/icons.json) count as known."""
    out = set()
    for p in cdb.GAME.glob("**/icons/icons.json"):
        try:
            for k in json.loads(p.read_text(encoding="utf-8")):
                out.add("{i:%s}" % k if str(k).isdigit() else "{%s}" % k)
        except Exception:                                          # noqa: BLE001
            pass
    out.update("{i:%d}" % n for n in range(44, 70))
    return out


def text_findings(cards, known):
    out = []
    for c in cards:
        for lang in ("en", "jp"):
            t = (c.get("text") or {}).get(lang) or {}
            for i, para in enumerate(t.get("abilities") or []):
                for tok in sorted(t for t in set(TOKEN.findall(para)) - known if not LOADER.fullmatch(t)
                                  and not all("{%s}" % x in known for x in t[1:-1].split("/"))):
                    out.append((c["card_number"], lang, i, f"unknown markup {tok}"))
                if para.count("[") != para.count("]"):
                    out.append((c["card_number"], lang, i, "unbalanced [ ]"))
                if para.count("{") != para.count("}"):
                    out.append((c["card_number"], lang, i, "unbalanced { }"))
                for m in RAW.findall(para) if lang == "en" else []:
                    out.append((c["card_number"], lang, i, f"raw source markup {m!r}"))
                for m in COST_WORDS.findall(para) if lang == "en" else []:   # 2026-11-11 user: Brutus's CB1 had no icon
                    out.append((c["card_number"], lang, i, f"cost written out {m[:50]!r} (no {{CB:N}} / {{SB:N}} icon)"))
    return out


def face_findings(mod_dir, cards):
    sys.path.insert(0, str(cdb.WORK / "tools" / "donor_modtool"))
    import lpkg
    idx = mod_dir / "assets.lpkg"
    if not idx.exists():
        return [(None, "-", 0, "no assets.lpkg")]
    arc = lpkg.Archive(str(mod_dir), str(idx))
    out = []
    for c in cards:
        code = c["card_number"]
        setc, num = code.split("/", 1)
        stem = f"{setc}_{num}"
        want = [f"ui/card/{setc}/512/{stem}.tpc", f"ui/card/{setc}/256/{stem}.tpc",
                f"language/en/ui/card/{setc}/512/{stem}.tpc"]   # no illustration check: 2140 retail faces have none either
        miss = [w for w in want if not arc.by_path(w)]
        if miss:
            out.append((code, "-", 0, "missing " + ", ".join(miss)))
    return out


# ---- 3. the right face (2026-11-09, user: "fill in the gaps"): the EN 512 face inside the package against the art file its
# spec names (or the user's face patch list, output/faces/new_faces_*/*.json). A face built from another card's art, a stand-in that
# survived a rebuild, or a patch lost by a rebuild shows up as a big picture difference.
FACE_LIMIT = 0.06          # mean grey difference (0..1) of a 24x36 thumbnail: right art <= 0.01, wrong art >= 0.13 (BT16, 2026-11-09)


def _thumb(img):
    from PIL import Image
    if img.mode == "RGBA":                       # faces sit in the top-left of a square texture, the rest transparent
        box = img.getchannel("A").point(lambda v: 255 if v > 16 else 0).getbbox()
        if box:
            img = img.crop(box)
    return img.convert("L").resize((24, 36), Image.BILINEAR)


def _diff(a, b):
    pa, pb = list(_thumb(a).getdata()), list(_thumb(b).getdata())
    return sum(abs(x - y) for x, y in zip(pa, pb)) / (255.0 * len(pa))


def spec_art(mod):
    """code -> art png of the mod's set specs, then the user's face patches on top."""
    import re as _re
    out = {}
    for bm in (cdb.WORK / "sets").glob("*/_data/build_mods.py"):
        m = _re.search(r'^MOD_ID\s*=\s*"([^"]+)"', bm.read_text(encoding="utf-8"), _re.M)
        if not m or m.group(1) != mod:
            continue
        for sp in bm.parents[1].glob("cards/*/*.json"):
            try:
                spec = json.loads(sp.read_text(encoding="utf-8"))
            except Exception:                                      # noqa: BLE001
                continue
            if spec.get("code") and spec.get("art"):
                out[spec["code"]] = (sp.parent / spec["art"]).resolve()
    for fj in sorted((cdb.WORK / "output" / "faces").glob("new_faces_*/*.json")):
        for code, f in json.loads(fj.read_text(encoding="utf-8")).items():
            if code in out and f.get("en"):
                out[code] = (fj.parent / f["en"]).resolve()
    return out


def update_stamp(path):
    """(2026-11-21, user: "no images with UPDATED across them") an errata stamp from an official card-list image: a red
    rectangle outline (two long straight red lines with red sides) and red text inside, in the middle band of the face.
    Returns a short reason or None. shortcut: red / outline only (no OCR); a red straight-edged frame drawn in the art
    would also match: read the face before acting."""
    import numpy as np
    from PIL import Image
    try:
        img = Image.open(path).convert("RGB")
    except Exception:                                          # noqa: BLE001
        return None
    img = img.resize((350, int(350 * img.height / max(1, img.width))))
    a = np.asarray(img).astype(int)
    h, w = a.shape[:2]
    if not 1.3 <= h / w <= 1.6:                                # card faces only (fighter art, icons, sheets are not)
        return None
    red = (a[..., 0] > 170) & (a[..., 1] < 90) & (a[..., 2] < 90) & (a[..., 0] - a[..., 1] > 100)
    y0, y1 = int(h * 0.25), int(h * 0.78)
    band = red[y0:y1]

    def longest(row):
        best = cur = 0
        for v in row:
            cur = cur + 1 if v else 0
            best = max(best, cur)
        return best
    sums = band.sum(axis=1)
    long_rows = [y for y in range(band.shape[0]) if sums[y] >= 0.5 * w and longest(band[y]) >= 0.5 * w]
    if not long_rows:
        return None
    top, bot = long_rows[0], long_rows[-1]
    if bot - top < 0.06 * h:
        return None
    cols = band[top:bot + 1].sum(axis=0)
    sides = [x for x in range(w) if cols[x] >= 0.8 * (bot - top + 1)]      # straight red verticals joining the lines
    if len(sides) < 2 or max(sides) - min(sides) < 0.5 * w:
        return None
    inner = band[top + 3:bot - 2, min(sides) + 3:max(sides) - 2]
    fill = float(inner.mean()) if inner.size else 0.0
    if not 0.04 <= fill <= 0.6:                                # red text inside a hollow box (not a solid red area)
        return None
    return f"UPDATED-style stamp: red box {min(sides)}-{max(sides)} x {top + y0}-{bot + y0} of {w}x{h}, red text {fill:.0%}"


def stamp_findings(mod):
    """[(code, lang, 0, why)] for faces of the mod's set specs (art = en, art_jp = jp) that carry an errata stamp"""
    import re as _re
    out = []
    for bm in (cdb.WORK / "sets").glob("*/_data/build_mods.py"):
        m = _re.search(r'^MOD_ID\s*=\s*"([^"]+)"', bm.read_text(encoding="utf-8"), _re.M)
        if not m or m.group(1) != mod:
            continue
        for sp in sorted(bm.parents[1].glob("cards/*/*.json")):
            try:
                spec = json.loads(sp.read_text(encoding="utf-8"))
            except Exception:                                  # noqa: BLE001
                continue
            for key, lang in (("art", "en"), ("art_jp", "jp")):
                if spec.get(key):
                    why = update_stamp((sp.parent / spec[key]).resolve())
                    if why:
                        out.append((spec.get("code", sp.stem), lang, 0, why))
    return out


def face_match(mod_dir, cards):
    from PIL import Image
    sys.path.insert(0, str(cdb.WORK / "tools" / "donor_modtool"))
    import lpkg
    from modtool import decode
    arts = spec_art(mod_dir.name)
    if not arts:
        return [], []
    arc = lpkg.Archive(str(mod_dir), str(mod_dir / "assets.lpkg"))
    arc.pack_path = lambda n: str(mod_dir / f"assets.lpkg.{n}")     # mod packages name their data files assets.lpkg.N
    out, scores = [], []
    for c in cards:
        code = c["card_number"]
        art = arts.get(code)
        if not art or not art.exists():
            continue
        setc, num = code.split("/", 1)
        e = arc.by_path(f"language/en/ui/card/{setc}/512/{setc}_{num}.tpc") or arc.by_path(f"ui/card/{setc}/512/{setc}_{num}.tpc")
        if not e:
            continue
        try:
            d = _diff(decode(arc.read(e)), Image.open(art))
        except Exception as ex:                                    # noqa: BLE001
            out.append((code, "-", 0, f"face not readable ({ex})"))
            continue
        scores.append(d)
        if d > FACE_LIMIT:
            out.append((code, "en", 0, f"face differs from {art.name} ({d:.2f})"))
    return out, scores


def main(args):
    db = cdb.load_db()
    known = retail_tokens(db) | icon_tokens()
    mods = args.mod or sorted(d.name for d in cdb.mod_dirs() if (d / "data" / "cards.json").exists())
    total = 0
    for mod in mods:
        mdir = cdb.mod_dir(mod)
        cards = json.loads((mdir / "data" / "cards.json").read_text(encoding="utf-8-sig"))
        fm, scores = face_match(mdir, cards)
        found = text_findings(cards, known) + face_findings(mdir, cards) + fm + stamp_findings(mod)
        total += len(found)
        top = f", face match worst {max(scores):.2f} over {len(scores)}" if scores else ""
        print(f"{mod}: {len(cards)} cards, {len(found)} visual findings{top}")
        for code, lang, i, why in found[:25]:
            print(f"  VISUAL {code} {lang} #{i}: {why}")
        if len(found) > 25:
            print(f"  ... {len(found) - 25} more")
    return 0                     # findings are leads (run_set diffs them), not a failed build
