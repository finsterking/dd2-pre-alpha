"""Fighter skins, trial (2026-11-13): a fan fighter with a Reverse version gets that art as a second outfit, picked in the launcher
(modloader/Launch-Set-Mods.ps1, "S. Skins"). Voices stay the normal fighter's (each Reverse version uses the same voices today).

Each outfit is a small asset package holding all the art files of the NORMAL fighter's number (make_custom_fighter.art_files):
  mods/skins/lib/NNN_default/assets.lpkg(.0)   art_files() on the normal set (= the ex_fighters rows)
  mods/skins/lib/NNN_reverse/assets.lpkg(.0)   art_files() on the Reverse set (sets/fighters/rv_*) at number NNN
  mods/skins/active/NNN/                       the chosen one (a file copy; outfit.txt names it), mounted by build_presets.py
  mods/skins/skins.json                        the list the launcher shows
  mods/skins/reverse/assets.lpkg + skins.tsv   engine v10.6.151+ (skins.c): every Reverse outfit at "skins/reverse/<path>"; the
                                               engine reads that file instead of <path> while modloader/skins.txt says "NN 1"
mods/ex_fighters/assets.lpkg loses those numbers' art rows (index only, the payload keeps dead bytes), so each path lives in one
package. Never give mods/skins a mod.json: build_presets.groups() would make it a mod switch.
Known limit: the CPU-list plate face and navigator picture are one shared sheet (make_cpu_plate.py): they keep the default outfit.

python -E -X utf8 build_skins.py build      lib packages + mods/ex_fighters/assets.lpkg.skins (the stripped index, not used yet)
python -E -X utf8 build_skins.py install    game closed: swap in the stripped index, fill active/, quick_install --changed ex_fighters
build_ex_fighters.py runs "build" and, once installed, "strip" (its rebuild brings the art rows back).
"""
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
import build_mod_lpkg as lpkgw  # noqa: E402
import make_custom_fighter as mcf  # noqa: E402
import make_mod  # noqa: E402
import voice_level  # noqa: E402
sys.path.insert(0, str(HERE.parent / "voices"))
import apply_zero_vomap as zv  # noqa: E402

GAME = HERE.parents[2]
WORK = HERE.parents[1]
EX = GAME / "Modding Stuff" / "source" / "mods" / "ex_fighters"
SKINS = GAME / "Modding Stuff" / "source" / "mods" / "skins"
STRIPPED = EX / "assets.lpkg.skins"
OUTFIT_PREFIX = "skins/reverse/"     # outfit 1; engine skins.c reads skins.tsv: outfit, fighter, full, stem, outfit's full hash
# normal set key, Reverse set key (build_ex_fighters.FIGHTERS); Misaki 57 / 96 and Kai 49 / 61 live in mod fighters: not in the trial
PAIRS = [("ex_tetsu_shinjou", "rv_tetsu_shinjou"), ("ex_asaka_narumi", "rv_asaka_narumi"), ("ex_leon_soryu", "rv_leon_soryu"),
         ("ex_gouki_daimonji", "rv_gouki_daimonji"), ("ex_taishi_miwa", "rv_taishi_miwa"), ("ex_naoki_ishida", "rv_naoki_ishida"),
         ("ex_shingo_komoi", "rv_shingo_komoi"), ("ex_kourin_tatsunagi", "rv_kourin_tatsunagi"),
         ("ex_suiko_tatsunagi", "rv_suiko_tatsunagi"), ("ex_rekka_tatsunagi", "rv_rekka_tatsunagi"),
         # 2026-11-16 (user): normal Christopher Lo 120 and normal Takuto 153 back as fighters, their Reverse sets their outfits
         ("zero_christopher_lo", "rv_christopher_lo"), ("zero_takuto_tatsunagi", "rv_takuto_tatsunagi")]
