"""Everything for mod ex_fighters (Vanguard EX / ZERO characters as fighters 63-99), then install. The game must be closed.
Its tables start as a copy of dd2_rp_fighters' (make_custom_fighter.CHAIN), so re-run this after build_rp_fighters.py.
source_art (art_src + fighter.json + pages) -> make_custom_fighter -> CPU plates -> text fixes -> quick_install.
Needs engine v10.6.148+ (numbers 63-99 / 110-199, navigator lists 256, extra voice groups 116-127, mods/ex_fighters/fanchars.txt).

python -E -X utf8 build_ex_fighters.py [--no-install]
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = [sys.executable, "-E", "-X", "utf8"]

# key, game (ex / zero / png), source (EX character number / ZERO character folder / picture), number, voices -- in number order.
# voices: DD2-named WAVs relative to the set folder, or "zero:<ZERO Voices folder name>[:skin]" (apply_zero_vomap.py writes them into
# the set's voices/DD2 first), or None (silent).
# spec: fighter.json values set before source_art.py runs: "name" (pictures carry none), "source_eyes" (eyes set by hand where the
# eye finder misses: glasses, hair over the eyes; source-picture coordinates, checked on output/fighter_examples/batch).
FIGHTERS = [
    ("ex_katsumi_morikawa", "ex", "15", 63, "../katsumi_morikawa/voices/DD2", {}),
    ('ex_izuru_shido', 'ex', '1', 64, '../izuru_shido/voices/DD2', {}),
    ('ex_kamui_katsuragi', 'ex', '4', 65, '../kamui_katsuragi/voices/DD2', {}),
    ('ex_tetsu_shinjou', 'ex', '7', 66, '../tetsu_shinjou/voices/DD2', {}),
    ('ex_asaka_narumi', 'ex', '8', 67, '../asaka_narumi/voices/DD2', {}),
    ('ex_kyou_yahagi', 'ex', '9', 68, '../kyou_yahagi/voices/DD2', {"source_eyes": [[920, 392], [1014, 390]]}),
    ('ex_leon_soryu', 'ex', '10', 69, '../leon_soryu/voices/DD2', {}),
    ('ex_gouki_daimonji', 'ex', '11', 70, '../gouki_daimonji/voices/DD2', {}),
    ('ex_nagisa_daimonji', 'ex', '12', 71, '../nagisa_daimonji/voices/DD2', {}),
    ('ex_kenji_mitsusada', 'ex', '13', 72, '../kenji_mitsusada/voices/DD2', {}),
    ('ex_taishi_miwa', 'ex', '14', 73, '../taishi_miwa/voices/DD2', {}),
    ('ex_kouji_ibuki', 'ex', '16', 74, '../kouji_ibuki/voices/DD2', {"source_eyes": [[902, 262], [1002, 257]]}),
    ('ex_naoki_ishida', 'ex', '17', 75, '../naoki_ishida/voices/DD2', {}),
    ('ex_shingo_komoi', 'ex', '18', 76, '../shingo_komoi/voices/DD2', {}),
    ('ex_tatewaki_naito', 'ex', '19', 77, '../tatewaki_naito/voices/DD2', {}),
    ('ex_itsuki_suwabe', 'ex', '20', 78, '../itsuki_suwabe/voices/DD2', {"source_eyes": [[908, 247], [1009, 245]]}),
    ('ex_maki_nagashiro', 'ex', '21', 79, '../maki_nagashiro/voices/DD2', {}),
    ('ex_eru_nakagami', 'ex', '22', 80, '../eru_nakagami/voices/DD2', {"source_eyes": [[913, 253], [993, 248]]}),
    ('ex_kourin_tatsunagi', 'ex', '23', 81, '../kourin_tatsunagi/voices/DD2', {"source_eyes": [[899, 321], [999, 319]]}),
    ('ex_suiko_tatsunagi', 'ex', '24', 82, '../suiko_tatsunagi/voices/DD2', {"source_eyes": [[908, 221], [1006, 219]]}),
    ('ex_rekka_tatsunagi', 'ex', '25', 83, '../rekka_tatsunagi/voices/DD2', {}),
    ('ex_emi_sendou', 'ex', '26', 84, 'zero:108 Emi Sendou', {}),      # user 2026-11-16: her ZERO voices, not EX
    ('ex_mamoru_anjou', 'ex', '27', 85, '../mamoru_anjou/voices/DD2', {}),
    ('ex_kazumi_onimaru', 'ex', '28', 86, '../kazumi_onimaru/voices/DD2', {}),
    ('ex_berno_fahrenheit', 'ex', '29', 87, '../berno_fahrenheit/voices/DD2', {"source_eyes": [[906, 256], [1002, 250]]}),
    ('ex_souma_aisen', 'ex', '30', 88, '../souma_aisen/voices/DD2', {}),
    ('ex_shiyuri_aisen', 'ex', '31', 89, '../shiyuri_aisen/voices/DD2', {}),
    ('ex_nayuta_otonashi', 'ex', '34', 90, '../nayuta_otonashi/voices/DD2', {"source_eyes": [[910, 421], [1000, 423]]}),
    ('ex_shigi_otonashi', 'ex', '35', 91, '../shigi_otonashi/voices/DD2', {"source_eyes": [[902, 422], [995, 429]]}),
    ('ex_shin_nitta', 'ex', '36', 92, '../shin_nitta/voices/DD2', {}),
    ('ex_minami_kawanami', 'ex', '37', 93, '../minami_kawanami/voices/DD2', {"source_eyes": [[900, 347], [974, 347]]}),
    ('rv_christopher_lo', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\chris reverse_HD.png', 94, 'zero:117 Christopher Lo', {"name": {"en": "Reverse Christopher Lo", "jp": "Reverse Christopher Lo"}, "source_eyes": [[953, 697], [1105, 699]]}),
    ('rv_leon_soryu', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\leon reverseHD.png', 95, '../leon_soryu/voices/DD2', {"name": {"en": "Reverse Leon Soryu", "jp": "Reverse Leon Soryu"}, "source_eyes": [[992, 660], [1128, 708]]}),
    ('rv_misaki_tokura_season_3', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\misaki season 3 HD.png', 96, '../misaki_tokura/voices/DD2', {"name": {"en": "Misaki Tokura (Season 3)", "jp": "Misaki Tokura (Season 3)"}, "source_eyes": [[1065, 671], [1203, 679]]}),
    ('rv_taishi_miwa', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\miwa reverse_HD.png', 97, '../taishi_miwa/voices/DD2', {"name": {"en": "Reverse Taishi Miwa", "jp": "Reverse Taishi Miwa"}}),
    ('rv_naoki_ishida', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\noaki rverse_HD.png', 98, '../naoki_ishida/voices/DD2', {"name": {"en": "Reverse Naoki Ishida", "jp": "Reverse Naoki Ishida"}, "source_eyes": [[750, 739], [875, 739]]}),
    ('rv_rekka_tatsunagi', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\rekka revrese HD.png', 99, '../rekka_tatsunagi/voices/DD2', {"name": {"en": "Reverse Rekka Tatsunagi", "jp": "Reverse Rekka Tatsunagi"}}),
    ('rv_asaka_narumi', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\reverse asakaHD.png', 110, '../asaka_narumi/voices/DD2', {"name": {"en": "Reverse Asaka Narumi", "jp": "Reverse Asaka Narumi"}}),
    ('rv_gouki_daimonji', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\Reverse gouki HD.png', 111, '../gouki_daimonji/voices/DD2', {"name": {"en": "Reverse Gouki Daimonji", "jp": "Reverse Gouki Daimonji"}}),
    ('rv_kourin_tatsunagi', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\reverse kourin_HD.png', 112, '../kourin_tatsunagi/voices/DD2', {"name": {"en": "Reverse Kourin Tatsunagi", "jp": "Reverse Kourin Tatsunagi"}, "source_eyes": [[1023, 665], [1204, 677]]}),
    ('rv_koutei', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\reverse koutei HD.png', 113, None, {"name": {"en": "Reverse Koutei", "jp": "Reverse Koutei"}}),
    ('rv_shingo_komoi', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\reverse shingo_HD.png', 114, '../shingo_komoi/voices/DD2', {"name": {"en": "Reverse Shingo Komoi", "jp": "Reverse Shingo Komoi"}, "source_eyes": [[884, 761], [1054, 757]]}),
    ('rv_takuto_tatsunagi', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\reverse takuto HD.png', 115, "zero:Other unnamed/118:003", {"name": {"en": "Reverse Takuto Tatsunagi", "jp": "Reverse Takuto Tatsunagi"}, "source_eyes": [[991, 700], [1138, 710]]}),
    ('rv_tetsu_shinjou', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\reverse tetsu HD.png', 116, '../tetsu_shinjou/voices/DD2', {"name": {"en": "Reverse Tetsu Shinjou", "jp": "Reverse Tetsu Shinjou"}}),
    ('rv_suiko_tatsunagi', 'png', 'B:\\Cardfight Vanguard\\Hd Cardfight logos\\Reverse Fighter Skins HD\\suiko reverse HD.png', 117, '../suiko_tatsunagi/voices/DD2', {"name": {"en": "Reverse Suiko Tatsunagi", "jp": "Reverse Suiko Tatsunagi"}}),
    # 2026-11-13: outfits that had no fighter of their own (the lists flip a face by drawing the outfit's character, skins.c alias):
    # ZERO fighters 118-150 parked 2026-11-14 (user): B:\Cardfight Vanguard\ZERO fighters (parked)\README_PARKED.md
    # 2026-11-16 (user: "add back normal Christopher Lo, no point of his reverse skin without his normal one"): back from the
    # parked sets, Reverse Christopher Lo 94 his outfit again (build_skins.PAIRS); its old source path moved, the built set is kept
    ('zero_christopher_lo', 'zero', 'B:\\Cardfight Vanguard\\Cardfight Vanguard Zero\\Vanguard ZERO\\Characters\\117 Christopher Lo', 120, 'zero:117 Christopher Lo', {}),
    # hidden fighters like the other Reverse ones. game "set" = the set is made by zero_skin_set.py (a ZERO skin), not by source_art.
    ('rv_kamui_katsuragi', 'set', None, 151, 'zero:104 Kamui Katsuragi:006', {}),
    ('lj_aichi_sendou', 'set', None, 152, 'zero:101 Aichi Sendou:009', {}),
    # 2026-11-16 (user: "also normal takuto"): ZERO 118 skin 002 (zero_skin_set.py, eyes by hand), Reverse Takuto 115 his outfit
    ('zero_takuto_tatsunagi', 'set', None, 153, 'zero:Other unnamed/118:002', {}),
]


def run(*cmd):
    print(">", *cmd, flush=True)
    r = subprocess.run([*PY, *cmd], cwd=HERE)
    if r.returncode:
        raise SystemExit(r.returncode)


def zero_voices(key, spec):
    """'zero:113 Tetsu Shinjou:002' -> that ZERO character's lines (skin 002, gaps from 001) in sets/fighters/KEY/voices/DD2."""
    sys.path.insert(0, str(HERE.parent / "voices"))
    import apply_zero_vomap as zv
    _, name, *skin = spec.split(":")
    out = HERE.parents[1] / "sets" / "fighters" / key / "voices" / "DD2"
    for old in out.glob("VO_*.wav"):
        old.unlink()
    print(key, zv.build(zv.ZERO / name, out, skin[0] if skin else "001"), "ZERO lines")
    return "voices/DD2"


