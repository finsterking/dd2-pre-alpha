"""Fighters and CPU opponents for the tester add-on. Since add-on 1.1.0 (user 2026-11-07: "include everything ... the new ai
frames rp fighters") the add-on carries ALL of this project's fighters at THIS project's numbers: Misaki Tokura 57, Matt 58,
Tristen 59, Hao 60, Reverse Kai 61 (58 in add-ons 1.0.x), Harvey 62 (engine vt5 knows 47-62).

  new fighters   the author's character export format: data/addon/chars/chars_addon.json + chars_addon.bin (art pages rendered
                 as make_custom_fighter.py does; voices = our staged wavs; lip-sync rows from them). "cpu": false, like the
                 author's: their recipe rows would point the AI at file N*100.
  pictures       data/addon/icons/nav_NN.png: each fighter's reviewed sets/fighters/KEY/faceplate.png, the picture the main
                 version's CPU plate uses (make_cpu_plate.custom_pictures); the plate_crop of main.png only without one
                 (that crop cut the heads off, add-on 1.1.0)
  CPU            data/addon/cpu/cpu.json, derived from this project's LIVE preset (modloader/cache/overrides) against the
                 retail tables, so everything we changed on the CPU FIGHT list comes along: every achievement (CPU list) row
                 that differs from retail (12 fields; "append" for a second row of the same fighter = an Updated_Fighters
                 version), every non-retail recipe those rows use (+ decks), the AI files we serve (0099 + Updated_Fighters
                 5000+), and cpu_versions.tsv for the engine's CPU versions (cpuversion.c, F7 / VERSION button).
"""
import hashlib
import io
import json
import os as _os
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
PIPE = WORK / "tools" / "mod_pipeline"
sys.path[:0] = [str(PIPE), str(WORK / "tools"), str(WORK / "tools" / "donor_modtool")]
import fanchars  # noqa: E402
import make_cpu_plate  # noqa: E402
import make_custom_fighter as mcf  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402

# key, number in this project, number in the add-on (the same since 1.1.0)
NEW_FIGHTERS = [("misaki_tokura", 57, 57), ("matt", 58, 58), ("tristen", 59, 59), ("hao", 60, 60), ("kai_reverse", 61, 61),
                ("harvey", 62, 62)]
# 1.8.12 (task 2026-11-18): RP / friends' fighters are a private extra, never in the shared tester pack (fighters, CPU rows,
# versions); see feedback-rp-fighters-last
RP_FIGHTERS = {58, 59, 60, 62}
LIVE = GAME / "modloader" / "cache"
SHARED = GAME / "mods" / "shared" / "resources"
PLATE = (380, 136)


def wav_lips(data):
    try:
        samples, rate = fanchars.wav_pcm(data)
        return fanchars.lipsync_row(samples, rate)
    except (ValueError, TypeError, struct.error):
        return bytes(80)


def build_skins_silent(wav):
    sys.path.insert(0, str(PIPE))
    import build_skins
    return build_skins.silent(wav)


def voices(folder, spec, old, new):
    """Our staged voice wavs (named with this project's number) at the add-on's number; silent where none."""
    vdir = folder / spec["voice_dir"] if spec.get("voice_dir") else None
    out, lips, real = {}, [], {}
    silent = mcf.silent_wav()
    for kind, sub, count in (("FIGHT", f"vo_{new:03d}_fight", fanchars.FIGHT_LINES), ("COM", "common", fanchars.COM_LINES)):
        for line in range(1, count + 1):
            src = vdir / f"VO_{old:03d}_{kind}_{line:03d}.wav" if vdir else None
            path = f"sound/vo/{sub}/VO_{new:03d}_{kind}_{line:03d}.wav"
            out[path] = silent
            if src and not src.is_file():      # staged under another number (ZERO sets are VO_000_...): same line, any number,
                src = next(iter(sorted(vdir.glob(f"VO_???_{kind}_{line:03d}.wav"))), src)   # as make_custom_fighter.voice_files
            if src and src.is_file() and not build_skins_silent(src):
                real[path] = src.read_bytes()
    # 1.8.23-T: at the game's loudness, as make_custom_fighter.voice_files / the fighter pack (fighter-voice-level); before,
    # the RP fighters shipped their staged files raw (ZERO lines are louder than retail)
    sys.path.insert(0, str(PIPE))
    import voice_level
    real, gain = voice_level.level(real) if real else (real, 0.0)
    out.update(real)
    for line in range(1, fanchars.FIGHT_LINES + 1):
        path = f"sound/vo/vo_{new:03d}_fight/VO_{new:03d}_FIGHT_{line:03d}.wav"
        lips.append(wav_lips(out[path]) if path in real else bytes(80))
    print(f"  voices: {sum(1 for p in real if '_FIGHT_' in p)} fight lines, at the game's loudness ({gain:+.1f} dB)")
    return out, b"".join(lips)


def nav_picture(key, spec, old):
    plate = make_cpu_plate.custom_pictures([{"key": key, "id": old}]).get(old)
    if plate is not None:
        return plate
    main = Image.open(WORK / "sets" / "fighters" / key / "main.png").convert("RGBA")
    box = tuple(spec.get("plate_crop") or make_cpu_plate.CROPS[old])
    return main.crop(box).resize(PLATE, Image.LANCZOS)


def their_spec(key, spec, number):
    name = dict(spec["name"])
    cv = dict(spec.get("cv") or {"en": "", "jp": ""})
    for d in (name, cv):
        d.setdefault("zh-hans", d.get("jp", d.get("en", "")))
        d.setdefault("zh-hant", d.get("jp", d.get("en", "")))
    return {"_comment": f"{spec['name']['en']}: custom fighter of the tester add-on (Tristen), art + voices in chars_addon.bin",
            "key": key, "id": number, "source": "custom", "layout_from": spec.get("layout_from", 1), "name": name, "cv": cv,
            "voice_bank": 16, "opponent": {"regulation": "standard", "cpu": False,
                                            "_note": "CPU recipes come from the add-on's own step (data/addon/cpu)"},
            "navigator": True, "recipes": [], "color": spec["color"]}