# ("zero_christopher_lo", "rv_christopher_lo") left 2026-11-14 with the parked ZERO fighters: Reverse Christopher Lo 94 is a plain fighter
# outfits the engine switches in game only (2026-11-13): no launcher packages (lib / active), the fighter's own rows stay in its mod
# and the engine reads skins/reverse/<path> instead while the outfit is on. A Reverse set without a fighter number (Kamui: a ZERO
# skin, zero_skin_set.py) has no character of its own, so the lists show the new face only after they are opened again.
INGAME = [("ex_kamui_katsuragi", "rv_kamui_katsuragi"), ("ex_kenji_mitsusada", "rv_koutei")]
# in-game outfits of mod fighters' Dear Days 1 ports (2026-11-14): (number, name, Reverse set). Those fighters are drawn with their
# own layout line (mods/fighters/data/characters.json "layout"), the outfit sets with layout 1: engine 10.6.160 lays a fighter in an
# outfit out with the outfit character's line (Reverse Kai 61, Link Joker Aichi 152). Their sets have no fighter number of the port.
CROSS = [(49, "Toshiki Kai", "kai_reverse"), (48, "Aichi Sendou", "lj_aichi_sendou"),
         # 2026-11-16 user: "make season 3 misaki a skin instead of her own fighter": Misaki 57's outfit; both speak with Misaki's
         # lines (96's voice folder is 57's misaki_tokura, so no OUTFIT_VOICES entry is needed)
         (57, "Misaki Tokura", "rv_misaki_tokura_season_3")]
# the outfit's own voice lines (user 2026-11-13: "make sure all their voices are in too"): Reverse set -> ZERO character folder, the
# skin that is its Reverse version (seen on the contact sheets, notes/tools_ports/fighter_skins_20261113.md). Only the lines that
# skin itself has (apply_zero_vomap own_only) replace the fighter's; every other line stays the fighter's own. The mouth timing
# table is the fighter's, so the lips follow the normal line's length. The VOICE skin number is not always the picture's
# (Suiko: Reverse picture 005, Reverse lines 004); each was checked by its line texts on 2026-11-13.
OUTFIT_VOICES = {"rv_kamui_katsuragi": ("104 Kamui Katsuragi", "006"), "rv_koutei": ("111 Kenji Mitsusada", "004"),
                 "rv_tetsu_shinjou": ("113 Tetsu Shinjou", "004"), "rv_asaka_narumi": ("114 Asaka Narumi", "004"),
                 "rv_christopher_lo": ("117 Christopher Lo", "004"), "rv_rekka_tatsunagi": ("119 Rekka Tatsunagi", "005"),
                 "rv_taishi_miwa": ("202 Taishi Miwa", "007"), "rv_kourin_tatsunagi": ("203 Kourin Tatsunagi", "007"),
                 "rv_suiko_tatsunagi": ("204 Suiko Tatsunagi", "004"), "rv_shingo_komoi": ("215 Shingo Komoi", "002"),
                 "rv_gouki_daimonji": ("Other unnamed/109", "003"),
                 "rv_leon_soryu": ("116 Leon Soryu", "002"), "rv_naoki_ishida": ("214 Naoki Ishida", "002"),
                 "rv_takuto_tatsunagi": ("Other unnamed/118", "003"),   # 2026-11-16: Star-vader lines (normal Takuto = 002)
                 # 2026-11-14 by the line texts: Kai 007 "I acquired a new power", Aichi 009 "With the power of the Dark Invincible"
                 "kai_reverse": ("102 Toshiki Kai", "007"), "lj_aichi_sendou": ("101 Aichi Sendou", "009")}
ENGINE_ROWS = 4096                   # skins.c SK_MAX_ROWS (engine 10.6.160)
EXTRA_LINES = range(136, 148)        # voice files with no game moment: engine 10.6.160 plays the ones a "v" row names


def voice_rows():
    """engine 10.6.160 "v <fighter> 0 <line>": a fighter whose set holds a real voice file 136-147 (apply_zero_vomap writes only the
    cues a skin has; a missing one is a silent placeholder in the mod, and the engine keeps the game's line or none then)."""
    rows = []
    for f in sorted((WORK / "sets" / "fighters").glob("*/fighter.json")):
        s = json.loads(f.read_text(encoding="utf-8"))
        if s.get("number") and s.get("voice_dir") and s.get("mod") in ("ex_fighters", "dd2_rp_fighters"):  # ZERO-voiced (friends: 2026-11-16 fill)
            rows += [f"v\t{s['number']}\t0\t{line}\n" for line in EXTRA_LINES
                     if any(not silent(w) for w in (f.parent / s["voice_dir"]).glob(f"VO_???_FIGHT_{line:03d}.wav"))]
    return rows


