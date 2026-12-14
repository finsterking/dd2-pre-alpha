#!/usr/bin/env python
"""Card Image Fixer

Pulls the English and/or Japanese card pictures of whole sets from the
official sites (en.cf-vanguard.com, cf-vanguard.com), repairs the washed-out look and saves them, one
folder per set.

The site's files are CMYK print JPEGs; browsers show them washed out.
The repair is simply a proper CMYK -> RGB conversion with the colour
profile inside the file (what Photoshop does when it opens the file).
On top the person can add "lighting": a Soft Light copy of the picture
at any strength from 0 to 100 %.

Start it by double-clicking (window with set list, progress bar and a
before / after view).  For a quick test without the window:
    python card_image_fixer.pyw --cli EB06 --out EN_FOLDER --limit 3 --light 20
    add  --lang JP  or  --lang BOTH  and  --out-jp JP_FOLDER  for Japanese pictures
Settings (folders, language, lighting, format) are remembered in
card_image_fixer_settings.json next to this file.
"""
import hashlib
import io
import json
import os
import queue
import re
import struct
import sys
import threading
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
from PIL import Image, ImageCms

SITE = "https://en.cf-vanguard.com"
API = SITE + "/manage/en-api"
IMG_BASE = SITE + "/wordpress/wp-content/images/cardlist/"
JP_SITE = "https://cf-vanguard.com"
JP_API = JP_SITE + "/manage/card-list-user"
JP_IMG_BASE = JP_SITE + "/wordpress/wp-content/images/cardlist/"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CardImageFixer/1.0"

DEFAULT_OUT = r"B:\Cardfight Vanguard\Cardfight Sets FIxed"
DEFAULT_OUT_JP = r"B:\Cardfight Vanguard\Cardfight Vanguard Jap Faces"
SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "card_image_fixer_settings.json")
LANGUAGES = {"English": ["EN"], "Japanese": ["JP"], "English + Japanese": ["EN", "JP"]}
JPEG_QUALITY = 95
SYSTEM_CMYK = r"C:\Windows\System32\spool\drivers\color\JapanColor2001Coated.icc"
DOWNLOADS_AT_ONCE = 4


# --------------------------------------------------------------- the site

def http_get(url, tries=3, timeout=60):
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:            # network hiccup: wait, try again
            last = e
            time.sleep(1.5 * (attempt + 1))
    raise last


def load_settings():
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_settings(values):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(values, f, indent=1)
    except Exception:
        pass            # read-only folder: the program just forgets next time


JP_ALIAS = {"DZ-SD01~06": "DZ-TD01~06"}     # the six quick-start decks: same product, two codes


def set_code(product_name):
    m = re.match(r"\s*[\[\u3010]([^\]\u3011]+)[\]\u3011]", product_name or "")
    if not m:
        return ""
    code = m.group(1).strip().upper().replace("\uff5e", "~")     # full-width tilde on the JP site
    for prefix in ("VGE-", "VG-"):
        if code.startswith(prefix):
            code = code[len(prefix):]
    return JP_ALIAS.get(code, code)


def in_wanted_era(code):
    """Break Ride era up to the end of G."""
    if code.startswith("G-"):
        return True
    if code in ("MT01", "FC02"):
        return True
    m = re.match(r"(BT|EB|TD)(\d+)$", code)
    if not m:
        return False
    first = {"BT": 10, "EB": 6, "TD": 8}[m.group(1)]
    return int(m.group(2)) >= first


# Era folders inside each picture root: <root>\<era>\<set code>\<picture>.jpg
ERA_NAMES = ["01 Original", "02 Break Ride", "03 G", "04 V", "05 D", "06 DZ", "99 Other"]


def era_of(code):
    """Era folder for a set code, from its prefix.  Unprefixed sets split at
    the Break Ride start (BT10 / EB06 / TD08), the same line in_wanted_era uses."""
    m = re.match(r"(DZ|D|V|G)-", code)
    if m:
        return {"DZ": "06 DZ", "D": "05 D", "V": "04 V", "G": "03 G"}[m.group(1)]
    if code in ("MT01", "FC02"):
        return "02 Break Ride"
    m = re.match(r"(BT|EB|TD)(\d+)$", code)
    if not m:
        return "99 Other"
    first = {"BT": 10, "EB": 6, "TD": 8}[m.group(1)]
    return "02 Break Ride" if int(m.group(2)) >= first else "01 Original"


def fetch_jp_products():
    """Set code -> product on the Japanese site.  Its ids are not the English ones,
    and it has sets the English site never listed (Monster Strike and the other colabs)."""
    try:
        data = json.loads(http_get(JP_API + "/products"))
    except Exception:
        return {}
    out = {}
    for p in data.get("items", []):
        code = set_code(p.get("name"))
        if code:
            out.setdefault(code, p)
    return out