def fill_ex_voices():
    """EX voice folders (shared by an EX fighter and its Reverse picture): silent lines take the ZERO character's line when ZERO has
    the same character (skin 001), then a fitting line of their own (apply_zero_vomap.fill). Writes only empty lines."""
    sys.path.insert(0, str(HERE.parent / "voices"))
    import apply_zero_vomap as zv
    zero = {d.name[4:].lower().replace(" ", "_"): d for d in zv.ZERO.iterdir() if d.name[:3].isdigit()}
    zero["gouki_daimonji"] = zv.ZERO / "Other unnamed" / "109"
    zero["katsumi_morikawa"] = zv.ZERO / "Other unnamed" / "201"      # 2026-11-16: "この森川勝美が" (his own lines)
    for name in sorted({v.split("/")[1] for *_, v, _ in FIGHTERS if v and v.startswith("../")}):
        out = HERE.parents[1] / "sets" / "fighters" / name / "voices" / "DD2"
        print(name, zv.fill(out, zero.get(name)), "empty lines filled", "from ZERO " + zero[name].name if name in zero else "")


OTHER_NUMBERS = (47, 48, 49, 50, 57, 61)    # fan fighters of the fighters mod (Dear Days 1 ports, Misaki, Reverse Kai)


def ace_voices(fighters=None):
    """Unit ride lines (user 2026-11-16: "everyone with their ace lines for when people ride those units"): the ZERO line naming a
    unit becomes fight line 148+ of every fighter of that character (unit_ride_lines.py), after the ZERO / fill passes rewrote the
    folders. fighter.json gets "fight_lines" (how many lines make_custom_fighter registers) and "ace_lines" (ace_table's rows)."""
    sys.path.insert(0, str(HERE.parent / "voices"))
    import apply_zero_vomap as zv
    import unit_ride_lines as url
    ace = url.ace_lines()
    for key, number in fighters or [(f[0], f[3]) for f in FIGHTERS]:
        f = HERE.parents[1] / "sets" / "fighters" / key / "fighter.json"
        spec = json.loads(f.read_text(encoding="utf-8"))
        spec.pop("fight_lines", None), spec.pop("ace_lines", None)
        if number in ace and spec.get("voice_dir"):
            lines, rows = ace[number]
            out = f.parent / spec["voice_dir"]
            for line, ogg in lines:
                zv.convert(ogg, out / f"VO_000_FIGHT_{line:03d}.wav")
            spec["fight_lines"] = max(line for line, _ in lines)
            spec["ace_lines"] = [[kind, cards, voices] for kind, cards, voices in rows]
            print(key, len(lines), "unit ride lines", flush=True)
        f.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if fighters is None:                 # ex_fighters also carries the fighters mod's ones (make_custom_fighter.other_fighters_lines)
        others = HERE.parents[1] / "sets" / "fighters" / "_ace_others"
        shutil.rmtree(others, ignore_errors=True)
        out = {}
        for n in OTHER_NUMBERS:
            if n in ace:
                lines, rows = ace[n]
                (others / str(n)).mkdir(parents=True, exist_ok=True)
                for line, ogg in lines:
                    zv.convert(ogg, others / str(n) / f"VO_000_FIGHT_{line:03d}.wav")
                out[str(n)] = {"lines": [line for line, _ in lines], "rows": [[k, c, v] for k, c, v in rows]}
                print("fighter", n, len(lines), "unit ride lines (carried by ex_fighters)", flush=True)
        others.mkdir(parents=True, exist_ok=True)
        (others / "ace_others.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def ace_table(mod="ex_fighters", fighters=None):
    """fight_cardlink.tbb section 2 (UniqueVoice, 44-byte rows: character, event kind, sub -1, 5 card ids, 4 voice ids): the game looks
    a side's rows up when it speaks a ride (kind 13) or stride (49) line and plays the row's voice for a listed card (0x140114510).
    Voice id = the fighter's fight key - 0x1000000 + line index (engine fan_char fight_key 0x10000000 + (n - 47) * 0x100).
    make_custom_fighter copied the table from dd2_rp_fighters (build_presets.FIGHTERS_ORDER): the rows go on top of it."""
    import struct
    sys.path[:0] = [str(HERE.parent / "donor_modtool")]
    import tbb
    path = HERE.parents[2] / "Modding Stuff" / "source" / "mods" / mod / "resources" / "table" / "fight" / "fight_cardlink" / "fight_cardlink.tbb"
    t = tbb.Tbb(path.read_bytes())
    rows = t.sections[2].rows
    added = 0
    lists = [(number, json.loads((HERE.parents[1] / "sets" / "fighters" / key / "fighter.json").read_text(encoding="utf-8"))
              .get("ace_lines", [])) for key, number in fighters or [(f[0], f[3]) for f in FIGHTERS]]
    others = HERE.parents[1] / "sets" / "fighters" / "_ace_others" / "ace_others.json"
    if fighters is None and others.exists():      # the fighters mod's fighters (ace_voices): their rows go in this table too
        lists += [(int(n), e["rows"]) for n, e in json.loads(others.read_text(encoding="utf-8")).items()]
    for number, ace in lists:
        for kind, cards, voices in ace:
            ids = [0x0F000000 + (number - 47) * 0x100 + line - 1 for line in voices] + [0] * (4 - len(voices))
            for k in range(0, len(cards), 5):          # every printing of the unit, five per row
                chunk = cards[k:k + 5] + [0] * (5 - len(cards[k:k + 5]))
                rows.append(struct.pack("<Ihh5I4i", number, kind, -1, *chunk, *ids))
                added += 1
    path.write_bytes(t.build())
    print(mod, "fight_cardlink: unit ride rows", added)


def friends_last():
    """Navigator list order = the rows of fighters_note: the friends' fighters (mod dd2_rp_fighters) go after every other fan fighter
    (user 2026-11-13: "make sure all fan fighters go before the rp fighters"). The deck Fighter list is by number and stays so."""
    import struct
    sys.path[:0] = [str(HERE.parent), str(HERE.parent / "donor_modtool")]
    import fanchars
    import tbb
    mods = HERE.parents[2] / "Modding Stuff" / "source" / "mods"
    friends = {s["id"] for s in json.loads((mods / "dd2_rp_fighters" / "data" / "characters.json").read_text(encoding="utf-8-sig"))["specs"]}
    path = mods / "ex_fighters" / "resources" / fanchars.FIGHTERS_NOTE
    note = tbb.Tbb(path.read_bytes())
    rows = note.sections[0].rows
    is_friend = lambda r: struct.unpack_from("<I", r)[0] & 0xFFFF in friends
    # the navigator pairs its row i with the achievement CPU-list row i (exe 0x1401e12dd / 0x1401e12f2: tables 0xa1 and 0xa0, same index)
    # for the unlock check; moving rows is only safe while every row from 46 on pairs with a standard row with no conditions
    ach = tbb.Tbb((path.parents[2] / "achievement" / "achievement.tbb").read_bytes()).sections[1].rows
    for i in range(46, len(rows)):
        f = struct.unpack_from("<12H", ach[i])
        if f[1] != 1 or any(f[2:7]):
            sys.exit(f"navigator row {i} pairs with achievement row {i} {f[:7]}: not an empty standard row, order not changed")
    note.sections[0].rows[:] = [r for r in rows if not is_friend(r)] + [r for r in rows if is_friend(r)]
    path.write_bytes(note.build())
    print("navigator list: friends' fighters", sorted(friends), "moved after the other fan fighters")


RESOURCE = "--resource" in sys.argv      # make every set again from its source (default: a set that is built is kept)


def main():
    numbers = [n for _, _, _, n, _, _ in FIGHTERS]
    if numbers != sorted(set(numbers)) or not all(63 <= n <= 99 or 110 <= n <= 199 for n in numbers):
        sys.exit("FIGHTERS: numbers 63-99 / 110-199, each once, in order")
    for key, game, source, number, voices, extra in FIGHTERS:
        if extra:
            folder = HERE.parents[1] / "sets" / "fighters" / key
            folder.mkdir(parents=True, exist_ok=True)
            f = folder / "fighter.json"
            spec = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
            spec.update(extra)
            f.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        folder = HERE.parents[1] / "sets" / "fighters" / key
        built = json.loads((folder / "fighter.json").read_text(encoding="utf-8")) if (folder / "fighter.json").exists() else {}
        if game == "set":
            # a set zero_skin_set.py made: only its place in this mod and its voices are written here
            if not (folder / "main.png").exists():
                sys.exit(f"{key}: make the set first (zero_skin_set.py)")
            if not list((folder / "voices" / "DD2").glob("VO_*.wav")) or RESOURCE:
                zero_voices(key, voices)
            built.update({"number": number, "mod": "ex_fighters", "voice_dir": "voices/DD2", "voice_source": "Vanguard ZERO",
                          "cv": {"en": "Vanguard ZERO voice", "jp": "Vanguard ZERO voice"}})
            (folder / "fighter.json").write_text(json.dumps(built, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            continue
        if not RESOURCE and built.get("number") == number and built.get("mod") == "ex_fighters" and (folder / "main.png").exists():
            # the set is built: its art is kept as it is (its source folder may be gone: the user regrouped ZERO on 2026-11-13);
            # ZERO voices are written again, so a change of apply_zero_vomap's line table reaches every fighter
            if voices and voices.startswith("zero:"):
                built.update({"voice_dir": zero_voices(key, voices), "voice_source": "Vanguard ZERO",
                              "cv": {"en": "Vanguard ZERO voice", "jp": "Vanguard ZERO voice"}})
                (folder / "fighter.json").write_text(json.dumps(built, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            continue
        if voices and voices.startswith("zero:"):
            voices = zero_voices(key, voices)
        run("source_art.py", game, source, key, "--number", str(number), "--mod", "ex_fighters", *(["--voice-dir", voices] if voices else []))
    fill_ex_voices()
    ace_voices()
    run("make_custom_fighter.py", *[key for key, *_ in FIGHTERS])
    ace_table()
    friends_last()
    run("build_skins.py", "hide")       # paired Reverse fighters are outfits now: off the navigator list
    run("build_skins.py", "build")      # outfits from the fresh package; once skins are installed, its skinned art rows go again
    run("build_skins.py", "strip")
    run("make_cpu_plate.py", "--mod", "ex_fighters")
    run("build_text_fixes.py")        # the copied common.mbb gets the UI text fixes like the other fighter mods
    if "--no-install" not in sys.argv:
        run("quick_install.py", "--changed", "ex_fighters")


if __name__ == "__main__":
    main()