def silent(wav):
    """EX sets stage every line 1-147; past the EX lines they are all-zero placeholders (2026-11-14: 4844 bytes, peak 0)"""
    import array
    import wave
    with wave.open(str(wav)) as w:
        samples = array.array("h", w.readframes(w.getnframes())) if w.getsampwidth() == 2 else None
    return samples is not None and not any(samples)


def spec(key):
    return json.loads((WORK / "sets" / "fighters" / key / "fighter.json").read_text(encoding="utf-8"))


def installed():
    return any(SKINS.glob("active/*/assets.lpkg"))


def read_index(path):
    raw = make_mod.lcd1_unpack(path.read_bytes())
    magic, version, count, parts = lpkgw.LCAC_HEADER.unpack_from(raw)
    rows = [lpkgw.LCAC_RECORD.unpack_from(raw, 16 + 32 * n) for n in range(count)]
    return version, parts, rows


def write_package(out, files):
    """files: {(h1, h2): payload}"""
    out.mkdir(parents=True, exist_ok=True)
    stream = make_mod.AssetStream(out)
    for (h1, h2), data in files.items():
        stream.add(h1, h2, data)
    return stream.close()


def stripped_index(skinned):
    """mods/ex_fighters' index without the skinned hashes -> bytes (lcd1)."""
    version, parts, rows = read_index(EX / "assets.lpkg")
    keep = [r for r in rows if (r[0], r[1]) not in skinned]
    return lpkgw.lcd1(lpkgw.LCAC_HEADER.pack(b"LCAC", version, len(keep), parts) + b"".join(lpkgw.LCAC_RECORD.pack(*r) for r in keep), 6), \
        len(rows) - len(keep)