def fetch_sets():
    jp = fetch_jp_products()
    data = json.loads(http_get(API + "/products"))
    sets, on_en_site = [], set()
    for p in data.get("items", []):
        code = set_code(p.get("name"))
        if not code:
            continue
        on_en_site.add(code)
        name = re.sub(r"^\s*\[[^\]]+\]\s*", "", p["name"]).strip()
        sets.append({
            "id": str(p["id"]), "en": True, "jp_id": str(jp[code]["id"]) if code in jp else None,
            "code": code, "name": name, "date": p.get("release_date") or "",
            "era": in_wanted_era(code),
        })
    for code, p in jp.items():                  # Japanese-only sets
        if code in on_en_site:
            continue
        name = re.sub(r"^\s*[\[【][^\]】]+[\]】]\s*", "", p["name"]).strip()
        sets.append({
            "id": "JP-" + str(p["id"]), "en": False, "jp_id": str(p["id"]),
            "code": code, "name": name, "date": p.get("release_date") or "",
            "era": in_wanted_era(code),
        })
    sets.sort(key=lambda s: (s["date"], s["code"]))
    return sets


def fetch_cards(set_id, lang="EN"):
    cards, page = [], 1
    api = API + "/cards" if lang == "EN" else JP_API + "/list"
    while True:
        url = "%s?expansion=%s&page=%d&per_page=60" % (api, set_id, page)
        data = json.loads(http_get(url))
        items = data.get("items") or []
        cards.extend(items)
        if not items or len(cards) >= int(data.get("total") or 0):
            return cards
        page += 1


def picture_url(picture, lang="EN"):
    if re.match(r"(https?:)?//", picture):
        return picture if picture.startswith("http") else "https:" + picture
    if picture.startswith("/"):
        return (SITE if lang == "EN" else JP_SITE) + picture
    base = IMG_BASE if lang == "EN" else JP_IMG_BASE
    return base + "/".join(urllib.parse.quote(p) for p in picture.split("/"))


def safe_name(text):
    return re.sub(r'[<>:"/\\|?*]+', "_", text).strip(" .") or "_"


# ------------------------------------------------- colours like the browser
# The site's files are CMYK print JPEGs.  What you see in Chrome is: black
# ink folded into the three colour inks, then the print profile inside the
# file (table A2B0) -> Lab -> sRGB.  Done the same way here, so "before"
# is the picture as the browser shows it.

_profile_tables = {}
_XYZ_TO_SRGB = np.linalg.inv(np.array([
    [0.4360747, 0.3850649, 0.1430804],
    [0.2225045, 0.7168786, 0.0606169],
    [0.0139322, 0.0971045, 0.7141733]])).astype(np.float32)


def _curve(table, x):
    n = len(table)
    f = np.clip(x, 0, 1) * (n - 1)
    i = np.minimum(f.astype(np.int32), n - 2)
    t = f - i
    return table[i] * (1 - t) + table[i + 1] * t


def _read_profile(icc):
    """Input curves, colour grid (black ink = 0) and output curves."""
    key = hashlib.md5(icc).digest()
    if key in _profile_tables:
        return _profile_tables[key]
    count = struct.unpack(">I", icc[128:132])[0]
    tags = {icc[132 + 12 * i:136 + 12 * i]:
            struct.unpack(">II", icc[136 + 12 * i:144 + 12 * i]) for i in range(count)}
    off, size = tags[b"A2B0"]
    t = icc[off:off + size]
    kind, n_in, n_out, grid = t[:4], t[8], t[9], t[10]
    if n_in != 4 or n_out != 3:
        raise ValueError("not a CMYK table")
    if kind == b"mft2":
        n_e, m_e = struct.unpack(">HH", t[48:52])
        dtype, scale, width, pos = ">u2", 65535.0, 2, 52
    elif kind == b"mft1":
        n_e = m_e = 256
        dtype, scale, width, pos = "u1", 255.0, 1, 48
    else:
        raise ValueError("unknown table type %r" % kind)
    inp = np.frombuffer(t, dtype, 4 * n_e, pos).reshape(4, n_e) / scale
    pos += 4 * n_e * width
    clut = np.frombuffer(t, dtype, grid ** 4 * 3, pos).reshape(grid, grid, grid, grid, 3) / scale
    pos += grid ** 4 * 3 * width
    out = np.frombuffer(t, dtype, 3 * m_e, pos).reshape(3, m_e) / scale
    # black ink is always 0 after folding: cut the 4-D grid down to 3-D once
    k = float(_curve(inp[3], np.array([0.0]))[0]) * (grid - 1)
    k0 = min(int(k), grid - 2)
    kt = k - k0
    clut3 = clut[:, :, :, k0] * (1 - kt) + clut[:, :, :, k0 + 1] * kt
    tables = (inp[:3].astype(np.float32), clut3.astype(np.float32), out.astype(np.float32))
    _profile_tables[key] = tables
    return tables