def export_fighters(addon_data: Path, author: Path, rp=False):
    """author = the author's package: since DZ-BT12.1.3 it ships Misaki 57 / Reverse Kai 61 (our PR 10) and CPU entries
    (data/packs/cpus: Chrono, Ren, Kai, Misaki, Reverse Kai); the add-on leaves those fighters, CPU rows and recipes to them."""
    their_chars = {s["id"] for s in json.loads((author / "data" / "chars" / "chars.json").read_text(encoding="utf-8-sig"))["specs"]}
    # rp=True: the private RP fighters DLC (user 2026-11-18: "like the og game had dlc that added fighters"), its own folder
    mine = [f for f in NEW_FIGHTERS if f[2] not in their_chars and (f[2] in RP_FIGHTERS) == rp]
    base = next(q for q in addon_data.parents if q.name == "data")
    pre = addon_data.relative_to(base).as_posix()          # addon or addon/dlc_rp
    chars_dir, icons_dir, cpu_dir = addon_data / "chars", addon_data / "icons", addon_data / "cpu"
    for d in (chars_dir, icons_dir, cpu_dir / "lua"):
        d.mkdir(parents=True, exist_ok=True)
    modtool.set_home(tempfile.mkdtemp(prefix="addon_chars_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    blob, files, lips, specs, navs = bytearray(), [], {}, [], []
    for key, old, new in mine:
        folder = WORK / "sets" / "fighters" / key
        spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
        if isinstance(spec.get("source"), dict):     # source_art.py sets: Vanguard EX / ZERO art, personal use, never in the add-on
            raise SystemExit(f"{key}: made from {spec['source'].get('game')} art, which stays out of the add-on")
        mcf.NUMBER = new
        main_art = Image.open(folder / "main.png").convert("RGBA")
        face = main_art.crop(tuple(spec["face_box"]))
        new_files = mcf.art_files(arc, folder, spec, main_art, face)
        vo, lip = voices(folder, spec, old, new)
        new_files.update(vo)
        for path, data in sorted(new_files.items()):
            at = len(blob)
            blob += data
            files.append([path.lower(), at, len(data), hashlib.sha256(data).hexdigest()])
        lips[str(new)] = [len(blob), len(lip)]
        blob += lip
        specs.append(their_spec(key, spec, new))
        nav_picture(key, spec, old).save(icons_dir / f"nav_{new}.png")
        navs.append({"character": new, "name": spec["name"]["en"], "image": f"../{pre}/icons/nav_{new}.png", "anchor": PLATE[0] // 2})
        print(f"fighter {spec['name']['en']}: {old} -> {new}, {len(new_files)} files")
    (chars_dir / "chars_addon.bin").write_bytes(bytes(blob))
    (chars_dir / "chars_addon.json").write_text(json.dumps({"format": fanchars.EXPORT_FORMAT, "specs": specs, "files": files,
                                                            "lips": lips}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (icons_dir / "navigator_pictures.json").write_text(json.dumps(navs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    export_cpu(cpu_dir, author, rp)
    print(f"chars_addon.bin {len(blob) / 1e6:.0f} MB")
    got = {"chars": f"{pre}/chars/chars_addon.json", "navigator_pictures": f"{pre}/icons/navigator_pictures.json",
           "cpu": f"{pre}/cpu/cpu.json", "engine_list": [f"{n} {s['layout_from']}" for s, (_, _, n) in zip(specs, mine)]}
    if rp:
        got.update(rp_voice_extras(addon_data, pre, mine))
    return got


def rp_voice_extras(dlc: Path, pre: str, mine):
    """1.8.23-T (user 2026-11-23: "make sure it had all his lines stride g guard ace lines all of it"): the RP fighters' voice
    lines past the game's 147 never shipped. Unit ride lines 148+ (fighter.json "ace_lines") go into ace/ace.json + ace/<n>/ in
    the fighter pack's ace format (addon_install.ace_step reads both), levelled with the fighter's set (voice_files); "v" rows
    (skins.c: lines 136-147 the engine plays for a fighter that has them: Legion, Soul Charge, 2nd / 3rd / 1st check, 142 G guard)
    go into dlc.json "voice_rows" (addon_install.friends_last_step adds the missing ones to vgdd2_skins.tsv)."""
    sys.path.insert(0, str(PIPE))
    import build_skins
    out = dlc / "ace"
    shutil.rmtree(out, ignore_errors=True)
    fighters, rows = {}, []
    for key, old, new in mine:
        folder = WORK / "sets" / "fighters" / key
        spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
        vdir = folder / spec["voice_dir"] if spec.get("voice_dir") else None
        if not vdir or not vdir.is_dir():
            continue
        rows += [f"v\t{new}\t0\t{line}" for line in build_skins.EXTRA_LINES
                 if any(not build_skins.silent(w) for w in vdir.glob(f"VO_???_FIGHT_{line:03d}.wav"))]
        if not spec.get("ace_lines"):
            continue
        mcf.NUMBER = new
        vo = mcf.voice_files(folder, spec)
        (out / str(new)).mkdir(parents=True, exist_ok=True)
        lips = {}
        for line in range(fanchars.FIGHT_LINES + 1, spec["fight_lines"] + 1):
            name = f"VO_{new:03d}_FIGHT_{line:03d}.wav"
            data = vo[f"sound/vo/vo_{new:03d}_fight/{name}"]
            (out / str(new) / name).write_bytes(data)
            lips[str(line)] = wav_lips(data).hex()
        fighters[str(new)] = {"lips": lips, "rows": spec["ace_lines"], "files": True}
        print(f"  {spec['name']['en']}: {len(lips)} unit ride lines, {len(spec['ace_lines'])} ride / stride rows")
    got = {"voice_rows": rows}
    if fighters:
        out.mkdir(parents=True, exist_ok=True)
        (out / "ace.json").write_text(json.dumps({"fighters": fighters}, indent=1) + "\n", encoding="utf-8")
        got["ace"] = f"{pre}/ace/ace.json"
    print(f"RP voice extras: {len(rows)} engine voice rows, unit ride lines for {sorted(fighters)}")
    return got


def export_cpu(cpu_dir: Path, author: Path, rp=False):
    """The CPU part of the add-on (data/addon/cpu): also used alone by fix_cpu.py for an in-place CPU update."""
    their_cpus = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((author / "data" / "packs" / "cpus").glob("*.json"))]
    their_pairs = {(c["character"], 1 if c["regulation"] == "standard" else 2) for c in their_cpus if "character" in c}
    (cpu_dir / "lua").mkdir(parents=True, exist_ok=True)
    modtool.set_home(tempfile.mkdtemp(prefix="addon_cpu_"), str(GAME))
    # CPU: the live CPU list rows that differ from retail, the non-retail recipes they use, our AI files, the versions list
    arc = modtool.Archive(modtool.APP_DIR)
    ach_path = "table/achievement/achievement.tbb"
    retail_rows = [struct.unpack("<12H", bytes(r)) for r in tbb.Tbb(arc.read(arc.by_path(ach_path))).sections[1].rows]
    live_rows = [struct.unpack("<12H", bytes(r)) for r in tbb.Tbb((LIVE / "overrides" / ach_path).read_bytes()).sections[1].rows]
    # the author's own CPUs that Updated_Fighters adds on I: (author_cpus, e.g. their Fenelle test, recipe 280 / AI 9100):
    # testers already have them from the author's package, so neither their row, recipe nor AI file goes into the add-on
    # 2026-11-18: old references/ copies were moved out; the same file in this author package then
    theirs = [json.loads(((WORK / e["spec"]) if (WORK / e["spec"]).exists() else
                          author / "data" / "packs" / "cpus" / Path(e["spec"]).name).read_text(encoding="utf-8")) for e in json.loads(
        (GAME / "mods" / "updated_fighters" / "data" / "versions.json").read_text(encoding="utf-8")).get("author_cpus", [])]
    their_recipes = {d["id"] for t in theirs for d in t["decks"]} | \
        {d["id"] for c in their_cpus for d in c.get("decks", []) if isinstance(d, dict) and "id" in d}
    their_ai = {a["number"] for t in theirs for a in t.get("ai_scripts", [])}
    # 1.8.17 (user 2026-11-21: "i dont want that fan ai version anymore" ... "there is his ai and ours"): the FAN AI versions of
    # our fighters (cpu_versions.tsv label FAN AI: recipe copies 700-710 on the author's brain, AI 9000 + recipe) are not shipped
    tsv_path = LIVE / "runtime" / "cpu_versions.tsv"
    tsv_rows = [ln.split(b"\t") for ln in tsv_path.read_bytes().splitlines()] if tsv_path.exists() else []
    # the copies are recipes 700-710 (versions.json fan_ai; Misaki's 704 / 705 have no version row of their own); fixed, because the
    # live loader cache keeps them until its next install even after versions.json drops them
    fan_recipes = set(range(700, 711)) | {int(r[4]) for r in tsv_rows if r[0] == b"v" and len(r) > 5 and r[5].strip() == b"FAN AI"}
    fan_ai = {9000 + x for x in fan_recipes}
    achievement, seen = [], set()
    for v in live_rows:
        key = (v[0], v[1])
        again = key in seen
        seen.add(key)
        if v in retail_rows and not again or set(v[7:11]) & (their_recipes | fan_recipes) or key in their_pairs or (v[0] in RP_FIGHTERS) != rp:
            continue
        if v[0] >= 47 and not any(v[7:11]):          # a fan fighter's plain row: the author's installer makes it
            continue
        achievement.append({"fields": list(v), "append": again})
    used = {rid for a in achievement for rid in a["fields"][7:11] if rid}
    recipes = []
    for reg in ("standard", "vintage"):
        rel = f"table/common/deck_recipe/deck_recipe_{reg}.tbb"
        retail_ids = {struct.unpack_from("<H", bytes(r))[0] for r in tbb.Tbb(arc.read(arc.by_path(rel))).sections[0].rows}
        t = tbb.Tbb((LIVE / "overrides" / rel).read_bytes())
        for i, r in enumerate(t.sections[0].rows):
            rid = struct.unpack_from("<H", bytes(r))[0]
            if rid in used and rid not in retail_ids:
                recipes.append({"id": rid, "table": reg, "row": bytes(r).hex(), "deck": [bytes(x).hex() for x in t.sections[1 + i].rows]})
    arc.close()
    missing = used - {r["id"] for r in recipes} - {struct.unpack_from("<H", bytes(r))[0] for reg in ("standard", "vintage")
                                                    for r in tbb.Tbb((LIVE / "overrides" / f"table/common/deck_recipe/deck_recipe_{reg}.tbb").read_bytes()).sections[0].rows}
    if missing:
        raise SystemExit(f"CPU rows use recipes that are in no table: {sorted(missing)}")
    lua = []
    for f in sorted((LIVE / "overrides" / "lua" / "fight_ai").glob("*.bla")):
        if rp or int(f.stem.rsplit("_", 1)[1]) in their_ai | fan_ai:   # the RP DLC uses the main pack's AI files; 1.8.17: no FAN AI
            continue
        rel = f"lua/fight_ai/{f.name}"
        data = f.read_bytes()
        (cpu_dir / "lua" / f.name).write_bytes(data)
        lua.append({"path": rel, "file": f"lua/{f.name}", "sha256": hashlib.sha256(data).hexdigest()})
    # 1.8.17 (user 2026-11-21, one copy of our AI): every own AI 6NNN shipped must be the file make_tristen_ai.py checked against
    # its text in packs/cpus/tristen_ai (the author's layout); that folder is mirrored into the add-on as data/addon/cpu/tristen_ai
    if not rp:
        index_path = WORK / "packs" / "cpus" / "tristen_ai_index.json"
        if not index_path.exists():
            raise SystemExit("packs/cpus/tristen_ai_index.json missing: run tools/mod_pipeline/make_tristen_ai.py first")
        own = json.loads(index_path.read_text(encoding="utf-8"))["ai"]
        drift = []
        for e in lua:
            stem = Path(e["file"]).stem                                  # fight_ai_6170 / fight_ai_var_6170
            n = stem.rsplit("_", 1)[1]
            if not 6000 <= int(n) < 7000:
                continue
            key = "game_var_sha256" if "_var_" in stem else "game_file_sha256"
            if n not in own:
                drift.append(f"{stem}: no text in packs/cpus/tristen_ai")
            elif own[n][key] != e["sha256"]:
                drift.append(f"{stem}: not the file make_tristen_ai.py checked")
        if drift:
            raise SystemExit("own AI and packs/cpus/tristen_ai drifted apart (run make_tristen_ai.py):\n  " + "\n  ".join(drift))
        mirror = cpu_dir / "tristen_ai"
        if mirror.exists():
            shutil.rmtree(mirror)
        shutil.copytree(WORK / "packs" / "cpus" / "tristen_ai", mirror)
        shutil.copy2(index_path, cpu_dir / "tristen_ai_index.json")
        print(f"CPU: own AI {len(own)} = packs/cpus/tristen_ai (checked), mirrored to {mirror}")
    # 1.8.13: our fixes over HIS AI files = fix_pack_ai.py wraps read from the test install (his file inside; 9170 Ren +
    # raging_order). shortcut: valid while his packs/cpus/tristen_ai is unchanged; on a new author version check it, else rewrap.
    for f in [] if rp else sorted((HERE / "author_ai_fixes").glob("fight_ai_*.bla")):
        data = f.read_bytes()
        (cpu_dir / "lua" / f.name).write_bytes(data)
        lua.append({"path": f"lua/fight_ai/{f.name}", "file": f"lua/{f.name}", "sha256": hashlib.sha256(data).hexdigest()})
    versions =(LIVE / "runtime" / "cpu_versions.tsv").read_bytes() if (LIVE / "runtime" / "cpu_versions.tsv").exists() else b""
    # version groups ("v GROUP REG CHARA RECIPE LABEL") of a CPU the author's packs/cpus now make: their rows are not shipped
    rows = [ln.split(b"\t") for ln in versions.splitlines()]
    # 1.8.17: the FAN AI members and their "ai" lines go; a group left with one member is no version switch any more
    rows = [r for r in rows if not (r[0] == b"v" and int(r[4]) in fan_recipes) and not (r[0] == b"ai" and int(r[1]) in fan_ai)]
    members = {}
    for r in rows:
        if r[0] == b"v":
            members[r[1]] = members.get(r[1], 0) + 1
    gone = {r[1] for r in rows if r[0] == b"v" and ((int(r[3]), int(r[2])) in their_pairs or (int(r[3]) in RP_FIGHTERS) != rp
                                                     or members[r[1]] < 2)}
    versions = b"".join(b"\t".join(r) + b"\n" for r in rows if not (r[0] == b"v" and r[1] in gone) and (r[0] == b"v" or not rp))
    (cpu_dir / "cpu_versions.tsv").write_bytes(versions)
    if rp:                                       # 1.8.23-T: RP CPU decks of add-on-only cards (vintage G sets)
        extra = rp_extra_cpus(cpu_dir)
        recipes += extra["recipes"]
        achievement += extra["achievement"]
        lua += extra["lua"]
        # cpuversion.c loads an AI file 6NNN only when the versions list names it ("ai N"); the DLC's list is appended
        versions += b"".join(b"ai\t%d\n" % ai for *_, ai in RP_EXTRA)
        (cpu_dir / "cpu_versions.tsv").write_bytes(versions)
    elif ADDON_EXTRA and _os.environ.get("VGDD2_ADDON_PROFILE", "tester").strip().lower() == "tristen":
        # 2026-11-24: main add-on CPU decks of Tristen-only G cards (Leon 69's Anger-boil): only the I: pack holds the cards
        extra = rp_extra_cpus(cpu_dir, ADDON_EXTRA)
        recipes += extra["recipes"]
        have = {e["path"] for e in lua}
        lua += [e for e in extra["lua"] if e["path"] not in have]
        for new in extra["achievement"]:            # the fighter's CPU list row exists (his other decks): fill the column
            row = next((a for a in achievement if a["fields"][:2] == new["fields"][:2] and not a["append"]), None)
            if row is None:
                achievement.append(new)
            else:
                col = next(k for k in range(7, 11) if new["fields"][k])
                if row["fields"][col] not in (0, new["fields"][col]):
                    raise SystemExit(f"CPU row {new['fields'][:2]}: column {col} already holds recipe {row['fields'][col]}")
                row["fields"][col] = new["fields"][col]
        listed = {r for r in versions.splitlines() if r.startswith(b"ai\t")}
        versions += b"".join(b"ai\t%d\n" % ai for *_, ai in ADDON_EXTRA if b"ai\t%d" % ai not in listed)
        (cpu_dir / "cpu_versions.tsv").write_bytes(versions)
    (cpu_dir / "cpu.json").write_text(json.dumps({"recipes": recipes, "achievement": achievement, "lua": lua,
                                                  "versions": "cpu_versions.tsv" if versions else None}, indent=1) + "\n",
                                      encoding="utf-8")
    print(f"CPU: {len(recipes)} recipes {sorted(r['id'] for r in recipes)}, {len(achievement)} CPU list rows "
          f"({sum(a['append'] for a in achievement)} appended versions), {len(lua)} AI files, versions list "
          f"{len(versions.splitlines())} lines")


# 1.8.23-T (user 2026-11-23: a vintage G Gurguit CPU for Tristen, his own list "GoldenKnight"): RP CPU decks whose cards our
# modloader game does not hold (the vintage G sets live only in the add-on, feedback-g-test-pieces-not-in-game), so they cannot
# come from the live tables. (character, deck file under sets/fighters, recipe, CPU list column 7-10 = Very Hard .. Easy,
# clan, key card id, AI number). Card ids are the installed ones ("# <id>" on each deck line); the AI files are own_ai.py's
# (mods/own_cpu_ai, AI 6000 + recipe). The RP DLC only.
RP_EXTRA = [(59, "tristen/deck_goldenknight.txt", 297, 7, 6, 23214, 6297)]
# Same layout for the main vintage add-on, Tristen's pack only (its G sets): Leon 69's Anger-boil G deck, column 7 = Very Hard
# next to his 720 (column 9) / 721 (column 8). Aqua Force = clan 22 (add_cpu_anime.py), key card Anger-boil 21103.
ADDON_EXTRA = [(69, "leon_soryu/deck_leon_angerboil.txt", 722, 7, 22, 21103, 6722)]
OWN_AI_DIR = GAME / "mods" / "own_cpu_ai" / "resources" / "lua" / "fight_ai"


def rp_deck(path):
    """([(card id, copies)] of the 50 + G deck, first vanguard id) from a deck file: '<copies> <code>  # <id> name' lines."""
    cards, ids, first = [], {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(\d+)\s+(\S+)\s+#\s*(\d+)(?!\d)", line)
        if m:
            cards.append((int(m[3]), int(m[1])))
            ids[m[2]] = int(m[3])
        elif line.startswith("first:"):
            first = line.split(":", 1)[1].strip()
    return cards, ids.get(first)


def rp_extra_cpus(cpu_dir: Path, extra=None):
    recipes, achievement, lua = [], [], []
    for chara, deck, rid, column, clan, key, ai in (RP_EXTRA if extra is None else extra):
        cards, first = rp_deck(WORK / "sets" / "fighters" / deck)
        total = sum(n for _, n in cards)
        if first is None or not 50 < total <= 66 or any(c > 0xFFFF for c, _ in cards):
            raise SystemExit(f"{deck}: {total} cards, first vanguard {first}: not a vintage 50 + G deck")
        row = struct.pack("<18H", rid, 0, clan, key, chara, 11, 88, 42, chara, first, 0, 0, 0, 0, ai, chara << 8 | 1, chara, 0)
        recipes.append({"id": rid, "table": "vintage", "row": row.hex(), "deck": [struct.pack("<HH", c, n).hex() for c, n in cards]})
        fields = [chara, 2] + [0] * 10
        fields[column] = rid
        achievement.append({"fields": fields, "append": False})
        for name in (f"fight_ai_{ai:04d}.bla", f"fight_ai_var_{ai:04d}.bla"):
            src = OWN_AI_DIR / name
            if not src.exists():
                raise SystemExit(f"{src} missing: add recipe {rid} to own_ai.DECKS and run own_ai.py build")
            data = src.read_bytes()
            (cpu_dir / "lua").mkdir(parents=True, exist_ok=True)
            (cpu_dir / "lua" / name).write_bytes(data)
            lua.append({"path": f"lua/fight_ai/{name}", "file": f"lua/{name}", "sha256": hashlib.sha256(data).hexdigest()})
        print(f"CPU (RP): character {chara} vintage recipe {rid} ({total} cards incl. G, column {column}), AI {ai}")
    return {"recipes": recipes, "achievement": achievement, "lua": lua}


PACK_NEEDS_ADDON = "1.8.4"   # pack 1.1.1+: chars_pack.bin.xz, unpacked by install-addon 1.8.4+
PACK_SKIP = {152}       # user 2026-11-14: Link Joker Aichi out of the pack (fighter and Aichi 48's outfit); our game keeps him


def pack_fighters():
    """(key, number) of the EX / ZERO fighter pack: every set of mod ex_fighters, in number order (user 2026-11-14: their art
    may be shared, as a pack of its own next to the add-on)."""
    out = []
    for f in (WORK / "sets" / "fighters").glob("*/fighter.json"):
        spec = json.loads(f.read_text(encoding="utf-8"))
        if spec.get("mod") == "ex_fighters" and spec["number"] not in PACK_SKIP:
            out.append((f.parent.name, spec["number"]))
    out.sort(key=lambda kn: kn[1])
    if not out or any(not mcf.fan_number(n) for _, n in out) or len({n for _, n in out}) != len(out):
        raise SystemExit(f"fighter pack: numbers must be 63-99 / 110-199, each once: {[n for _, n in out]}")
    return out


def export_pack(pack_dir: Path, version: str, only=None):
    """The fighter pack: data/addon/fighter_pack/ = pack.json + chars_pack.json / chars_pack.bin (the author's export format,
    at this project's numbers) + icons/nav_NN.png. Each fighter is written straight to chars_pack.bin (the pack is ~9 GB)."""
    icons_dir = pack_dir / "icons"
    icons_dir.mkdir(parents=True, exist_ok=True)
    modtool.set_home(tempfile.mkdtemp(prefix="addon_pack_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    files, lips, specs, navs = [], {}, [], []
    fighters = [kn for kn in pack_fighters() if not only or kn[1] in only]
    with open(pack_dir / "chars_pack.bin", "wb") as out:
        for key, number in fighters:
            folder = WORK / "sets" / "fighters" / key
            spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
            mcf.NUMBER = number
            main_art = Image.open(folder / "main.png").convert("RGBA")
            new_files = mcf.art_files(arc, folder, spec, main_art, main_art.crop(tuple(spec["face_box"])))
            vo = mcf.voice_files(folder, spec)      # as our game's ex_fighters: WAVs staged under any number count
            silent = mcf.silent_wav()
            lip = b"".join(wav_lips(vo[f"sound/vo/vo_{number:03d}_fight/VO_{number:03d}_FIGHT_{k:03d}.wav"])
                           if vo[f"sound/vo/vo_{number:03d}_fight/VO_{number:03d}_FIGHT_{k:03d}.wav"] != silent else bytes(80)
                           for k in range(1, fanchars.FIGHT_LINES + 1))
            new_files.update(vo)
            for path, data in sorted(new_files.items()):
                files.append([path.lower(), out.tell(), len(data), hashlib.sha256(data).hexdigest()])
                out.write(data)
            lips[str(number)] = [out.tell(), len(lip)]
            out.write(lip)
            specs.append(their_spec(key, spec, number))
            nav_picture(key, spec, number).save(icons_dir / f"nav_{number}.png")
            navs.append({"character": number, "name": spec["name"]["en"], "image": f"../addon/fighter_pack/icons/nav_{number}.png",
                         "anchor": PLATE[0] // 2})
            print(f"pack fighter {number} {spec['name']['en']}: {len(new_files)} files, {out.tell() / 1e9:.2f} GB so far", flush=True)
    arc.close()
    (pack_dir / "chars_pack.json").write_text(json.dumps({"format": fanchars.EXPORT_FORMAT, "specs": specs, "files": files,
                                                          "lips": lips}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (pack_dir / "navigator_pictures.json").write_text(json.dumps(navs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (pack_dir / "pack.json").write_text(json.dumps({"name": "EX fighter pack (Tristen)", "version": version,
                                                    "fighters": [n for _, n in fighters],
                                                    "chars": "addon/fighter_pack/chars_pack.json",
                                                    "navigator_pictures": "addon/fighter_pack/navigator_pictures.json"},
                                                   indent=1) + "\n", encoding="utf-8")
    return fighters


def keep_changed(pack_dir: Path, author: Path):
    """Pack 1.1.3 (user 2026-11-16: "the tester pack does not need anything the main pack has unless we change it"): the author's
    package ships these fighters too (our PR 10), so chars_pack keeps only the files whose bytes differ from their chars.json or
    that they lack (merged_chars lays the pack over their files). Lip blocks all stay (small; ours are the current ones)."""
    theirs = {p.lower(): d for p, _, _, d, *_ in
              json.loads((author / "data" / "chars" / "chars.json").read_text(encoding="utf-8-sig"))["files"]}
    index = json.loads((pack_dir / "chars_pack.json").read_text(encoding="utf-8"))
    old_bin, new_bin = pack_dir / "chars_pack.bin", pack_dir / "chars_pack.bin.new"
    files, lips, dropped = [], {}, 0
    with open(old_bin, "rb") as src, open(new_bin, "wb") as out:
        for path, at, size, digest, *rest in index["files"]:
            if path.lower() in theirs:       # 1.8.10: only what the author lacks ("tester packs are only things missing")
                dropped += 1
                continue
            src.seek(at)
            files.append([path, out.tell(), size, digest, *rest])
            out.write(src.read(size))
        their_ids = {str(s["id"]) for s in json.loads((author / "data" / "chars" / "chars.json").read_text(encoding="utf-8-sig"))["specs"]}
        for n, (at, size) in index["lips"].items():
            if n in their_ids:           # 1.8.10: his fighters keep his lip rows (ride lines 148+ come by ace_step)
                continue
            src.seek(at)
            lips[n] = [out.tell(), size]
            out.write(src.read(size))
    new_bin.replace(old_bin)
    (pack_dir / "chars_pack.json").write_text(json.dumps(dict(index, files=files, lips=lips), ensure_ascii=False, indent=1) + "\n",
                                              encoding="utf-8")
    print(f"pack: {len(files)} files ours, {dropped} identical to the author's package left out "
          f"({old_bin.stat().st_size / 1e9:.2f} GB)", flush=True)


def export_ace(pack_dir: Path):
    """Pack 1.1.3: unit ride lines 148+ for the add-on's ace_step (addon_install.py): ace/ace.json = per fighter its lip rows
    {line: hex} and its fight_cardlink rows [kind, card ids, lines] (build_ex_fighters.ace_voices / ace_table), and the line files
    of fighters outside the pack (the author's 47-50 / 57 / 61) beside it; the pack's own line files are in chars_pack."""
    sys.path.insert(0, str(PIPE))
    import voice_level
    out = pack_dir / "ace"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    fighters = {}
    for key, number in pack_fighters():
        folder = WORK / "sets" / "fighters" / key
        spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
        if not spec.get("ace_lines"):
            continue
        mcf.NUMBER = number
        vo = mcf.voice_files(folder, spec)          # leveled as the pack's files are
        lips = {line: wav_lips(vo[f"sound/vo/vo_{number:03d}_fight/VO_{number:03d}_FIGHT_{line:03d}.wav"]).hex()
                for line in range(fanchars.FIGHT_LINES + 1, spec["fight_lines"] + 1)}
        fighters[str(number)] = {"lips": lips, "rows": spec["ace_lines"]}
    # the author's fighters' line files go into chars_pack (1.8.9: so they are packed / FLAC-stored like the rest; the author's
    # installer writes any new path of it)
    others = WORK / "sets" / "fighters" / "_ace_others"
    index = json.loads((pack_dir / "chars_pack.json").read_text(encoding="utf-8"))
    with open(pack_dir / "chars_pack.bin", "ab") as binf:
        for n, entry in json.loads((others / "ace_others.json").read_text(encoding="utf-8")).items():
            wavs, _ = voice_level.level({line: (others / n / f"VO_000_FIGHT_{line:03d}.wav").read_bytes() for line in entry["lines"]})
            for line, data in wavs.items():
                index["files"].append([f"sound/vo/vo_{int(n):03d}_fight/vo_{int(n):03d}_fight_{line:03d}.wav", binf.tell(), len(data),
                                       hashlib.sha256(data).hexdigest()])
                binf.write(data)
            fighters[n] = {"lips": {line: wav_lips(data).hex() for line, data in wavs.items()}, "rows": entry["rows"]}
    (pack_dir / "chars_pack.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (out / "ace.json").write_text(json.dumps({"fighters": fighters}, indent=1) + "\n", encoding="utf-8")
    pack = json.loads((pack_dir / "pack.json").read_text(encoding="utf-8"))
    (pack_dir / "pack.json").write_text(json.dumps(dict(pack, ace="addon/fighter_pack/ace/ace.json"), indent=1) + "\n", encoding="utf-8")
    print(f"unit ride lines: {len(fighters)} fighters, {sum(len(f['lips']) for f in fighters.values())} lines, "
          f"{sum(len(f['rows']) for f in fighters.values())} rows", flush=True)


def pack_skins(pack_dir: Path):
    """Pack 1.1.0 (user 2026-11-14: "add skins"): the outfits of build_skins.py appended to an exported pack. Every outfit file goes
    into chars_pack.bin at its in-game path skins/reverse/<path> (the author's installer writes any new path), and skins.tsv is the
    engine's list (skins.c, add-on engine vt28; addon_install.py copies it next to the game exe). Outfit voices are the ones
    build_skins.py already staged in each Reverse set's voices/zero_outfit."""
    import lpkg
    import make_mod
    sys.path.insert(0, str(WORK / "tools" / "voices"))
    import build_skins as bs
    index = json.loads((pack_dir / "chars_pack.json").read_text(encoding="utf-8"))
    if any(p.startswith(bs.OUTFIT_PREFIX) for p, *_ in index["files"]):
        raise SystemExit(f"{pack_dir}: the outfits are in this pack already")
    have = {s["id"] for s in index["specs"]} | {n for _, _, n in NEW_FIGHTERS} | {48, 49}   # 48 / 49: the author's DD1 ports
    modtool.set_home(tempfile.mkdtemp(prefix="addon_skins_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    rows, hidden = [], set()

    def add(out, number, path, data):
        path = (bs.OUTFIT_PREFIX + path).lower()
        full, stem = make_mod.path_hash(path[len(bs.OUTFIT_PREFIX):])
        alt, alt_stem = make_mod.path_hash(path)
        assert alt_stem == stem and (alt, alt_stem) == lpkg.path_hash(path), path    # the author's installer hashes with lpkg
        index["files"].append([path, out.tell(), len(data), hashlib.sha256(data).hexdigest()])
        out.write(data)
        rows.append(f"1\t{number}\t{full:08x}\t{stem:08x}\t{alt:08x}\n")

    with open(pack_dir / "chars_pack.bin", "ab") as out:
        for normal, reverse in bs.PAIRS + bs.INGAME + [((num, name), rv) for num, name, rv in bs.CROSS]:
            number = normal[0] if isinstance(normal, tuple) else bs.spec(normal)["number"]
            r = bs.spec(reverse)
            if r.get("number") in PACK_SKIP:
                continue
            if number not in have or (r.get("number") and r["number"] not in have):
                raise SystemExit(f"{reverse}: fighter {number} or {r.get('number')} is in neither the add-on nor the pack")
            mcf.NUMBER = number
            folder = WORK / "sets" / "fighters" / reverse
            main_art = Image.open(folder / "main.png").convert("RGBA")
            for path, data in sorted(mcf.art_files(arc, folder, r, main_art, main_art.crop(tuple(r["face_box"]))).items()):
                add(out, number, path, data)
            if reverse in bs.OUTFIT_VOICES:
                wavs = sorted((folder / "voices" / "zero_outfit").glob("VO_000_*.wav"))
                if not wavs:
                    raise SystemExit(f"{reverse}: no staged outfit voices (run build_skins.py build)")
                for wav in wavs:
                    kind, line = wav.stem.split("_")[2:4]
                    add(out, number, f"sound/vo/vo_{number:03d}_fight/VO_{number:03d}_FIGHT_{line}.wav" if kind == "FIGHT" else
                        f"sound/vo/common/VO_{number:03d}_COM_{line}.wav", wav.read_bytes())
                    if kind == "FIGHT" and int(line) in bs.EXTRA_LINES:
                        rows.append(f"v\t{number}\t1\t{int(line)}\n")
            if r.get("number"):
                rows.append(f"a\t{number}\t1\t{r['number']}\n")
                hidden.add(r["number"])
            print(f"pack outfit {number} <- {reverse}: {sum(1 for x in rows if x.startswith(f'1\t{number}\t'))} files", flush=True)
    arc.close()
    if sum(1 for x in rows if x[0] == "1") > bs.ENGINE_ROWS:
        raise SystemExit(f"more outfit files than skins.c reads ({bs.ENGINE_ROWS})")
    friends = json.loads((GAME / "mods" / "dd2_rp_fighters" / "data" / "characters.json").read_text(encoding="utf-8-sig"))["specs"]
    rows += [f"l\t{s['id']}\n" for s in friends] + bs.voice_rows()
    (pack_dir / "skins.tsv").write_text("".join(rows), encoding="ascii", newline="\n")
    (pack_dir / "chars_pack.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    pack = json.loads((pack_dir / "pack.json").read_text(encoding="utf-8"))
    pack.update(skins="addon/fighter_pack/skins.tsv", hidden=sorted(hidden))   # hidden: off the navigator list (outfits only)
    (pack_dir / "pack.json").write_text(json.dumps(pack, indent=1) + "\n", encoding="utf-8")
    skipped = {str(num) for num, _, rv in bs.CROSS if bs.spec(rv).get("number") in PACK_SKIP}     # our game keeps those outfits
    ours = sorted(x for x in (GAME / "mods" / "skins" / "skins.tsv").read_text(encoding="ascii").splitlines()
                  if x.split("\t")[1] not in skipped)
    print("skins.tsv:", len(rows), "rows,", "SAME as our installed mods/skins/skins.tsv" if sorted("".join(rows).splitlines()) == ours
          else "DIFFERS from our installed mods/skins/skins.tsv")
    return rows


def our_voice_files():
    """{in-game path (lower case): wav} of every fighter voice this project stages for the fighters the author ships (our PR 10):
    the EX / ZERO pack fighters, Misaki 57 / Reverse Kai 61 and the Reverse outfits' own lines (skins/reverse/...)."""
    sys.path.insert(0, str(WORK / "tools" / "voices"))
    import build_skins as bs
    out = {}
    for key, number in pack_fighters():
        folder = WORK / "sets" / "fighters" / key
        mcf.NUMBER = number
        out.update({p.lower(): d for p, d in mcf.voice_files(folder, json.loads((folder / "fighter.json").read_text(encoding="utf-8"))).items()})
    for key, old, new in NEW_FIGHTERS:
        folder = WORK / "sets" / "fighters" / key
        vo, _ = voices(folder, json.loads((folder / "fighter.json").read_text(encoding="utf-8")), old, new)
        out.update({p.lower(): d for p, d in vo.items()})
    for normal, reverse in bs.PAIRS + bs.INGAME + [((num, name), rv) for num, name, rv in bs.CROSS]:
        if reverse not in bs.OUTFIT_VOICES:
            continue
        number = normal[0] if isinstance(normal, tuple) else bs.spec(normal)["number"]
        for wav in sorted((WORK / "sets" / "fighters" / reverse / "voices" / "zero_outfit").glob("VO_000_*.wav")):
            kind, line = wav.stem.split("_")[2:4]
            path = (f"sound/vo/vo_{number:03d}_fight/VO_{number:03d}_FIGHT_{line}.wav" if kind == "FIGHT" else
                    f"sound/vo/common/VO_{number:03d}_COM_{line}.wav")
            out[(bs.OUTFIT_PREFIX + path).lower()] = wav.read_bytes()
    return out


def export_voice_updates(addon_data: Path, author: Path):
    """1.8.7 (user 2026-11-16: "the voice fixes, emi"): the fighters are the author's since DZ-BT12.1.3, so the add-on ships only
    the voice files that differ from their chars.bin (voice_level.py's quieter levels, Emi Sendou's ZERO voice) at the same
    paths, + the lip-sync rows of fighters whose fight lines changed. addon_install.merged_chars puts them over the author's.
    Paths the author does not have are never added. None when nothing differs.
    1.8.10 (user 2026-11-17: "tester packs are only things missing from the main mod!"): the author's voices win, so this ships
    nothing (his DZ-BT12.1.4 has his own levelled copies)."""
    return None
    theirs = {p.lower(): (p, digest) for p, _, _, digest, *_ in        # their paths keep the game's case (VO_048_FIGHT_001.wav)
              json.loads((author / "data" / "chars" / "chars.json").read_text(encoding="utf-8-sig"))["files"]}
    ours = our_voice_files()
    # 1.8.9 (user: "get it under a gig"): the add-on ships merged with the fighter pack, which carries its fighters' voices (and
    # outfit lines) whole, so their updates here were a second copy (6017 files) that would also override the pack's: left out
    in_pack = {n for _, n in pack_fighters()}
    number = lambda path: int(m.group(1)) if (m := re.search(r"vo_(\d{3})_", path)) else None
    changed = {p: d for p, d in sorted(ours.items()) if p in theirs and hashlib.sha256(d).hexdigest() != theirs[p][1]
               and number(p) not in in_pack}
    if not changed:
        return None
    chars_dir = addon_data / "chars"
    chars_dir.mkdir(parents=True, exist_ok=True)
    files, lips, numbers = [], {}, set()
    silent = mcf.silent_wav()
    with open(chars_dir / "chars_voices.bin", "wb") as out:
        for path, data in changed.items():
            files.append([theirs[path][0], out.tell(), len(data), hashlib.sha256(data).hexdigest()])
            out.write(data)
            if path.startswith("sound/vo/vo_") and "_fight/" in path:
                numbers.add(int(path[12:15]))
        for n in sorted(numbers):          # the lip rows of the main look (outfit lines have none, as in pack_skins)
            lip = b"".join(wav_lips(ours[p]) if ours.get(p, silent) != silent else bytes(80)
                           for p in (f"sound/vo/vo_{n:03d}_fight/vo_{n:03d}_fight_{k:03d}.wav" for k in range(1, fanchars.FIGHT_LINES + 1)))
            lips[str(n)] = [out.tell(), len(lip)]
            out.write(lip)
    (chars_dir / "chars_voices.json").write_text(json.dumps({"format": fanchars.EXPORT_FORMAT, "specs": [], "files": files, "lips": lips},
                                                            indent=1) + "\n", encoding="utf-8")
    who = sorted({int(p.split("vo_")[1][:3]) for p in changed if "/vo_" in p})
    print(f"voice updates: {len(changed)} of {len(ours)} voice files differ from the author's (fighters {who}), "
          f"lip rows for {sorted(numbers)}")
    return {"chars": "addon/chars/chars_voices.json", "files": len(changed), "fighters": who}


PACK_README = """VGDD2 EX Fighter Pack {version} (by Tristen)
=============================================
46 fighters for the Vintage tester add-on (1.8.4 or newer): the Vanguard EX characters (63-93) and Reverse versions
(94-99, 110-117, 151), as navigators and deck Fighters, with voices where the games had them.

INSTALL
  1. The author's package folder with the Vintage add-on 1.8.4+ in it (see ADDON-README.txt). Pack 1.1.1 is packed
     smaller: older add-ons cannot read it.
  2. Extract this zip INTO that same folder (it only adds data/addon/fighter_pack/).
  3. Close the game, run install-addon.bat. The pack is unpacked (once), joined with the others and written into the game.
  Disk: about {size_gb} GB for the pack folder + as much again for the joined file (data/addon/chars).
  Add-on updates keep the pack: install it once.
  Remove: delete data/addon/fighter_pack, then run install-addon-full.bat.

OUTFITS (pack 1.1.0, needs add-on 1.8.3 or newer)
  Tetsu, Asaka, Leon, Gouki, Taishi, Naoki, Shingo, Kourin, Suiko, Rekka, Kamui, Kenji and Kai have their Reverse look
  as a second outfit, with its own voice lines. Switch it on Fighter's Note > NAVIGATOR CHANGE or on the deck's
  CHANGE ACCESSORIES > Fighter: put the cursor on the fighter and press F7 or R1 (L1 = back). The choice is kept in
  vgdd2_skins.txt next to VGDD2.exe. Those Reverse fighters are outfits now, so they are no longer on the lists themselves.
  With add-on 1.8.2 the outfits are simply not there (no error).

NOTES
  Plain fighters: no CPU decks.
  Online: pack 1.1.0 players and pack 1.0.0 players do not match; everyone in a room needs the same pack.
  Online: against a player without the pack, do not pick a pack fighter; their game does not have it.
"""


def zip_pack(root: Path, version: str, author: Path):
    """VGDD2-Fighter-Pack-<version>.zip next to root (no top folder: extracted INTO the author's package folder).
    1.1.1: chars_pack.bin ships deduplicated + LZMA-packed (addon_pack.py); install-addon 1.8.4+ unpacks it."""
    import zipfile
    import addon_pack
    pack_dir = root / "data" / "addon" / "fighter_pack"
    packed = addon_pack.pack_bin(str(pack_dir / "chars_pack"), "data/addon/fighter_pack/chars_pack.bin", author / "source")
    pack = json.loads((pack_dir / "pack.json").read_text(encoding="utf-8"))
    pack.update(packed=packed, needs_addon=PACK_NEEDS_ADDON)
    (pack_dir / "pack.json").write_text(json.dumps(pack, indent=1) + "\n", encoding="utf-8")
    (root / "FIGHTER-PACK-README.txt").write_text(PACK_README.format(
        version=version, size_gb=f"{next(iter(packed.values()))['size'] / 1e9:.1f}"), encoding="utf-8")
    zpath = root.parent / f"VGDD2-Fighter-Pack-{version}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in sorted(root.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(root), zipfile.ZIP_STORED if f.suffix in (".xz", ".flac") else zipfile.ZIP_DEFLATED)
    print(f"fighter pack -> {zpath} ({zpath.stat().st_size / 1e9:.2f} GB)")
    return zpath


if __name__ == "__main__":
    if sys.argv[1:2] == ["pack"]:           # addon_fighters.py pack OUT_ROOT VERSION AUTHOR_PACKAGE_DIR: export + zip the pack
        root, version = Path(sys.argv[2]), sys.argv[3]
        export_pack(root / "data" / "addon" / "fighter_pack", version)
        pack_skins(root / "data" / "addon" / "fighter_pack")
        keep_changed(root / "data" / "addon" / "fighter_pack", Path(sys.argv[4]))
        export_ace(root / "data" / "addon" / "fighter_pack")
        zip_pack(root, version, Path(sys.argv[4]))
    elif sys.argv[1:2] == ["skins"]:        # addon_fighters.py skins OUT_ROOT VERSION AUTHOR_PACKAGE_DIR: outfits onto a copy of an export
        root, version = Path(sys.argv[2]), sys.argv[3]
        pack_dir = root / "data" / "addon" / "fighter_pack"
        pack_skins(pack_dir)
        pack = json.loads((pack_dir / "pack.json").read_text(encoding="utf-8"))
        (pack_dir / "pack.json").write_text(json.dumps(dict(pack, version=version), indent=1) + "\n", encoding="utf-8")
        zip_pack(root, version, Path(sys.argv[4]))
    else:
        export_fighters(Path(sys.argv[1]))