def build():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    mcf.modtool.set_home(tempfile.mkdtemp(prefix="skins_"), str(GAME))
    arc = mcf.modtool.Archive(mcf.modtool.APP_DIR)
    catalogue, skinned, rows = [], set(), []
    (SKINS / "reverse").mkdir(parents=True, exist_ok=True)
    ingame = make_mod.AssetStream(SKINS / "reverse")     # every Reverse outfit at skins/reverse/<path>: the engine's in-game switch
    fighters_index = None
    for normal, reverse in PAIRS + INGAME + [((num, name), rv) for num, name, rv in CROSS]:
        cross = isinstance(normal, tuple)
        n, r = ({"number": normal[0], "name": {"en": normal[1]}} if cross else spec(normal)), spec(reverse)
        number = n["number"]
        if not cross and n.get("layout_from", 1) != r.get("layout_from", 1):
            sys.exit(f"{normal} / {reverse}: layout_from differs (the engine's list line takes the normal fighter's)")
        mcf.NUMBER = number                      # art_files names every path by mcf.NUMBER
        folder = WORK / "sets" / "fighters" / reverse
        main_art = mcf.Image.open(folder / "main.png").convert("RGBA")
        art = mcf.art_files(arc, folder, r, main_art, main_art.crop(tuple(r["face_box"])))
        rv = {tuple(make_mod.path_hash(p.lower())): d for p, d in art.items()}
        if cross:      # the redirect runs on the path hash, so the outfit's file is found even where the port has none
            if fighters_index is None:
                fighters_index = {(a, b) for a, b, *_ in read_index(GAME / "Modding Stuff" / "source" / "mods" / "fighters" / "assets.lpkg")[2]}
            missing = [p for p in art if tuple(make_mod.path_hash(p.lower())) not in fighters_index]
            if missing:
                print(number, "outfit only (mod fighters has none):", missing)
        for p, d in art.items():
            full, stem = make_mod.path_hash(p.lower())
            alt, alt_stem = make_mod.path_hash(OUTFIT_PREFIX + p.lower())
            assert alt_stem == stem
            ingame.add(alt, alt_stem, d)
            rows.append(f"1\t{number}\t{full:08x}\t{stem:08x}\t{alt:08x}\n")
        if reverse in OUTFIT_VOICES:
            character, skin = OUTFIT_VOICES[reverse]
            staged = folder / "voices" / "zero_outfit"
            for old in staged.glob("VO_*.wav"):
                old.unlink()
            lines = zv.build(zv.ZERO / character, staged, skin, own_only=True)
            leveled, g = voice_level.level({w: w.read_bytes() for w in staged.glob("VO_000_*.wav")})
            for wav in sorted(leveled):
                kind, line = wav.stem.split("_")[2:4]
                p = (f"sound/vo/vo_{number:03d}_fight/VO_{number:03d}_FIGHT_{line}.wav" if kind == "FIGHT" else
                     f"sound/vo/common/VO_{number:03d}_COM_{line}.wav")
                full, stem = make_mod.path_hash(p.lower())
                alt, alt_stem = make_mod.path_hash(OUTFIT_PREFIX + p.lower())
                assert alt_stem == stem
                ingame.add(alt, alt_stem, leveled[wav])
                rows.append(f"1\t{number}\t{full:08x}\t{stem:08x}\t{alt:08x}\n")
                if kind == "FIGHT" and int(line) in EXTRA_LINES:
                    rows.append(f"v\t{number}\t1\t{int(line)}\n")
            print(number, "outfit voice:", lines, "lines of", character, "skin", skin, f"{g:+.1f} dB")
        if r.get("number"):
            rows.append(f"a\t{number}\t1\t{r['number']}\n")      # the navigator list draws Reverse's own pictures for outfit 1
        del art, main_art
        if cross or (normal, reverse) in INGAME:
            print(number, "in-game outfit:", len(rv), "files from", reverse)
            catalogue.append({"number": number, "name": n["name"]["en"],
                              "outfits": [{"id": "default", "label": "Default"}, {"id": "reverse", "label": "Reverse"}]})
            continue
        default = SKINS / "lib" / f"{number:03d}_default"
        # the default outfit from the normal set with the same art_files (byte-equal to mods/ex_fighters' rows, checked on 66;
        # 2026-11-13 also takes make_custom_fighter's 100+ fix, which the package's own rows of 120 lacked)
        nfolder = WORK / "sets" / "fighters" / normal
        nmain = mcf.Image.open(nfolder / "main.png").convert("RGBA")
        nart = mcf.art_files(arc, nfolder, n, nmain, nmain.crop(tuple(n["face_box"])))
        print(number, "default:", write_package(default, {tuple(make_mod.path_hash(p.lower())): d for p, d in nart.items()}), "files from", normal)
        del nart, nmain
        _, _, old = read_index(default / "assets.lpkg")
        if {(a, b) for a, b, *_ in old} != set(rv):
            sys.exit(f"{number}: default and reverse packages hold different paths")
        print(number, "reverse:", write_package(SKINS / "lib" / f"{number:03d}_reverse", rv), "files from", reverse)
        del rv
        skinned |= {(a, b) for a, b, *_ in old}
        catalogue.append({"number": number, "name": n["name"]["en"],
                          "outfits": [{"id": "default", "label": "Default"}, {"id": "reverse", "label": "Reverse"}]})
    data, dropped = stripped_index(skinned)
    lpkgw.atomic_write(STRIPPED, data)
    _, _, rows_kept = read_index(STRIPPED)
    if {(a, b) for a, b, *_ in rows_kept} & skinned:
        sys.exit("stripped index still holds skinned rows")
    print(STRIPPED.name, ":", dropped, "rows dropped,", len(rows_kept), "kept")
    print("in-game outfits:", ingame.close(), "files in mods/skins/reverse")
    if sum(1 for row in rows if row[0] == "1") > ENGINE_ROWS:
        sys.exit(f"{len(rows)} file rows: more than the engine reads ({ENGINE_ROWS}, skins.c SK_MAX_ROWS)")
    # engine 10.6.157: the deck Fighter list (by number) shows these last, as build_ex_fighters.friends_last does for the navigator
    friends = json.loads((GAME / "Modding Stuff" / "source" / "mods" / "dd2_rp_fighters" / "data" / "characters.json").read_text(encoding="utf-8-sig"))["specs"]
    rows += [f"l\t{s['id']}\n" for s in friends]
    rows += voice_rows()
    (SKINS / "skins.tsv").write_text("".join(rows), encoding="ascii", newline="\n")
    (SKINS / "skins.json").write_text(json.dumps({"fighters": catalogue}, indent=2) + "\n", encoding="utf-8")
    # a rebuilt outfit replaces the active copy of it; a new pair gets its default one (2026-11-16: Takuto 153 had none, and with his
    # rows stripped from ex_fighters the game read an unloaded texture on NAVIGATOR CHANGE and crashed)
    for f in catalogue:
        if not (SKINS / "lib" / f"{f['number']:03d}_default").exists():
            continue                                          # in-game outfits: the art stays in the fighter's own mod
        chosen = SKINS / "active" / f"{f['number']:03d}" / "outfit.txt"
        activate(f["number"], chosen.read_text().strip() if chosen.exists() else "default")