def _cmyk_to_rgb(im):
    inverted = 255 - np.asarray(im, dtype=np.int32)
    folded = (inverted[..., :3] * inverted[..., 3:4]) // 255   # black into C, M, Y
    icc = im.info.get("icc_profile")
    if not icc:
        return folded.astype(np.uint8)
    try:
        inp, clut, out = _read_profile(icc)
    except Exception:
        cmyk = np.concatenate([255 - folded, np.zeros_like(folded[..., :1])], 2)
        src = Image.fromarray(cmyk.astype(np.uint8), "CMYK")
        rgb = ImageCms.profileToProfile(src, ImageCms.ImageCmsProfile(io.BytesIO(icc)),
                                        ImageCms.createProfile("sRGB"), outputMode="RGB")
        return np.asarray(rgb)
    h, w, _ = folded.shape
    x = (1.0 - folded.reshape(-1, 3).astype(np.float32) / 255.0)
    grid = clut.shape[0]
    idx, frac = [], []
    for c in range(3):
        v = _curve(inp[c], x[:, c]) * (grid - 1)
        i = np.minimum(v.astype(np.int32), grid - 2)
        idx.append(i)
        frac.append(v - i)
    lab = np.zeros((len(x), 3), np.float32)
    for corner in range(8):
        weight = np.ones(len(x), np.float32)
        at = []
        for c in range(3):
            bit = (corner >> c) & 1
            at.append(idx[c] + bit)
            weight = weight * (frac[c] if bit else 1 - frac[c])
        lab += clut[at[0], at[1], at[2]] * weight[:, None]
    lab = np.stack([_curve(out[c], lab[:, c]) for c in range(3)], 1)
    fy = (lab[:, 0] * 100 + 16) / 116
    fx = fy + (lab[:, 1] * 255 - 128) / 500
    fz = fy - (lab[:, 2] * 255 - 128) / 200

    def cube(t):
        return np.where(t * t * t > 0.008856, t * t * t, (t - 16 / 116) / 7.787)

    xyz = np.stack([cube(fx) * 0.9642, cube(fy), cube(fz) * 0.8249], 1).astype(np.float32)
    lin = np.clip(xyz @ _XYZ_TO_SRGB.T, 0, 1)
    srgb = np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * np.power(lin, 1 / 2.4) - 0.055)
    return np.clip(np.round(srgb * 255), 0, 255).astype(np.uint8).reshape(h, w, 3)


def browser_rgb(data):
    """Picture bytes -> RGB pixels, the way the browser shows the file."""
    im = Image.open(io.BytesIO(data))
    im.load()
    if im.mode == "CMYK":
        return _cmyk_to_rgb(im)
    icc = im.info.get("icc_profile")
    if icc and im.mode == "RGB":
        try:
            im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)),
                                           ImageCms.createProfile("sRGB"), outputMode="RGB")
        except Exception:
            pass
    return np.asarray(im.convert("RGB"))


_local = threading.local()


def true_rgb(data):
    """Picture bytes -> RGB pixels with the real colours (the repair)."""
    im = Image.open(io.BytesIO(data))
    im.load()
    icc = im.info.get("icc_profile")
    if im.mode == "CMYK" and not icc and os.path.exists(SYSTEM_CMYK):
        with open(SYSTEM_CMYK, "rb") as f:        # no profile in the file: the usual one
            icc = f.read()
    if icc and im.mode in ("CMYK", "RGB"):
        try:
            cache = _local.__dict__.setdefault("transforms", {})   # one per download thread
            key = (im.mode, hashlib.md5(icc).digest())
            if key not in cache:
                # Photoshop's defaults: relative colorimetric + black point compensation
                cache[key] = ImageCms.buildTransform(
                    ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"),
                    im.mode, "RGB", renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC,
                    flags=ImageCms.Flags.BLACKPOINTCOMPENSATION)
            return np.asarray(ImageCms.applyTransform(im, cache[key]))
        except Exception:
            pass
    return np.asarray(im.convert("RGB"))


# ------------------------------------------------------------- the lighting

def soft_light_copy(rgb, opacity):
    """A copy of the picture laid on itself in Soft Light at the given opacity."""
    x = rgb.astype(np.float32) / 255.0
    blend = np.where(x <= 0.5,
                     2 * x * x + x * x * (1 - 2 * x),
                     2 * x * (1 - x) + np.sqrt(x) * (2 * x - 1))
    out = x + (blend - x) * opacity
    return np.clip(np.round(out * 255), 0, 255).astype(np.uint8)


def add_light(rgb, percent):
    return soft_light_copy(rgb, percent / 100.0) if percent > 0 else rgb


# ------------------------------------------------------------------ the job

def do_card(card, opts):
    """Download + fix one card.  Returns (state, downloaded bytes, after)."""
    out_dir = card["out_dir"]
    png = opts.get("format") == "PNG"
    target = os.path.join(out_dir, card["folder"], card["file"] + (".png" if png else ".jpg"))
    if opts.get("skip_done") and os.path.exists(target):
        return "skipped", None, None
    data = http_get(card["url"])
    after = add_light(true_rgb(data), opts.get("light", 0))
    os.makedirs(os.path.dirname(target), exist_ok=True)
    tmp = target + ".part"
    if png:
        Image.fromarray(after).save(tmp, "PNG", optimize=True)
    else:       # subsampling=0 keeps full colour detail, small card text stays sharp
        Image.fromarray(after).save(tmp, "JPEG", quality=JPEG_QUALITY, subsampling=0, optimize=True)
    os.replace(tmp, target)
    if opts.get("keep_originals"):
        orig = os.path.join(out_dir, "_originals", card["folder"],
                            os.path.basename(urllib.parse.urlparse(card["url"]).path))
        os.makedirs(os.path.dirname(orig), exist_ok=True)
        with open(orig, "wb") as f:
            f.write(data)
    return "done", data, after


def cards_of_set(s, lang="EN", out_dir=""):
    set_id = s["id"] if lang == "EN" else s.get("jp_id")
    if lang == "EN" and not s.get("en"):
        return []                                   # not on the English site
    if not set_id:
        return []                                   # this set was never printed in that language
    cards, seen = [], set()
    for c in fetch_cards(set_id, lang):
        pic = (c.get("picture") or "").strip()
        if not pic:
            continue
        file = safe_name(os.path.splitext(os.path.basename(pic))[0])     # no extension yet
        if lang == "JP":
            file = file.upper()
        if file in seen:
            continue
        seen.add(file)
        cards.append({"url": picture_url(pic, lang), "file": file,
                      "folder": os.path.join(era_of(s["code"]), safe_name(s["code"])),
                      "code": s["code"], "lang": lang, "out_dir": out_dir,
                      "label": "%s  %s" % (c.get("card_number") or "", c.get("card_name") or "")})
    return cards