def activate(number, outfit):
    """The launcher does the same in PowerShell (Set-Skin): payload first, index last, each through a temp file."""
    src, dst = SKINS / "lib" / f"{number:03d}_{outfit}", SKINS / "active" / f"{number:03d}"
    dst.mkdir(parents=True, exist_ok=True)
    for name in ("assets.lpkg.0", "assets.lpkg", ):
        shutil.copyfile(src / name, dst / (name + ".tmp"))
        (dst / (name + ".tmp")).replace(dst / name)
    (dst / "outfit.txt").write_text(outfit + "\n", encoding="ascii")


def strip():
    """After build_ex_fighters rebuilt the package: swap in the stripped index (only once the skins are installed)."""
    if not installed():
        return print("skins not installed: mods/ex_fighters keeps every art row")
    if not STRIPPED.exists():
        return print("mods/ex_fighters/assets.lpkg is already stripped")
    shutil.copyfile(EX / "assets.lpkg", EX / "assets.lpkg.full")     # undo = rename this back; matches the current payload
    STRIPPED.replace(EX / "assets.lpkg")
    print("mods/ex_fighters/assets.lpkg: skinned art rows dropped")


def hide():
    """The paired Reverse fighters leave the navigator list (user 2026-11-13: "since they're skins we don't need them on the list
    either"): their rows go from mods/ex_fighters' fighters_note. They stay fighters (CPU list, and the navigator draws their
    pictures for a fighter in outfit 1). build_ex_fighters.py runs this after friends_last (its rebuild brings the rows back)."""
    import tbb
    hidden = {spec(reverse)["number"] for _, reverse in PAIRS + INGAME if spec(reverse).get("number")}
    # Reverse Kai 61 too: ex_fighters' note is the one in use (last in the chain) and holds every fighter; mod fighters' own note
    # keeps 61, so with ex_fighters off (no outfits) he is still there
    hidden |= {spec(rv)["number"] for _, _, rv in CROSS}
    path = EX / "resources" / mcf.fanchars.FIGHTERS_NOTE
    note = tbb.Tbb(path.read_bytes())
    rows = note.sections[0].rows
    before = len(rows)
    keep = [r for r in rows if struct.unpack_from("<I", r)[0] & 0xFFFF not in hidden]
    note.sections[0].rows[:] = keep
    path.write_bytes(note.build())
    print("navigator list:", before - len(keep), "Reverse fighters hidden", sorted(hidden))


def install():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    if not STRIPPED.exists():
        sys.exit("run build first")
    backup = WORK / "output" / "backups" / f"before_skins_{time.strftime('%Y%m%d_%H%M%S')}"
    backup.mkdir(parents=True)
    shutil.copyfile(EX / "assets.lpkg", backup / "ex_fighters_assets.lpkg")
    print("backup", backup)
    for f in json.loads((SKINS / "skins.json").read_text(encoding="utf-8"))["fighters"]:
        activate(f["number"], "default")       # the other outfits are the engine's (skins.c, modloader/skins.txt)
    # presets first: if quick_install fails, ex_fighters still holds every art row (the extra mounts only repeat the same paths)
    subprocess.run([sys.executable, "-E", "-X", "utf8", "quick_install.py", "--changed", "ex_fighters"], cwd=HERE, check=True)
    strip()


if __name__ == "__main__":
    {"build": build, "strip": strip, "hide": hide, "install": install}[sys.argv[1]]()