def run_job(sets, out_dirs, opts, say, stop):
    """out_dirs = {"EN": folder, "JP": folder} (only the languages wanted).
    say(kind, ...) reports to the window; stop is a threading.Event."""
    for d in out_dirs.values():
        os.makedirs(d, exist_ok=True)
    all_cards, failed = [], []
    wanted = [(s, lang) for s in sets for lang in out_dirs]
    say("phase", "Reading the card lists of %d sets..." % len(wanted), len(wanted))
    with ThreadPoolExecutor(DOWNLOADS_AT_ONCE) as pool:
        jobs = {pool.submit(cards_of_set, s, lang, out_dirs[lang]): (s, lang) for s, lang in wanted}
        got = {}
        for n, job in enumerate(as_completed(jobs), 1):
            s, lang = jobs[job]
            try:
                got[(s["id"], lang)] = job.result()
            except Exception as e:
                got[(s["id"], lang)] = []
                failed.append("%s %s: card list not readable (%s)" % (s["code"], lang, e))
                say("log", "%s %s: card list not readable (%s)" % (s["code"], lang, e))
            say("step", n, "%s %s" % (s["code"], lang))
            if stop.is_set():
                break
    for s, lang in wanted:                          # keep the set order
        cards = got.get((s["id"], lang), [])
        if cards:
            say("log", "%s %s: %d cards" % (s["code"], lang, len(cards)))
        elif lang == "JP" and not s.get("jp_id"):
            say("log", "%s: no Japanese set found on the Japanese site, skipped" % s["code"])
        all_cards.extend(cards)
    if stop.is_set():
        say("end", 0, 0, failed, True)
        return

    say("phase", "Downloading and fixing %d cards (%s, lighting %d %%, %s)..."
        % (len(all_cards), "+".join(out_dirs), opts.get("light", 0), opts.get("format", "JPG")),
        len(all_cards))
    done = skipped = 0
    last_view = 0.0
    with ThreadPoolExecutor(DOWNLOADS_AT_ONCE) as pool:
        def guarded(card):
            if stop.is_set():
                return "stopped", None, None
            return do_card(card, opts)
        jobs = {pool.submit(guarded, c): c for c in all_cards}
        for n, job in enumerate(as_completed(jobs), 1):
            card = jobs[job]
            try:
                state, data, after = job.result()
            except Exception as e:
                state, data, after = "failed", None, None
                failed.append("%s %s %s  %s  (%s)" % (card["code"], card["lang"], card["file"], card["url"], e))
                say("log", "FAILED %s %s (%s)" % (card["code"], card["file"], e))
            done += state == "done"
            skipped += state == "skipped"
            say("step", n, "%s %s   %s" % (card["code"], card["lang"], card["label"]))
            if data is not None and time.time() - last_view > 0.4:
                last_view = time.time()
                say("view", browser_rgb(data), after, card["label"])
    if failed:
        with open(os.path.join(next(iter(out_dirs.values())), "_failed.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(failed) + "\n")
    say("log", "Finished: %d fixed, %d already there, %d failed." % (done, skipped, len(failed)))
    say("end", done, skipped, failed, stop.is_set())


# --------------------------------------------------------------- the window

def run_window(smoke_png=None):
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    from PIL import ImageTk

    ON, OFF = "\u2611", "\u2610"
    root = tk.Tk()
    root.title("Card Image Fixer - official card pictures")
    root.geometry("1320x900")
    root.minsize(1200, 840)
    try:
        ttk.Style().theme_use("vista")
    except tk.TclError:
        pass

    events = queue.Queue()
    stop = threading.Event()
    state = {"sets": [], "checked": set(), "busy": False, "total": 0, "t0": 0.0, "photos": []}
    saved = load_settings()

    def say(*msg):
        events.put(msg)

    # ---- top: where the pictures go (one folder per language, remembered)
    top = ttk.Frame(root, padding=(10, 10, 10, 4))
    top.pack(fill="x")
    top.columnconfigure(1, weight=1)
    out_var = tk.StringVar(value=saved.get("out_en") or DEFAULT_OUT)
    out_jp_var = tk.StringVar(value=saved.get("out_jp") or DEFAULT_OUT_JP)

    def folder_row(r, label, var):
        ttk.Label(top, text=label).grid(row=r, column=0, sticky="w", pady=2)
        ttk.Entry(top, textvariable=var).grid(row=r, column=1, sticky="ew", padx=6, pady=2)

        def browse():
            d = filedialog.askdirectory(title=label, initialdir=var.get() or None)
            if d:
                var.set(os.path.normpath(d))
        ttk.Button(top, text="Browse...", command=browse).grid(row=r, column=2, pady=2)
    folder_row(0, "English pictures into:", out_var)
    folder_row(1, "Japanese pictures into:", out_jp_var)

    body = ttk.Frame(root, padding=(10, 4))
    body.pack(fill="both", expand=True)

    # ---- left: the sets
    left = ttk.LabelFrame(body, text="Sets  (click the box to tick)", padding=6)
    cols = ("on", "code", "name", "date")
    tree = ttk.Treeview(left, columns=cols, show="headings", selectmode="browse")
    for col, text, width, anchor in (("on", "", 30, "center"), ("code", "Set", 80, "w"),
                                     ("name", "Name", 250, "w"), ("date", "Released", 85, "center")):
        tree.heading(col, text=text)
        tree.column(col, width=width, anchor=anchor, stretch=(col == "name"))
    bar = ttk.Scrollbar(left, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=bar.set)
    tree.grid(row=0, column=0, sticky="nsew")
    bar.grid(row=0, column=1, sticky="ns")
    left.rowconfigure(0, weight=1)
    left.columnconfigure(0, weight=1)

    row = ttk.Frame(left)
    row.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(6, 0))
    count_var = tk.StringVar(value="Loading the set list...")
    show_all = tk.BooleanVar(value=False)

    def by_id(sid):
        return next(s for s in state["sets"] if s["id"] == sid)

    def fill_tree():
        tree.delete(*tree.get_children())
        for s in state["sets"]:
            if s["era"] or show_all.get():
                tree.insert("", "end", iid=s["id"], values=(
                    ON if s["id"] in state["checked"] else OFF, s["code"], s["name"], s["date"]))
        count_var.set("%d sets ticked" % len(state["checked"]))

    def tick(which):
        shown = set(tree.get_children())
        if which == "all":
            state["checked"] |= shown
        else:
            state["checked"] -= shown
        fill_tree()

    ttk.Button(row, text="Tick all", command=lambda: tick("all")).pack(side="left")
    ttk.Button(row, text="Tick none", command=lambda: tick("none")).pack(side="left", padx=4)
    ttk.Checkbutton(row, text="Show every set on the site", variable=show_all,
                    command=fill_tree).pack(side="left", padx=8)
    ttk.Label(row, textvariable=count_var).pack(side="right")

    def on_click(event):
        if state["busy"] or tree.identify_region(event.x, event.y) != "cell":
            return
        sid = tree.identify_row(event.y)
        if sid and tree.identify_column(event.x) == "#1":
            state["checked"] ^= {sid}
            tree.set(sid, "on", ON if sid in state["checked"] else OFF)
            count_var.set("%d sets ticked" % len(state["checked"]))

    tree.bind("<Button-1>", on_click, add="+")

    # ---- right: before / after
    right = ttk.LabelFrame(body, text="Before / After", padding=8)
    right.pack(side="right", fill="y", padx=(10, 0))     # pictures get their room first
    left.pack(side="left", fill="both", expand=True)
    blank = Image.new("RGB", (350, 511), (60, 60, 64))
    views = []
    for i, title in enumerate(("Before  (as the browser shows it)", "After  (true colours + lighting)")):
        ttk.Label(right, text=title, font=("Segoe UI", 10, "bold")).grid(row=0, column=i, pady=(0, 4))
        lab = tk.Label(right, bd=1, relief="solid")
        lab.grid(row=1, column=i, padx=4)
        views.append(lab)
    card_var = tk.StringVar(value="Pick a set and press Preview, or press Start.")
    ttk.Label(right, textvariable=card_var, wraplength=700).grid(row=2, column=0, columnspan=2, pady=(8, 4))

    def show(before, after, label):
        state["photos"] = []
        for lab, pic in zip(views, (before, after)):
            im = pic if isinstance(pic, Image.Image) else Image.fromarray(pic)
            if im.size != (350, 511):
                im = im.copy()
                im.thumbnail((350, 511))
            photo = ImageTk.PhotoImage(im)
            state["photos"].append(photo)
            lab.configure(image=photo)
        card_var.set(label)
    show(blank, blank, card_var.get())

    # lighting: one strength for everything, the After picture follows the slider
    light_var = tk.IntVar(value=0)
    light_row = ttk.Frame(right)
    light_row.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(10, 0))
    ttk.Label(light_row, text="Lighting (Soft Light):", font=("Segoe UI", 10, "bold")).pack(side="left")
    light_text = ttk.Label(light_row, text="0 %", width=6, anchor="e")

    def on_light(value=None):
        light_var.set(int(round(float(light_scale.get()))))
        light_text.configure(text="%d %%" % light_var.get())
        last = state.get("last")           # (before, true colours, label) of the card on show
        if last and not state["busy"]:
            show(last[0], add_light(last[1], light_var.get()), last[2])
    light_scale = ttk.Scale(light_row, from_=0, to=100, orient="horizontal", command=on_light)
    light_scale.pack(side="left", fill="x", expand=True, padx=8)
    light_text.pack(side="left")
    ttk.Label(right, text="0 % = only the true colours.  Higher = more contrast and punch.",
              foreground="#555").grid(row=5, column=0, columnspan=2, pady=(2, 0))
    light_scale.set(saved.get("light", 0))
    on_light()

    def preview():
        sid = tree.focus() or next(iter(tree.get_children()), None)
        if not sid:
            return
        s = by_id(sid)
        langs = LANGUAGES[lang_var.get()]
        seen = state.setdefault("previewed", {})
        n = seen.get(sid, -1) + 1
        seen[sid] = n
        lang = langs[n % len(langs)]            # both languages: alternate on each press
        card_var.set("Loading a %s card of %s..." % (lang, s["code"]))

        def work():
            try:
                cards = cards_of_set(s, lang)
                if not cards:
                    return say("note", "%s has no %s card pictures on the site." % (s["code"], lang))
                card = cards[(n // len(langs)) % len(cards)]
                data = http_get(card["url"])
                say("last", browser_rgb(data), true_rgb(data), "%s   [%s]" % (card["label"], lang))
            except Exception as e:
                say("note", "Preview failed: %s" % e)
        threading.Thread(target=work, daemon=True).start()

    preview_btn = ttk.Button(right, text="Preview next card of the selected set", command=preview)
    preview_btn.grid(row=3, column=0, columnspan=2, pady=4)

    # ---- bottom: run
    bottom = ttk.Frame(root, padding=(10, 4, 10, 10))
    bottom.pack(fill="x")
    line = ttk.Frame(bottom)
    line.pack(fill="x")
    skip_var = tk.BooleanVar(value=saved.get("skip_done", True))
    keep_var = tk.BooleanVar(value=saved.get("keep_originals", False))
    start_btn = ttk.Button(line, text="Start", width=14)
    start_btn.pack(side="left")
    stop_btn = ttk.Button(line, text="Stop", width=10, state="disabled")
    stop_btn.pack(side="left", padx=6)
    ttk.Checkbutton(line, text="Skip cards that are already done", variable=skip_var).pack(side="left", padx=8)
    ttk.Checkbutton(line, text="Also keep the untouched downloads (_originals, big)",
                    variable=keep_var).pack(side="left", padx=8)
    format_var = tk.StringVar(value=saved.get("format", "JPG"))
    ttk.Combobox(line, textvariable=format_var, values=("JPG", "PNG"), width=5,
                 state="readonly").pack(side="right")
    ttk.Label(line, text="Save as:").pack(side="right", padx=(8, 4))
    lang_var = tk.StringVar(value=saved.get("language") if saved.get("language") in LANGUAGES else "English")
    ttk.Combobox(line, textvariable=lang_var, values=list(LANGUAGES), width=18,
                 state="readonly").pack(side="right")
    ttk.Label(line, text="Pictures:").pack(side="right", padx=(8, 4))
    progress = ttk.Progressbar(bottom, maximum=100)
    progress.pack(fill="x", pady=(8, 2))
    status_var = tk.StringVar(value="")
    ttk.Label(bottom, textvariable=status_var).pack(anchor="w")
    log = tk.Text(bottom, height=6, state="disabled", wrap="none", font=("Consolas", 9))
    log.pack(fill="x", pady=(4, 0))

    def write_log(text):
        log.configure(state="normal")
        log.insert("end", text + "\n")
        log.see("end")
        log.configure(state="disabled")

    def set_busy(busy):
        state["busy"] = busy
        start_btn.configure(state="disabled" if busy else "normal")
        stop_btn.configure(state="normal" if busy else "disabled")
        preview_btn.configure(state="disabled" if busy else "normal")
        light_scale.state(["disabled"] if busy else ["!disabled"])

    def remember():
        save_settings({"out_en": out_var.get().strip(), "out_jp": out_jp_var.get().strip(),
                       "language": lang_var.get(), "format": format_var.get(),
                       "light": light_var.get(), "skip_done": skip_var.get(),
                       "keep_originals": keep_var.get()})

    def start():
        chosen = [s for s in state["sets"] if s["id"] in state["checked"]]
        if not chosen:
            return messagebox.showinfo("Nothing ticked", "Tick at least one set.")
        out_dirs = {}
        for lang in LANGUAGES[lang_var.get()]:
            folder = (out_var if lang == "EN" else out_jp_var).get().strip()
            if not folder:
                return messagebox.showinfo("No folder", "Choose the folder for the %s pictures."
                                           % ("English" if lang == "EN" else "Japanese"))
            out_dirs[lang] = folder
        if len(set(os.path.normcase(os.path.abspath(d)) for d in out_dirs.values())) < len(out_dirs):
            return messagebox.showinfo("Same folder", "English and Japanese need two different folders.")
        remember()
        stop.clear()
        set_busy(True)
        opts = {"skip_done": skip_var.get(), "keep_originals": keep_var.get(),
                "light": light_var.get(), "format": format_var.get()}

        def work():
            try:
                run_job([dict(s) for s in chosen], out_dirs, opts, say, stop)
            except Exception as e:
                say("log", "Stopped by an error: %s" % e)
                say("end", 0, 0, [str(e)], True)
        threading.Thread(target=work, daemon=True).start()

    def ask_stop():
        stop.set()
        status_var.set("Stopping after the cards in flight...")

    start_btn.configure(command=start)
    stop_btn.configure(command=ask_stop)

    def load_sets():
        try:
            say("sets", fetch_sets())
        except Exception as e:
            say("setfail", str(e))

    def pump():
        try:
            while True:
                msg = events.get_nowait()
                kind = msg[0]
                if kind == "sets":
                    state["sets"] = msg[1]
                    state["checked"] = {s["id"] for s in msg[1] if s["era"]}
                    fill_tree()
                    status_var.set("Ready. %d sets from Break Ride to the end of G are ticked."
                                   % len(state["checked"]))
                elif kind == "setfail":
                    count_var.set("Set list not loaded")
                    if messagebox.askretrycancel("Site not reachable",
                                                 "Could not read the set list:\n%s" % msg[1]):
                        threading.Thread(target=load_sets, daemon=True).start()
                elif kind == "phase":
                    state["total"], state["t0"], state["phase"] = msg[2], time.time(), msg[1]
                    progress.configure(maximum=max(1, msg[2]), value=0)
                    status_var.set(msg[1])
                    write_log(msg[1])
                elif kind == "step":
                    progress.configure(value=msg[1])
                    spent = time.time() - state["t0"]
                    left_s = spent / msg[1] * (state["total"] - msg[1]) if msg[1] else 0
                    status_var.set("%d / %d    %s    about %d min left"
                                   % (msg[1], state["total"], msg[2], round(left_s / 60)))
                elif kind == "view":
                    show(msg[1], msg[2], msg[3])
                elif kind == "last":
                    state["last"] = msg[1:4]
                    show(msg[1], add_light(msg[2], light_var.get()), msg[3])
                elif kind == "note":
                    card_var.set(msg[1])
                elif kind == "log":
                    write_log(msg[1])
                elif kind == "end":
                    set_busy(False)
                    done, skipped, failed, stopped = msg[1:5]
                    text = "%s  %d fixed, %d already there, %d failed." % (
                        "Stopped." if stopped else "Finished.", done, skipped, len(failed))
                    status_var.set(text)
                    if not stopped:
                        messagebox.showinfo("Card Image Fixer", text + (
                            "\n\nThe failed ones are listed in _failed.txt." if failed else ""))
        except queue.Empty:
            pass
        root.after(80, pump)

    root.protocol("WM_DELETE_WINDOW", lambda: (remember(), root.destroy()))
    threading.Thread(target=load_sets, daemon=True).start()
    pump()

    if smoke_png:                      # self-check: preview one card, save a screenshot
        def step1():
            if not state["sets"]:
                return root.after(300, step1)
            eb06 = next((s["id"] for s in state["sets"] if s["code"] == "EB06"), None)
            if eb06:
                tree.focus(eb06)
                tree.selection_set(eb06)
                tree.see(eb06)
            preview()
            root.after(5000, lambda: (light_scale.set(25), on_light()))
            root.after(6500, step2)

        def step2():
            from PIL import ImageGrab
            root.attributes("-topmost", True)
            root.update()
            x, y = root.winfo_rootx(), root.winfo_rooty()
            ImageGrab.grab((x, y, x + root.winfo_width(), y + root.winfo_height())).save(smoke_png)
            root.destroy()
        root.after(300, step1)

    root.mainloop()


# ------------------------------------------------------- sort into era folders

def run_sort(argv):
    """--sort: move each set folder into its era folder (dry run unless --apply).
    Never merges into an existing folder.  Writes sort_log.json (old -> new, to
    undo) and index.csv (is the set on the English site, what is on disk) to each root."""
    import csv
    import collections
    apply = "--apply" in argv
    saved = load_settings()
    en_root = saved.get("out_en") or DEFAULT_OUT
    jp_root = saved.get("out_jp") or DEFAULT_OUT_JP
    moves, held = [], []
    for root in (en_root, jp_root):
        for name in sorted(os.listdir(root)):
            src = os.path.join(root, name)
            if not os.path.isdir(src) or name.startswith("_") or name in ERA_NAMES:
                continue
            dst = os.path.join(root, era_of(name), name)
            if os.path.exists(dst):
                held.append("%s: %s already exists, left alone" % (src, dst))
            else:
                moves.append((src, dst))
    print("Folders to move per era:")
    for era, n in sorted(collections.Counter(os.path.basename(os.path.dirname(d)) for _, d in moves).items()):
        print("  %-14s %d" % (era, n))
    for line in held:
        print("HELD:", line)
    if not apply:
        print("Dry run: %d folders would move. Run with --sort --apply to do it." % len(moves))
        return
    log = {}
    for src, dst in moves:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        os.rename(src, dst)
        log[dst] = src
    today = time.strftime("%Y-%m-%d")
    released = {safe_name(s["code"]): s["en"] and s["date"] <= today for s in fetch_sets()}   # folder names
    on_disk = set()
    for root in (en_root, jp_root):
        for era in ERA_NAMES:
            p = os.path.join(root, era)
            if os.path.isdir(p):
                on_disk |= {n for n in os.listdir(p) if os.path.isdir(os.path.join(p, n))}
    rows = [[code, era_of(code), "yes" if released.get(code) else "no",
             "yes" if code in on_disk and os.path.isdir(os.path.join(en_root, era_of(code), code)) else "no",
             "yes" if os.path.isdir(os.path.join(jp_root, era_of(code), code)) else "no"]
            for code in sorted(set(released) | on_disk)]
    for root in (en_root, jp_root):
        if log:                                 # keep the undo log of the last real move
            with open(os.path.join(root, "sort_log.json"), "w", encoding="utf-8") as f:
                json.dump({"moved_to_from": log}, f, indent=1, ensure_ascii=False)
        with open(os.path.join(root, "index.csv"), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["code", "era", "english_released", "in_english_folder", "in_japanese_folder"])
            w.writerows(rows)
    print("Moved %d folders. sort_log.json and index.csv written to both roots." % len(moves))


# ------------------------------------------------------------ no-window run

def run_cli(argv):
    codes = [c.strip().upper() for c in argv[0].split(",")]
    lang = {"EN": ["EN"], "JP": ["JP"], "BOTH": ["EN", "JP"]}[
        argv[argv.index("--lang") + 1].upper() if "--lang" in argv else "EN"]
    out_dirs = {}
    if "EN" in lang:
        out_dirs["EN"] = argv[argv.index("--out") + 1]
    if "JP" in lang:
        out_dirs["JP"] = argv[argv.index("--out-jp") + 1]
    limit = int(argv[argv.index("--limit") + 1]) if "--limit" in argv else None
    sets = [s for s in fetch_sets() if s["code"] in codes]
    if limit:
        real = cards_of_set

        def few(s, lang="EN", out_dir=""):
            return real(s, lang, out_dir)[:limit]
        globals()["cards_of_set"] = few

    def say(kind, *rest):
        if kind in ("phase", "log"):
            print(rest[0].encode("ascii", "replace").decode(), flush=True)
    opts = {"skip_done": False, "keep_originals": "--keep" in argv,
            "light": int(argv[argv.index("--light") + 1]) if "--light" in argv else 0,
            "format": "PNG" if "--png" in argv else "JPG"}
    run_job(sets, out_dirs, opts, say, threading.Event())


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--cli":
        run_cli(args[1:])
    elif args and args[0] == "--smoke":
        run_window(args[1])
    elif args and args[0] == "--sort":
        run_sort(args[1:])
    else:
        studio_dir = r"b:\Cardfight Vanguard"
        if os.path.isfile(os.path.join(studio_dir, "text_remover_gui.py")):
            sys.path.insert(0, studio_dir)
            import text_remover_gui as studio
            studio.launch_gui(initial_tab="download")
        else:
            run_window()
