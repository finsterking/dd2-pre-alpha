"""Tester add-on for the original author's package: every card set of ours that their package does not have, on top of it,
installed by THEIR installer (source/fanmod_install.py). Nothing of theirs is overwritten: our files go to data/addon/, and
the add-on installer writes data/package_addon.json + data/packs/packs_addon.json next to theirs (their package.json stays).

  cards    BT15 ... G-TD03, DZ-BT13/088 (pr), D-PR/1002 (mods/dzbt12), from sets/*/cards (DZ-BT12 is the author's
           since DZ-BT12.0.0),
           in the author's spec format (keys they read; our private "_" keys dropped), art beside them
  parts    our name parts (mod.json "name_parts") put into the first spec of each set (their modtool reads spec "name_parts")
  packs    BT15 ... BT17 (DZ-BT12 is the author's since DZ-BT12.0.0) (BT13 / TD13 are the author's since DZ-LBT02.2.0, BT14 / EB06 / EB09 since DZ-LBT02.3.0)
           inserted before their filter-only tiles D-PR-2025 / CUSTOM, so the tiles are 72+ (71 = their EB10 since DZ-BT12.2.0) = make_addon_engine.py SHOP_ROWS
  engine   output/addon/engine/dinput8.dll from make_addon_engine.py (their engine + what our sets need)
  lobby    the author's own tag (user: share their lobbies); add-on cards only work against other add-on players

python -E -X utf8 make_tester_addon.py AUTHOR_PACKAGE_DIR       -> output/addon/<name>/ + <name>.zip
(build the engine first: make_addon_engine.py AUTHOR_PACKAGE_DIR output/addon/engine)
"""
import datetime
import os
import hashlib
import json
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
sys.path[:0] = [str(WORK / "tools"), str(WORK / "tools" / "donor_modtool")]
import tbb  # noqa: E402
sys.path.insert(0, str(HERE))
import make_addon_engine  # noqa: E402  (FLIP_PAIRS)
from make_addon_engine import ADDON_VERSION as ENGINE_ADDON_VERSION, SHOP_ROWS, TESTER_VERSION, TESTER_NUMBER, TRISTEN  # noqa: E402
import addon_fighters  # noqa: E402
import addon_pack  # noqa: E402
sys.path.insert(0, str(WORK / "tools" / "mod_pipeline"))
import build_text_icons  # noqa: E402
import shop_texts as shop_style  # noqa: E402

ADDON_VERSION = TESTER_VERSION   # 1.8.7: set in make_addon_engine.py (the engine shows it in the window title)
# 2026-11-21: VGDD2_ADDON_LABEL renames a rebuild of the same engine (e.g. 1.8.17a = the testers' 1.8.17 + the fixed G-BT02): zip /
# folder / addon.json label only; the window title (vt58) and TESTER_NUMBER (the installer's dotted compare) stay
import os as _os
ADDON_VERSION = _os.environ.get("VGDD2_ADDON_LABEL", "").strip() or ADDON_VERSION
# user 2026-11-18: the finished pack lives next to the author's packages, not in the workshop (build scratch stays in output/addon)
# 1.8.30 (pack-lead-6): VGDD2_ADDON_OUT = a side folder for dry runs (keeps them out of the Tester Pack zip count)
TESTER_DIR = Path(os.environ.get("VGDD2_ADDON_OUT") or r"I:\Dear Days 2 Author Package\Tester Pack")


def pack_dir():
    """2026-11-22 (user): Tristen's -T builds and the testers' builds each in their own folder."""
    d = TESTER_DIR / ("Tristen's Install" if ADDON_VERSION.endswith("-T") else "Testers Install")
    d.mkdir(exist_ok=True)
    return d
ART_JPEG_QUALITY = 92            # card art is shipped as JPEG (PNG made the zip ~500 MB)
STORED = {".xz", ".jpg", ".webp", ".flac"}   # already packed: zip's deflate would only cost time (size test 2026-11-15)
# (set, spec folders, mod id for name parts / tokens, which codes)
# DZ-BT12 is the author's since DZ-BT12.0.0 (1.8.0); only our D-PR/1002 Dinofest promo of mods/dzbt12 stays in the add-on
# English release order (user 2026-11-18: "everything we add goes in order of english release"; dates in
# notes/tools_ports/mod_schedule_to_end_of_G_20261107.md); the promos last
SETS = [  # TD14 / BT16 + TD16: the author's since DZ-BT13.2.1 (our PR, same ids 17441-17976, his shop row 76, decks 135 / 136; donor-13.2.1 2026-11-30)
        # BT15 is the author's since DZ-BT12.1.0 (our PR #7)
        # EB10 is the author's since DZ-BT12.2.0 (our PR #15, same ids 16801-16968 + his shop tile 71)
        # FC02 + its promos: the author's since DZ-BT12.3.0 (our PR #16, same ids 32001-32100, his tile 72): not shipped (1.8.25)
        # EB11 / EB12 / BT17 + TD17 / VINTAGE-PR04 (+ 8 vintage_pr promos): the author's since DZ-BT13.3.4 (our PR 24, same codes
        # and ids, his shop rows 80-83, his TD17 deck 137 / 165): not shipped (1.8.48, adopt-1334). His specs build the same rows
        # as ours (checked 2026-12-06 with his modtool); EB12/002 / S02: his action 18 (give a CONT) is the right one
        ("G-TD01 + G-TD02", ["g_td01_td03"], "vintage_g_td01_td02", None),   # Wave 1
        ("G-BT01", ["g_bt01"], "vintage_g_bt01", None),   # Wave 1; 1.8.5: engine vt30 gbt01.c (filter 903, event 911)
        ("G-TD03", ["g_td01_td03"], "vintage_g_td03", None),   # Mini-Drop 1
        ("G-EB01", ["g_eb01_cosmic_roar"], "vintage_g_eb01", None),   # Apr 2015; vt43: gpower.c event 912, filter 909
        ("G-TD04", ["g_td04_blue_cavalry_of_the_divine_marine_spirits"], "vintage_g_td04", None),   # Apr 2015
        ("G-BT02", ["g_bt02_soaring_ascent_of_gale_and_blossom"], "vintage_g_bt02", None),   # May 2015; filter 906, action 917
        ("G-TD05", ["g_td05_fateful_star_messiah"], "vintage_g_td05", None),   # Jun 2015
        # 1.8.14 (user 2026-11-19): built in output/test_mods (mod_dir), engine vt48 = ours 10.6.199 (tleap.c 914 / 905, 1076, 913)
        ("G-LD01", ["g_ld01_the_dark_ren_suzugamori"], "vintage_g_ld01", None),   # Jun 2015 (legend deck)
        ("G-FC01", ["g_fc01_g_fighters_collection_2015"], "vintage_g_fc01", None),   # Jun 2015; tleap.c 914 / 905, condition 1076
        ("G-BT03", ["g_bt03_sovereign_star_dragon"], "vintage_g_bt03", None),   # Jul 2015; gbt01.c event 913
        # 1.8.16 (user 2026-11-20 "G-CB01 + G-BT04" for the testers): engine vt50 (G-BT04: actions 915 / 916, conditions 1071 /
        # 1075, trigger filter 908)
        ("G-CB01", ["g_cb01_academy_of_divas"], "vintage_g_cb01", None),   # Aug 2015
        ("G-BT04", ["g_bt04_soul_strike_against_the_supreme"], "vintage_g_bt04", None),   # Oct 2015
        # 1.8.16-T Tristen's pack (I: only, user: "install eveything"), engine vt51: TRISTEN_ONLY below
        ("G-CMB01", ["g_cmb01_vanguard_and_deletor"], "vintage_g_cmb01", None),   # Nov 2015
        ("G-CB02", ["g_cb02_commander_of_the_incessant_waves"], "vintage_g_cb02", None),   # Dec 2015
        ("G-TD06", ["g_td06_rallying_call_of_the_interspectral_dragon"], "vintage_g_td06", None),   # Dec 2015
        ("G-TD07", ["g_td07_illusionist_of_the_crescent_moon"], "vintage_g_td07", None),   # Dec 2015
        ("G-BT05", ["g_bt05_moonlit_dragonfang"], "vintage_g_bt05", None),   # Jan 2016
        ("G-FC02", ["g_fc02_g_fighters_collection_2015_winter"], "vintage_g_fc02", None),   # Jan 2016
        ("G-TCB01", ["g_tcb01_the_reckless_rampage"], "vintage_g_tcb01", None),   # Feb 2016
        ("G-BT06", ["g_bt06_transcension_of_blade_and_blossom"], "vintage_g_bt06", None),   # Mar 2016
        ("G-TD08", ["g_td08_vampire_princess_of_the_nether_hour"], "vintage_g_td08", None),   # Mar 2016
        ("G-SD01", ["g_sd01_odyssey_of_the_interspatial_dragon"], "vintage_g_sd01", None),   # Mar 2016
        ("G-SD02", ["g_sd02_knight_of_the_sun"], "vintage_g_sd02", None),   # Apr 2016
        ("G-LD02", ["g_ld02_the_overlord_blaze_toshiki_kai"], "vintage_g_ld02", None),   # Apr 2016
        ("G-FC03", ["g_fc03_g_fighters_collection_2016"], "vintage_g_fc03", None),   # May 2016
        ("G-BT07", ["g_bt07_glorious_bravery_of_radiant_sword"], "vintage_g_bt07", None),   # Jun 2016
        ("G-CB03", ["g_cb03_blessing_of_divas"], "vintage_g_cb03", None),   # Jul 2016
        ("G-TCB02", ["g_tcb02_the_genius_strategy"], "vintage_g_tcb02", None),   # Aug 2016
        ("G-BT08", ["g_bt08_absolute_judgment"], "vintage_g_bt08", None),   # 2016
        ("G-CB04", ["g_cb04_gear_of_fate"], "vintage_g_cb04", None),   # Nov 2016
        ("G-TD09", ["g_td09_true_zodiac_time_beasts"], "vintage_g_td09", None),   # Nov 2016
        ("G-BT09", ["g_bt09_divine_dragon_caper"], "vintage_g_bt09", None),   # Dec 2016
        ("G-TD10", ["g_td10_ritual_of_dragon_sorcery"], "vintage_g_td10", None),   # Dec 2016
        # 1.8.29-T (user 2026-11-27 via commander #5: all of C3 in Tristen's pack): English release order
        # (notes/tools_ports/mod_schedule_to_end_of_G_20261107.md); only the ones in VGDD2_ADDON_C3_READY ship (C3_MODS below)
        ("G-RC01", ["g_rc01_revival_collection"], "vintage_g_rc01", None),   # Jan 2017
        ("G-TD11", ["g_td11_divine_knight_of_heavenly_decree"], "vintage_g_td11", None),   # Feb 2017
        ("G-TD12", ["g_td12_flower_princess_of_abundant_blooming"], "vintage_g_td12", None),   # Feb 2017
        ("G-CHB01", ["g_chb01_try3_next"], "vintage_g_chb01", None),   # Mar 2017
        ("G-CHB02", ["g_chb02_we_are_trinity_dragon"], "vintage_g_chb02", None),   # Mar 2017
        ("G-BT10", ["g_bt10_raging_clash_of_the_blade_fangs"], "vintage_g_bt10", None),   # Apr 2017
        ("G-CHB03", ["g_chb03_rummy_labyrinth_under_the_moonlight"], "vintage_g_chb03", None),   # May 2017
        ("G-LD03", ["g_ld03_the_blaster_aichi_sendou"], "vintage_g_ld03", None),   # May 2017
        ("G-FC04", ["g_fc04_g_fighters_collection_2017"], "vintage_g_fc04", None),   # Jun 2017
        ("G-CB05", ["g_cb05_prismatic_divas"], "vintage_g_cb05", None),   # Jul 2017
        ("G-TD14", ["g_td14_debut_of_the_divas"], "vintage_g_td14", None),   # Jul 2017
        ("G-BT11", ["g_bt11_demonic_advent"], "vintage_g_bt11", None),   # Sep 2017
        ("G-TD13", ["g_td13_evil_eye_sovereign"], "vintage_g_td13", None),   # Sep 2017
        ("G-BT12", ["g_bt12_dragon_kings_awakening"], "vintage_g_bt12", None),   # Oct 2017
        ("G-CB06", ["g_cb06_rondeau_of_chaos_and_salvation"], "vintage_g_cb06", None),   # Dec 2017
        ("G-TD15", ["g_td15_messiah_dragon_of_rebirth"], "vintage_g_td15", None),   # Dec 2017
        ("G-BT13", ["g_bt13_ultimate_stride"], "vintage_g_bt13", None),   # Dec 2017 (folder name: builder A-2)
        # 1.8.30-T C4 (commander #6 2026-11-28): English release order; ship only when in VGDD2_ADDON_C3_READY
        ("G-EB02", ["g_eb02_the_awakening_zoo"], "vintage_g_eb02", None),   # Jan 2018
        ("G-EB03", ["g_eb03_the_galaxy_star_gate"], "vintage_g_eb03", None),   # Feb 2018
        ("G-BT14", ["g_bt14_divine_dragon_apocrypha"], "vintage_g_bt14", None),   # Mar 2018
        ("G-CB07", ["g_cb07_divas_festa"], "vintage_g_cb07", None),   # Apr 2018
        # 1.8.33 (user 2026-11-29): Touken Ranbu, both packs (testers too: "wire touken in to the testers pack as well")
        ("G-TB01", ["g_tb01_touken_ranbu_online"], "vintage_g_tb01", None),
        ("G-TTD01", ["g_ttd01_touken_ranbu_online"], "vintage_g_ttd01", None),
        ("G-TB02", ["g_tb02_touken_ranbu_online_2"], "vintage_g_tb02", None),
        # 1.8.34 (hanamaru-builder 2026-11-30): Touken Ranbu -Hanamaru- deck sets (JP only, the user's EN proxies), both packs
        # 1.8.25 (user 2026-11-24 "You wire them in"): the vintage promo packs. vintage_pr (the first PR04 list) ships as cards only;
        # its codes are listed in VINTAGE-PR04 / PR05 / PR06 (PR_PACK_CODES below). Labels = pack codes (set_of)
        # 1.8.48: vintage_pr's KAD1/001, KAD2/001, PR/0154-0157, PR/0235, PR/0327 are the author's (DZ-BT13.3.4); the rest ship
        ("promo vintage_pr", ["pr_vintage_promos"], "vintage_pr",
         {"PR/0193", "PR/0196", "PR/0209", "PR/0254", "PR/0269", "PR/0299", "PR/0300", "PR/0301", "PR/0302", "PR/0312",
          "PR/0316", "PR/0318", "PR/0319", "PR/0321", "PR/0326", "PR/0337"}),
        # VINTAGE-PR04 (Origins / Limit Break / Break Ride promos): the author's since DZ-BT13.3.4 (1.8.48)
        ("VINTAGE-PR05", ["pr05_vintage_promos"], "vintage_pr05", None),   # Legion promos
        ("VINTAGE-PR06", ["pr06_vintage_promos"], "vintage_pr06", None),   # G-era promos (G engine pieces: addon_gpieces)
        # MT01 is the author's since DZ-BT12.2.0 (our PR #14, same ids 29901-29913, his shop deck 132 / recipe 171)
        ("promo D-PR/1002", ["dzbt12"], "dzbt12", {"D-PR/1002"}),   # DZ-BT12 is the author's since 1.8.0: only our Dinofest promo
        ("promo", ["pr"], "pr", {"D-PR/WO01EN"})]   # 1.8.5: + Stealth Fiend, Souko; DZ-BT13/088 Durable Pacifist (our 18701) is the author's since DZ-BT13.0.3 (his 21288): out (adopt-13, 1.8.28)
# SETS stays a plain literal (check_name_parts.addon_sets reads it with ast.literal_eval: the I: superset); the testers' profile
# leaves out the sets only Tristen's pack has (1.8.16: G-CB01 + G-BT04 are the testers' new sets)
TRISTEN_ONLY = {"vintage_g_cb02", "vintage_g_td06", "vintage_g_td07", "vintage_g_bt05", "vintage_g_fc02",
                "vintage_g_tcb01", "vintage_g_bt06", "vintage_g_td08", "vintage_g_sd01", "vintage_g_sd02", "vintage_g_ld02",
                "vintage_g_fc03", "vintage_g_bt07", "vintage_g_cb03", "vintage_g_tcb02", "vintage_g_bt08", "vintage_g_cb04",
                "vintage_g_td09", "vintage_g_bt09", "vintage_g_td10"}   # 1.8.25: testers also get G-CMB01 + the promo packs (user 2026-11-24)
C3_MODS = {"vintage_g_rc01", "vintage_g_td11", "vintage_g_td12", "vintage_g_chb01", "vintage_g_chb02", "vintage_g_bt10",
           "vintage_g_chb03", "vintage_g_ld03", "vintage_g_fc04", "vintage_g_cb05", "vintage_g_td14", "vintage_g_bt11",
           "vintage_g_td13", "vintage_g_bt12", "vintage_g_cb06", "vintage_g_td15", "vintage_g_bt13",
           "vintage_g_eb02", "vintage_g_eb03", "vintage_g_bt14", "vintage_g_cb07"}   # 1.8.30-T: C4 rides the same gate
TRISTEN_ONLY |= C3_MODS   # 1.8.29-T: C3 is Tristen-only (testers: not asked)
# ours 2026-12-10: Kaleb's Customs (the user's friend's GS-TD01 / GS-TD02, a private DLC on Tristen's pack): only with
# VGDD2_ADDON_KALEB=1 (the same switch that puts kaleb_*.c into the engine, make_addon_engine.kaleb_files), never the testers'.
# From output/test_mods (mod_dir). gate_kaleb stops the pack when the engine lacks the Kaleb pieces.
KALEB_MODS = {"kaleb_gstd01", "kaleb_gstd02"}
if os.environ.get("VGDD2_ADDON_KALEB") == "1":
    SETS = SETS + [("GS-TD01 Kaleb's Customs", ["kaleb_gstd01_wings_that_guide_home"], "kaleb_gstd01", None),
                   ("GS-TD02 Kaleb's Customs", ["kaleb_gstd02_fist_of_a_mans_truth"], "kaleb_gstd02", None)]
# user 2026-12-10 "yes": Kaleb's own zip = the testers' pack + his sets, labelled -K (VGDD2_ADDON_LABEL=1.8.53-K); any other
# tester build with VGDD2_ADDON_KALEB=1 is refused, so the testers' pack never ships his cards or engine
KALEB_EDITION = not TRISTEN and ADDON_VERSION.endswith("-K")
if os.environ.get("VGDD2_ADDON_KALEB") == "1" and not TRISTEN and not KALEB_EDITION and __name__ == "__main__":   # a pack build (gates import it)
    raise SystemExit("VGDD2_ADDON_KALEB=1 on a tester build: only Kaleb's -K copy (VGDD2_ADDON_LABEL=<ver>-K) may carry his sets")
if not KALEB_EDITION:
    TRISTEN_ONLY |= KALEB_MODS
# 1.8.29-T: a C3 set ships only when its builder handed it over vgsim-tested (comma list of mod ids); a set left out is named
C3_READY = {m.strip() for m in os.environ.get("VGDD2_ADDON_C3_READY", "").split(",") if m.strip()}
if C3_READY - C3_MODS:
    raise SystemExit(f"VGDD2_ADDON_C3_READY names non-C3 mods: {sorted(C3_READY - C3_MODS)}")
C3_LEFT_OUT = sorted(C3_MODS - C3_READY) if TRISTEN else []
SETS = [s for s in SETS if s[2] not in C3_MODS or s[2] in C3_READY]
C3_PACK_MOD = {"G-RC01": "vintage_g_rc01", "G-CHB01": "vintage_g_chb01", "G-CHB02": "vintage_g_chb02", "G-BT10": "vintage_g_bt10",
               "G-CHB03": "vintage_g_chb03", "G-FC04": "vintage_g_fc04", "G-CB05": "vintage_g_cb05", "G-BT11": "vintage_g_bt11",
               "G-BT12": "vintage_g_bt12", "G-CB06": "vintage_g_cb06", "G-BT13": "vintage_g_bt13",
               "G-EB02": "vintage_g_eb02", "G-EB03": "vintage_g_eb03", "G-BT14": "vintage_g_bt14", "G-CB07": "vintage_g_cb07"}
# the engine keeps a tile for every C3 pack (it skips a code the shop does not have); the add-on lists only the shipped ones
SHOP_ROWS = [r for r in SHOP_ROWS if r[1] not in C3_PACK_MOD or C3_PACK_MOD[r[1]] in C3_READY]
# 1.8.30: his modtool numbers our packs by position (idx = len(rows)) and addon_install checks it against addon.json "tiles":
# number them by position, so a set left out in the middle cannot shift the rest (the engine finds rows by code, vt45)
SHOP_ROWS = [(SHOP_ROWS[0][0] + i, code, price, tab) for i, (_, code, price, tab) in enumerate(SHOP_ROWS)]
if not TRISTEN:
    SETS = [s for s in SETS if s[2] not in TRISTEN_ONLY]
# 1.8.11 (2026-11-17): Buddyfight PARKED (user: left for the other team; B:\Cardfight Vanguard\Buddyfight (parked)) - was
# ("Buddyfight DZ-TB01 + DZ-TB03 + promos", ["dz_tb_buddyfight"], "dz_tb_buddyfight", None) with its shop rows 80 / 81
# the G trial decks (user 2026-11-12, needs the add-on engine's gunits.c): code, deck file in sets/g_td01_td03/decks, clan,
# shop index / recipe (1.8.17: the author's DZ-BT12.2.1 decks end at MT01 132 / 171; ours run on from 133, recipe ids kept), title
# 1.8.25 (DZ-BT12.3.0): his standard D-TTD02 / D-TTD03 take index 133 / 134 (recipes 174 / 175, fillers 176-183): ours +2
# (TD14 gets 2 vintage filler recipes 188 / 189 = hidden rows 33 / 34), ours on 174-177 -> 184-187. Author first.
G_DECKS = [("G-TD01", "g_td01_gear_chronicle", "Gear Chronicle", "ギアクロニクル", 138, 166,
            "Awakening of the Interdimensional Dragon", "覚醒の時空竜"),
           ("G-TD02", "g_td02_royal_paladin", "Royal Paladin", "ロイヤルパラディン", 139, 167,
            "Divine Swordsman of the Shiny Star", "明星の聖剣士"),
           ("G-TD03", "g_td03_neo_nectar", "Neo Nectar", "ネオネクタール", 140, 168,
            "Flower Maiden of Purity", "純真の花乙女")]
# G-TD04 / G-TD05 after G-TD03, before MT01 (English release order): set folder, deck file, clan, shop index / recipe, title
G_DECKS_LATE = [("G-TD04", "g_td04_blue_cavalry_of_the_divine_marine_spirits", "g_td04_aqua_force", "Aqua Force", "アクアフォース",
                 141, 169, "Blue Cavalry of the Divine Marine Spirits", "蒼騎天嵐"),
                ("G-TD05", "g_td05_fateful_star_messiah", "g_td05_link_joker", "Link Joker", "リンクジョーカー",
                 142, 170, "Fateful Star Messiah", "運命の星輝")]
# 1.8.14: decks AFTER MT01 (ours 140 / 171 in 1.8.8-1.8.16; the author's 132 / 171 since 1.8.17, index 140 = our G-TD05 now): the installer numbers recipe rows in list order (index = 100 + row), so
# these are added after MT01's deck. G-LD01: 50 main + 4 G units (the printed legend deck)
G_DECKS_AFTER_MT01 = [("G-LD01", "g_ld01_the_dark_ren_suzugamori", "g_ld01_shadow_paladin", "Shadow Paladin", "シャドウパラディン",
                 143, 172, 'The Dark "Ren Suzugamori"', "The Dark “雀ヶ森レン”")]
if TRISTEN:   # 1.8.16-T: the printed decks that have a list (G-TD06 / TD07 / TD08 / SD01 have none: cards only), English release order
    G_DECKS_AFTER_MT01 += [
        ("G-SD02", "g_sd02_knight_of_the_sun", "g_sd02_gold_paladin", "Gold Paladin", "ゴールドパラディン", 144, 187,   # 2026-11-22: was 173 = the author's Misaki CPU deck (Oracle Think Tank, packs/cpus/misaki.json): author first
         "Knight of the Sun", "太陽の騎士"),
        ("G-LD02", "g_ld02_the_overlord_blaze_toshiki_kai", "g_ld02_kagero", "Kagero", "かげろう", 145, 184,
         'The Overlord blaze "Toshiki Kai"', "The Overlord blaze “櫂トシキ”"),
        ("G-TD09", "g_td09_true_zodiac_time_beasts", "g_td09_gear_chronicle", "Gear Chronicle", "ギアクロニクル", 146, 185,
         "True Zodiac Time Beasts", "真・十二支刻獣"),
        ("G-TD10", "g_td10_ritual_of_dragon_sorcery", "g_td10_shadow_paladin", "Shadow Paladin", "シャドウパラディン", 147, 186,
         "Ritual of Dragon Sorcery", "竜魔道の儀式")]
DECK_FILLERS = {}   # 1.8.42: {deck code: [hidden vintage filler recipe ids]} (his modtool.deck_updates steps over a taken index)
if TRISTEN and TESTER_VERSION != "1.8.30-T":   # from 1.8.31-T (a 1.8.30-T rebuild stays as installed)
    # 1.8.31-T (icons-6 2026-11-29, user: decks missing from the shop, "make sure they are all there"): every printed G deck with
    # a list (tools/mod_pipeline/g_trial_deck.py, the Super mod's prem lists), English release order after G-TD10. Recipes 190+
    # (188 / 189 = TD14's fillers; his 13.1.0 recipes end at 183, his CPU ids 173 / 271-292). Indexes 148+ in list order: a C3
    # set left out of the pack takes its deck along and the later ones move up (the installer needs them gapless); no save has a
    # bought flag (1900 + row) on any of them yet. G-SD01: no printed list anywhere (cards only).
    _shipped = {f for _, folders, _, _ in SETS for f in folders}
    _missing = [
        ("G-TD06", "g_td06_rallying_call_of_the_interspectral_dragon", "g_td06_gear_chronicle", "Gear Chronicle", "ギアクロニクル", 202,
         "Rallying Call of the Interspectral Dragon", "鳴導の時幻竜"),
        ("G-TD07", "g_td07_illusionist_of_the_crescent_moon", "g_td07_pale_moon", "Pale Moon", "ペイルムーン", 203,
         "Illusionist of the Crescent Moon", "弧月の奇術師"),
        ("G-TD08", "g_td08_vampire_princess_of_the_nether_hour", "g_td08_granblue", "Granblue", "グランブルー", 192,
         "Vampire Princess of the Nether Hour", "冥刻の吸血姫"),
        ("G-TD11", "g_td11_divine_knight_of_heavenly_decree", "g_td11_royal_paladin", "Royal Paladin", "ロイヤルパラディン", 193,
         "Divine Knight of Heavenly Decree", "天命の聖騎士"),
        ("G-TD12", "g_td12_flower_princess_of_abundant_blooming", "g_td12_neo_nectar", "Neo Nectar", "ネオネクタール", 194,
         "Flower Princess of Abundant Blooming", "繚乱の花乙姫"),
        ("G-LD03", "g_ld03_the_blaster_aichi_sendou", "g_ld03_royal_paladin", "Royal Paladin", "ロイヤルパラディン", 195,
         'The Blaster "Aichi Sendou"', "The Blaster “先導アイチ”"),   # tile art = G-LD03/001's face (no box art on B:)
        ("G-TD14", "g_td14_debut_of_the_divas", "g_td14_bermuda_triangle", "Bermuda Triangle", "バミューダ△", 196,
         "Debut of the Divas", "歌姫の初舞台"),
        ("G-TD13", "g_td13_evil_eye_sovereign", "g_td13_nubatama", "Nubatama", "ぬばたま", 197, "Evil Eye Sovereign", "邪眼の支配者"),
        ("G-TD15", "g_td15_messiah_dragon_of_rebirth", "g_td15_link_joker", "Link Joker", "リンクジョーカー", 198,
         "Messiah Dragon of Rebirth", "再誕の救世竜")]
    for _k, (_code, _folder, _file, _clan, _clan_jp, _rec, _t, _tj) in enumerate(e for e in _missing if e[1] in _shipped):
        G_DECKS_AFTER_MT01.append((_code, _folder, _file, _clan, _clan_jp, 150 + _k, _rec, _t, _tj))
        if not _k:   # 1.8.42 (DZ-BT13.3.1): his DZ-SS13 / DZ-SS14 sit on index 148 / 149 (free_index, recipes 190 / 191, author
            #       first): the first of these decks steps over them with 2 hidden vintage filler recipes (204 / 205), G-TD06 /
            #       G-TD07 recipes 190 / 191 -> 202 / 203; indexes from 150
            DECK_FILLERS[_code] = [204, 205]
# 1.8.33 (user 2026-11-29): the Touken Ranbu trial deck in both profiles, right after the profile's last deck; tile art =
# the user's box picture (B:\...\Decks\trtd-1.png -> sets/g_ttd01_touken_ranbu_online/pack/g-ttd01_deck.png)
if any("g_ttd01_touken_ranbu_online" in folders for _, folders, _, _ in SETS):
    G_DECKS_AFTER_MT01.append(("G-TTD01", "g_ttd01_touken_ranbu_online", "g_ttd01_touken_ranbu", "Touken Ranbu", "刀剣乱舞",
                               G_DECKS_AFTER_MT01[-1][5] + 1, 199, "Touken Ranbu -ONLINE-", "「刀剣乱舞-ONLINE-」"))
# 1.8.34: the two Hanamaru deck sets right after G-TTD01 (50 main + 16 G units each; recipes 200 / 201; tiles = trh-1 / trh-2.png)
for _code, _folder, _rec, _t, _tj in (
        ("G-THD01", "g_thd01_touken_ranbu_hanamaru", 200, "Touken Ranbu -Hanamaru- Deck Set 1", "「刀剣乱舞-花丸-デッキセット 第1弾」"),
        ("G-THD02", "g_thd02_touken_ranbu_hanamaru_2", 201, "Touken Ranbu -Hanamaru- Deck Set 2", "「刀剣乱舞-花丸-デッキセット 第2弾」")):
    if any(_folder in folders for _, folders, _, _ in SETS):
        G_DECKS_AFTER_MT01.append((_code, _folder, _folder, "Touken Ranbu", "刀剣乱舞", G_DECKS_AFTER_MT01[-1][5] + 1, _rec, _t, _tj))
# ours 2026-12-10: Kaleb's two trial decks after the profile's last deck, only with his sets (VGDD2_ADDON_KALEB=1).
# Lists = Kaleb's print-outs (50 main + 8 G zone cards: Stride / X-Access / G guardian / G Order x2; G Orders since 2026-12-11), the Touken G-TTD01 entry as the model (user). Deck clan = the
# key card's printed clan (Tetsugai 28 has no clan logo: his installer failed on Touken's until the logo step); box art = Kaleb's
for _code, _folder, _file, _clan, _clan_jp, _rec, _t in (
        ("GS-TD01", "kaleb_gstd01_wings_that_guide_home", "gs_td01_kaleb", "Gold Paladin", "ゴールドパラディン", 206,
         "The Wings That Guide Home"),
        ("GS-TD02", "kaleb_gstd02_fist_of_a_mans_truth", "gs_td02_kaleb", "Nova Grappler", "ノヴァグラップラー", 207,
         "Fist Of A Man's Truth")):
    if any(_folder in folders for _, folders, _, _ in SETS):
        G_DECKS_AFTER_MT01.append((_code, _folder, _file, _clan, _clan_jp, G_DECKS_AFTER_MT01[-1][5] + 1, _rec, _t, _t))
# card-fixer 2026-12-02: G races the game's table lacks (= sets/g_era_race_fix_20261202.py NEW); shipped as new section-9 rows
G_RACES = {127: ("Zodiac Time Beast", "十二支刻獣"), 128: ("Zeroth Dragon", "ゼロスドラゴン"), 129: ("Royal Beast", "ロイヤルビースト"),
           130: ("Dark Elf", "ダークエルフ"), 131: ("Gyze", "ギーゼ"), 132: ("Chrono Dragon", "クロノドラゴン"),
           133: ("Fairy Dragon", "フェアリードラゴン")}
# 1.8.42 (adopt-13.3.1, author first): his DZ-BT13.3.0 race rows 127 Aichi Icon / 128 Kai Icon (DZ-SS13 / DZ-SS14 fighter icons).
# Ours move +2 IN THE ADD-ON ONLY (sets/, the loader and vgsim's own pool keep 127-133, as PART_REMAP): card stats race / race2
# and race filters (type 7) of our built rows, by an explicit "set" (remap_parts_in_rows with ftype 7); the text rows follow.
# 1.8.57 (adopt-1400, DZ-BT14.0.0): his new race rows 129-138 (Yakuza + its families, 138 Garden): ours ship after them, 139-145
RACE_REMAP = {k: k + 12 for k in G_RACES}
G_RACES = {RACE_REMAP[k]: v for k, v in G_RACES.items()}
KEEP = ("code", "id", "base", "ability_table", "name", "name_jp", "reading_jp", "flavor", "flavor_jp", "illustrator", "art",
        "art_jp", "illust_crop", "stats", "copies", "name_parts", "choices", "token", "abilities",
        "texture_base")   # 1.8.5: their modtool reads it (bases with DD1 faces, e.g. DZ-TB01/016 on D-BT04/001)
ABILITY_KEEP = ("from", "steps", "entries", "clear", "set", "kind", "text", "text_jp", "_note", "_close", "_hidden")
# packs: code, our shop-table tile (for its texts in mods/shared), sort, featured, rates_from, logo, art (in sets/<dir>/pack)
PACKS = [  # EB11 / EB12 / BT17: the author's since DZ-BT13.3.4 (1.8.48)
         ("G-BT01", 79, 1018, ["G-BT01/001", "G-BT01/002", "G-BT01/003"], "BT09", "g_bt01", "gbt01_logo.png", "gbt01_pack.png"),
         ("G-EB01", 81, 1113, ["G-EB01/001", "G-EB01/002", "G-EB01/003"], "EB05", "g_eb01_cosmic_roar", "geb01_logo.png", "geb01_pack.png"),
         ("G-BT02", 80, 1019, ["G-BT02/001", "G-BT02/002", "G-BT02/003"], "BT09", "g_bt02_soaring_ascent_of_gale_and_blossom", "gbt02_logo.png", "gbt02_pack.png"),
         # 1.8.14: no mods/shared shop row (sets not in the loader): texts inline (PACK_TEXTS) instead of a tile
         ("G-FC01", None, 1114, ["G-FC01/001", "G-FC01/002", "G-FC01/003"], "BT09", "g_fc01_g_fighters_collection_2015", "gfc01_logo.png", "gfc01_pack.png"),
         ("G-BT03", None, 1020, ["G-BT03/001", "G-BT03/002", "G-BT03/003"], "BT09", "g_bt03_sovereign_star_dragon", "gbt03_logo.png", "gbt03_pack.png")]
# 1.8.16 / 1.8.16-T: code, set folder, English title, Japanese title (DingDongDB setName), sort, rates_from, art stem (logo / pack art
# from B:\Cardfight Vanguard\Hd Cardfight logos Legos / Packs, copied into sets/<folder>/pack; G-TCB01 has no logo, G-TCB02's is the user's 2026-11-24: pack
# art stands in). Texts are made from the title + the featured cards (make_pack_texts). Booster sort 10NN, the others 11NN.
G_PACKS = [("G-CB01", "g_cb01_academy_of_divas", "Academy of Divas", "歌姫の学園", 1115, "EB05", "gcb01"),
           ("G-BT04", "g_bt04_soul_strike_against_the_supreme", "Soul Strike Against The Supreme", "討神魂撃", 1021, "BT09", "gbt04"),
           ("G-CMB01", "g_cmb01_vanguard_and_deletor", "Vanguard and Deletor", "先導者と根絶者", 1116, "EB05", "gcmb01"),
           ("G-CB02", "g_cb02_commander_of_the_incessant_waves", "Commander of the Incessant Waves", "連波の指揮官", 1117, "EB05", "gcb02"),
           ("G-BT05", "g_bt05_moonlit_dragonfang", "Moonlit Dragonfang", "月煌竜牙", 1022, "BT09", "gbt05"),
           ("G-FC02", "g_fc02_g_fighters_collection_2015_winter", "G Fighters Collection 2015 Winter", "ファイターズコレクション2015 Winter", 1118, "BT09", "gfc02"),
           ("G-TCB01", "g_tcb01_the_reckless_rampage", "The RECKLESS RAMPAGE", "The RECKLESS RAMPAGE", 1119, "EB05", "gtcb01"),
           ("G-BT06", "g_bt06_transcension_of_blade_and_blossom", "Transcension of Blade & Blossom", "刃華超克", 1023, "BT09", "gbt06"),
           ("G-FC03", "g_fc03_g_fighters_collection_2016", "G Fighters Collection 2016", "ファイターズコレクション2016", 1120, "BT09", "gfc03"),
           ("G-BT07", "g_bt07_glorious_bravery_of_radiant_sword", "Glorious Bravery of Radiant Sword", "勇輝剣爛", 1024, "BT09", "gbt07"),
           ("G-CB03", "g_cb03_blessing_of_divas", "Blessing of Divas", "祝福の歌姫", 1121, "EB05", "gcb03"),
           ("G-TCB02", "g_tcb02_the_genius_strategy", "The GENIUS STRATEGY", "The GENIUS STRATEGY", 1122, "EB05", "gtcb02"),
           ("G-BT08", "g_bt08_absolute_judgment", "Absolute Judgment", "超極審判", 1025, "BT09", "gbt08"),
           ("G-CB04", "g_cb04_gear_of_fate", "Gear of Fate", "運命の歯車", 1123, "EB05", "gcb04"),
           ("G-BT09", "g_bt09_divine_dragon_caper", "Divine Dragon Caper", "天舞竜神", 1026, "BT09", "gbt09"),
           # 1.8.29-T C3 (adopt-13): JP titles None until the builder's hand-off gives them (checked below: never guessed)
           ("G-RC01", "g_rc01_revival_collection", "Revival Collection", "Revival Collection",   # EN-only release: EN title in both (commander)
             1124, "EB05", "grc01"),
           ("G-CHB01", "g_chb01_try3_next", "TRY3 NEXT", "トライスリーNEXT", 1125, "EB05", "gchb01"),
           ("G-CHB02", "g_chb02_we_are_trinity_dragon", "We Are!!! Trinity Dragon", "俺達!!!トリニティドラゴン", 1126, "EB05", "gchb02"),
           ("G-BT10", "g_bt10_raging_clash_of_the_blade_fangs", "Raging Clash of the Blade Fangs", "剣牙激闘", 1027, "BT09", "gbt10"),
           ("G-CHB03", "g_chb03_rummy_labyrinth_under_the_moonlight", "Rummy Labyrinth Under the Moonlight", "月夜のラミーラビリンス", 1127, "EB05", "gchb03"),
           ("G-FC04", "g_fc04_g_fighters_collection_2017", "G Fighters Collection 2017", "ファイターズコレクション2017", 1128, "BT09", "gfc04"),
           ("G-CB05", "g_cb05_prismatic_divas", "Prismatic Divas", "七色の歌姫", 1129, "EB05", "gcb05"),
           ("G-BT11", "g_bt11_demonic_advent", "Demonic Advent", "鬼神降臨", 1028, "BT09", "gbt11"),
           ("G-BT12", "g_bt12_dragon_kings_awakening", "Dragon King's Awakening", "竜皇覚醒", 1029, "BT09", "gbt12"),
           ("G-CB06", "g_cb06_rondeau_of_chaos_and_salvation", "Rondeau of Chaos and Salvation", "混沌と救世の輪舞曲（ロンド）", 1130, "EB05", "gcb06"),
           ("G-BT13", "g_bt13_ultimate_stride", "Ultimate Stride", "究極超越", 1030, "BT09", "gbt13"),
           # 1.8.31-T C4: Japanese titles = DingDongDB JP printings' setName (sets/<folder>/_data/dingdongdb.json, checked 2026-11-29)
           ("G-EB02", "g_eb02_the_awakening_zoo", "The AWAKENING ZOO", "The AWAKENING ZOO", 1131, "EB05", "geb02"),
           ("G-EB03", "g_eb03_the_galaxy_star_gate", "The GALAXY STAR GATE", "The GALAXY STAR GATE", 1132, "EB05", "geb03"),
           ("G-BT14", "g_bt14_divine_dragon_apocrypha", "Divine Dragon Apocrypha", "竜神烈伝", 1031, "BT09", "gbt14"),
           ("G-CB07", "g_cb07_divas_festa", "Divas' Festa", "歌姫の祝祭", 1133, "EB05", "gcb07"),
           # 1.8.33 Touken Ranbu (touken-builder hand-off; JP = DingDongDB setName); shop tiles LAST in both profiles (TOUKEN_PACKS)
           ("G-TB01", "g_tb01_touken_ranbu_online", "Touken Ranbu -ONLINE-", "「刀剣乱舞-ONLINE-」", 1134, "EB05", "gtb01"),
           ("G-TB02", "g_tb02_touken_ranbu_online_2", "Touken Ranbu -ONLINE- 2", "「刀剣乱舞-ONLINE-」弐", 1135, "EB05", "gtb02")]
TOUKEN_PACKS = {"G-TB01", "G-TB02"}
# 1.8.33-T install died on KeyError: 'touken ranbu' (his modtool.CLANS has no collab clan names; a deck "clan" may be the number)
CLAN_IDS = {"Touken Ranbu": 27}
_shop_codes = [code for _, code, _, _ in SHOP_ROWS]


def _featured(code, d):
    """the first three regular cards of the set (G-CB01/003 is a B / W Duo pair: 003B), {code: (name, name_jp)}"""
    specs = {}
    for path in (WORK / "sets" / d / "cards").glob("**/*.json"):
        s = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(s, dict) and re.fullmatch(re.escape(code) + r"/0\d\d[BW]?", s.get("code", "")):
            specs[s["code"]] = (s["name"], s.get("name_jp") or s["name"])
    keep = sorted(c for c in specs if not c.endswith("W"))[:3]
    if len(keep) != 3:
        raise SystemExit(f"{code}: fewer than 3 featured cards in sets/{d}/cards")
    return {c: specs[c] for c in keep}


for _code, _d, _en, _jp, _sort, _rates, _stem in G_PACKS:
    if _code in _shop_codes and _code not in C3_PACK_MOD and _code not in TOUKEN_PACKS:   # the profile's SHOP_ROWS decide which (tester: G-CB01 / G-BT04 only); C3 after the promo packs
        PACKS.append((_code, None, _sort, list(_featured(_code, _d)), _rates, _d, f"{_stem}_logo.png", f"{_stem}_pack.png"))   # English release order (2026-11-18); sort = the author's scheme (BT 10NN, extra boosters 11NN), in release order
         # 1.8.11: the Buddyfight packs DZ-TB01 (80) / DZ-TB03 (81) left with the parked mod
# 1.8.17-T: the vintage promo pack (sets/pr_vintage_promos/_data/pack_step.py ADDON_LINES; engine SHOP_ROWS tile 97, Tristen only)
PRV_CODES = ["PR/0154", "PR/0155", "PR/0156", "PR/0157", "PR/0193", "PR/0196", "PR/0209", "PR/0235", "PR/0254", "PR/0269",
             "PR/0299", "PR/0300", "PR/0301", "PR/0302", "PR/0312", "PR/0316", "PR/0318", "PR/0319", "PR/0321", "PR/0326",
             "PR/0327", "PR/0337", "KAD1/001", "KAD2/001"]
# PR/0080EN Pentagonal Magus: his since DZ-BT12.3.3 ("Tristen Fixes", same id 27025, in his FC02 pack): dropped here (1.8.27, 2026-11-26)


def _pack_step(folder):
    """sets/<folder>/_data/pack_step.py as a module (its constants: CODES, PACK_CODES, PACK; main() is not run)"""
    import importlib.util
    d = WORK / "sets" / folder / "_data"
    sys.path.insert(0, str(d))
    try:
        spec = importlib.util.spec_from_file_location(f"pack_step_{folder}", d / "pack_step.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(d))


# 1.8.25: the promo sessions' pack lists (exact codes). vintage_pr's first PR04 list is re-split: its codes go where the sessions'
# notes say (PR05: 0193 / 0196 / 0209 / 0254; PR04: 0154-0157 / 0235; PR06: the user's G list), the rest stays in PR04 so no
# card loses its pack (KAD1/001, KAD2/001, PR/0327, Magus PR/0080EN until PR #17)
_P04, _P05, _P06 = _pack_step("pr04_vintage_promos"), _pack_step("pr05_vintage_promos"), _pack_step("pr06_vintage_promos")
_PR06_FROM_PR = ["PR/0269", "PR/0299", "PR/0300", "PR/0301", "PR/0302", "PR/0312", "PR/0316", "PR/0318", "PR/0319", "PR/0321",
                 "PR/0326", "PR/0337"]   # pr06 notes: the user's G list, built in vintage_pr
PR_PACK_CODES = {"VINTAGE-PR04": list(_P04.PACK_CODES), "VINTAGE-PR05": list(_P05.CODES),
                 "VINTAGE-PR06": list(_P06.CODES) + _PR06_FROM_PR}
if TRISTEN and "vintage_g_rc01" in C3_READY:   # 1.8.30 (user bug 4): G-RC01 is no pack; its only new cards (the rest are reprints)
    PR_PACK_CODES["VINTAGE-PR06"] += ["G-RC01/001", "G-RC01/013", "G-RC01/S01"]
_listed = {c for v in PR_PACK_CODES.values() for c in v}
PR_PACK_CODES["VINTAGE-PR04"] += [c for c in PRV_CODES if c not in _listed]
for _code, _ps, _dir, _stem in (("VINTAGE-PR04", _P04, "pr04_vintage_promos", "prv"), ("VINTAGE-PR05", _P05, "pr05_vintage_promos", "pr05"),
                                ("VINTAGE-PR06", _P06, "pr06_vintage_promos", "pr06")):
    if _code in _shop_codes:     # explicit featured: _featured() reads only SET/0NN codes
        PACKS.append((_code, None, int(_ps.PACK["sort"]), list(_ps.PACK["featured"]), _ps.PACK["rates_from"], _dir,
                      f"{_stem}_logo.png", f"{_stem}_pack.png"))
# 1.8.29-T: the C3 packs come after the promo packs (engine SHOP_ROWS tiles 103+, after VINTAGE-PR06 102)
for _code, _d, _en, _jp, _sort, _rates, _stem in G_PACKS:
    if _code in _shop_codes and _code in C3_PACK_MOD:
        if not _jp:   # a C3 pack's Japanese title comes from its builder's hand-off, never guessed
            raise SystemExit(f"{_code}: G_PACKS has no Japanese title (fill it from the builder's hand-off)")
        PACKS.append((_code, None, _sort, list(_featured(_code, _d)), _rates, _d, f"{_stem}_logo.png", f"{_stem}_pack.png"))
# 1.8.33: Touken Ranbu packs after everything (engine SHOP_ROWS: Tristen 117 / 118, testers 91 / 92)
for _code, _d, _en, _jp, _sort, _rates, _stem in G_PACKS:
    if _code in _shop_codes and _code in TOUKEN_PACKS:
        PACKS.append((_code, None, _sort, list(_featured(_code, _d)), _rates, _d, f"{_stem}_logo.png", f"{_stem}_pack.png"))
# 1.8.25: the FC02 pack (Legion / Lock Break / LB4 promos) is the author's since DZ-BT12.3.0 (his packs.json FC02)
PACK_EXTRA_PREFIXES = {}
PACK_EXTRA_PREFIXES.update(PR_PACK_CODES)   # 1.8.25: the pack list is [code + "/"] + these exact codes
# our fixes to cards the AUTHOR'S package also has (1.1.0, user: "everything we have"): the installer builds these instead of
# theirs. Found 2026-11-07 by building their specs and comparing the ability rows with ours: every other card of theirs
# builds the same rows as our mods. "ours" = our spec in sets/<dir>; "patch" = their spec + our row patch (mods/<mod>
# mod.json notes, patch_rows.py) as "set" fields of one ability.
# DZ-BT12.1.1 (add-on 1.8.4): the author's 1.1.1 has the "also Link Joker" rows for Omega Glendios / Reverse Cradle on every
# Reverse unit of BT12-BT14 and their own rechecked rows, so "append" = THEIR spec + our last N rows (the hidden rows naming
# add-on cards: Halcion FC02/018's "also Link Joker" + its two rows); Kabukicongo BT13/010 is theirs now (same rows), and
# D-PR/1441 / 1442 were re-encoded by the author (their version wins).
REVERSE_UNITS = (*[f"BT12/{n}" for n in ("003", "S03", "007", "S07", "008", "S08")],
                 *[f"BT13/{n}" for n in ("001", "S01", "004", "S04", "005", "S05", "017", "S10", "019", "S11")],
                 *[f"BT14/{n}" for n in ("001", "006", "015", "018", "S01", "S06", "S11", "S12")])
REPLACE = []   # 1.8.25 (DZ-BT12.3.1): his Я cards carry Halcion's rows himself; ours appended them until 3.0 = duplicates now
# was: [(code, "append", 3) for code in REVERSE_UNITS]
# 1.8.25 (arma-icon session 2026-11-24): his 3.0 FC02 (our PR #16) writes the Legion 20000 seal as {i:54} = his Arma Arms badge; our
# sets/fc02 specs say {i:55}. Ours replace these 14 until he merges PR #17 (commit bdf16eab), then drop them. NOTE then: skip our
# badges whose names his icons.json already has, else they shift to 61-66 as duplicates.
_FC02_ICON_FIX = [(code, "ours", "fc02") for code in ("FC02/001", "FC02/002", "PR/0130", "PR/0132", "PR/0134", "PR/0136", "PR/0138",
                                                 "PR/0140", "PR/0146EN", "PR/0148EN", "PR/0159", "PR/0161", "PR/0166EN", "PR/0211EN")]
# DZ-BT12.3.1 merged PR #17 ({i:55} in his FC02): _FC02_ICON_FIX is no longer added to REPLACE
# 1.8.48 (card-fixer 2026-12-06, user bug): his EB11 (our PR #24) Witch ACTs retire first + "may" call to any RC; ours = the
# opponent reveals and MUST call over the chosen RC (G-FC02/028 shape). "ability" = his spec with OUR ability at that index
# (his texts kept, his Legion heart row added as for the other EB11 leaders). Drop when he merges the fix PR.
# 1.8.54 (adopt-1355 2026-12-11): DROPPED. His DZ-BT13.5.4 "Witches EB11/001, 004, 006 and 014 call over the way the cards say"
# (his eb11.c, v10.6.339 rows) is that fix; EB11 001 / S01 / 004 fall back to the "heart" path (his spec + Legion heart row).
# was: REPLACE += [("EB11/001", "ability", (1, "eb11")), ("EB11/S01", "ability", (1, "eb11")), ("EB11/004", "ability", (2, "eb11")),
#                  ("EB11/006", "ability", (0, "eb11")), ("EB11/014", "ability", (0, "eb11"))]
APPEND_FROM = ("bt12", "bt13", "author_vintage")   # where our specs of those cards are


PACK_TEXTS = {   # 1.8.14: (name, description) of packs with no mods/shared shop row, in shop_texts' style
    **{_ps.PACK["code"]: ({"en": _ps.PACK["name_en"], "jp": _ps.PACK["name_jp"]}, {"en": _ps.PACK["desc_en"], "jp": _ps.PACK["desc_jp"]})
       for _ps in (_P04, _P05, _P06)},   # 1.8.25: the promo sessions' texts (pack_step.py PACK)
    "G-FC01": ({"en": "[G-FC01] G Fighters Collection 2015", "jp": "【G-FC01】\nファイターズコレクション2015"},
               {"en": 'Included card examples: "Holy Dragon, Religious Soul Saver," "Moon Deity Who Governs Night, Tsukuyomi," and '
                      '"Absolution Lion King, Mithril Ezel."',
                "jp": "「神聖竜 レリジャス・ソウルセイバー」や「夜を統べる月神 ツクヨミ」、「浄罪の獅子王 ミスリルエイゼル」等が収録されています"}),
    "G-BT03": ({"en": "[G-BT03] Sovereign Star Dragon", "jp": "【G-BT03】\n覇道竜星"},
               {"en": "Booster pack with Shadow Paladin, Gold Paladin, Kagero, Murakumo, Link Joker and Dark Irregulars.",
                "jp": "シャドウパラディン・ゴールドパラディン・かげろう・むらくも・リンクジョーカー・ダークイレギュラーズを収録したブースターパックです"}),
}
for _n in (x for pair in PACK_TEXTS.values() for x in pair):
    _n["zh-hans"] = _n["zh-hant"] = _n["jp"]


def make_pack_texts():
    """1.8.16: (name, description) of the G_PACKS in this profile, in PACK_TEXTS' style: the title + the featured cards' names
    (their specs in sets/<folder>/cards)."""
    for code, d, en, jp, *_ in G_PACKS:
        if code not in _shop_codes:
            continue
        f = list(_featured(code, d).values())
        name = {"en": f"[{code}] {en}", "jp": f"【{code}】\n{jp}"}
        desc = {"en": f'Included card examples: "{f[0][0]}," "{f[1][0]}," and "{f[2][0]}."',
                "jp": f"「{f[0][1]}」や「{f[1][1]}」、「{f[2][1]}」等が収録されています"}
        for n in (name, desc):
            n["zh-hans"] = n["zh-hant"] = n["jp"]
        PACK_TEXTS[code] = (name, desc)


def add_legion_heart_row(conv):
    """1.8.15 (user 2026-11-19): a card whose text has a Legion ACT gets g_grants.LEGION_HEART_ROW (event 186, 2+ cards of
    grade <= 3 on the VC circle by filter 19, choose one -> action 948, engine vt49), as donor_build.build_specs adds it to
    our own mods. The add-on ships specs; the author's installer builds the row from "from" / "entries" / "clear" / "set"."""
    import copy
    from g_grants import LEGION_HEART_ROW
    act = re.compile(r"\{ACT\}\{\{VC\}\}:(\{i:5[5-9]\}|\[?Legion)")
    abl = conv.get("abilities") or []
    if not any(act.search(a.get("text") or "") for a in abl if isinstance(a, dict)):
        return False
    if any(isinstance(a, dict) and a.get("_note") == LEGION_HEART_ROW["_note"] for a in abl):
        return False
    conv["abilities"] = abl + [copy.deepcopy(LEGION_HEART_ROW)]
    return True


def add_eot_rows(conv, code):
    """1.8.46 (card-fixer 2026-12-05): g_grants.eot_target_rows on the shipped spec, as donor_build.build_specs does for our mods
    (EOT_TARGETS 0x86 -> 0x7b / 0x6b, EOT_HOLD, ROW_SETS). 1.8.45-T shipped the old rows: Stationery Hero / Balaurl never retired.
    Copies the ability dicts first (the spec's own dicts may be read again for a reprint). True when changed."""
    from types import SimpleNamespace
    from g_grants import eot_target_rows
    abl = [dict(a) if isinstance(a, dict) else a for a in conv.get("abilities") or []]
    if not eot_target_rows(SimpleNamespace(abilities=abl), code):
        return False
    conv["abilities"] = abl
    return True


# donor_modtool.build_ability's rules after "set" that the add-on mirrors (pin_rule_fields). The author's installer has none of
# them, so a rule missing here ships the unfixed row (1.8.47-T: CC 16 + GB 27 rows). gate_rules_mirrored stops the build.
MIRRORED_RULES = {"_gb_single_gate", "_cc_on_selected"}
_RULE_HELPERS = {"_entry_ref", "_value"}          # build_ability's helpers, not row rules


def gate_rules_mirrored():
    """card-fixer 2026-12-06 (commander): a new donor_modtool rule fails the add-on build until it is mirrored here"""
    import inspect
    import modtool
    called = set(re.findall(r"\b(_[a-z][a-z0-9_]*)\(", inspect.getsource(modtool.build_ability))) - _RULE_HELPERS
    if called != MIRRORED_RULES:
        return [f"donor_modtool.build_ability calls {sorted(called - MIRRORED_RULES)} / no longer calls "
                f"{sorted(MIRRORED_RULES - called)}: mirror the rule in make_tester_addon.pin_rule_fields (the add-on ships "
                "specs, the author's installer does not run our rules), then update MIRRORED_RULES"]
    return []


def rule_pins(row):
    """{set path: value} of the fields _gb_single_gate / _cc_on_selected decide, read from OUR built row (raw 7144 bytes):
    GB 1/2/3 rows: every used condition slot that is kind 0 (the gate turned to true, or one that was true already);
    Counter Charge on a chosen damage card: the select it picks with and the effect's target / amount"""
    import abilities as A
    pins = {}
    if A.get(row, "keyword") in (15, 16, 31):
        for k in range(A.STEPS):
            for c in range(A.get(row, f"steps[{k}].conditions_count")):
                p = f"steps[{k}].conditions[{c}]"
                if A.get(row, p + ".kind") == 0:
                    pins.update({f"{p}.{f}": A.get(row, f"{p}.{f}") for f in ("kind", "zone", "count", "count_compare")})
    for k in range(A.STEPS):
        for i in range(A.get(row, f"steps[{k}].effects_count")):
            e = f"steps[{k}].effects[{i}]"
            s = (A.get(row, e + ".target") >> 16) - 0x1B
            if A.get(row, e + ".action") != 6 or not 0 <= s < 3 or A.get(row, f"steps[{k}].selects[{s}].zone") != 0x70003:
                continue
            q = f"steps[{k}].selects[{s}]"
            pins[f"steps[{k}].selects_count"] = A.get(row, f"steps[{k}].selects_count")
            pins.update({q + f: A.get(row, q + f) for f in (".zone", ".number", ".cond_kind", ".cond_count")})
            pins.update({e + f: A.get(row, e + f) for f in (".target", ".amount")})
    return pins


def _same(a, b):
    try:
        return a is not None and (int(a, 0) if isinstance(a, str) else int(a)) == b
    except (TypeError, ValueError):
        return False


def pin_rule_fields(conv, raw_rows):
    """card-fixer 2026-12-06 (alpha Touken report): the rule fields of our built rows as explicit "set" values on the shipped
    spec ("set" is applied last by the author's installer, so they win). raw_rows = {ability index: raw row} of this card in
    its built mod. Returns the changes, or None when a built row that needs a pin has no spec ability to carry it."""
    abl = list(conv.get("abilities") or [])
    done = []
    for i, row in sorted(raw_rows.items()):
        pins = rule_pins(row)
        if not pins:
            continue
        if i >= len(abl) or not isinstance(abl[i], dict):
            return None
        cur = abl[i].get("set") or {}
        new = {k: v for k, v in pins.items() if not _same(cur.get(k), v)}
        if new:
            abl[i] = {**abl[i], "set": {**cur, **new}}
            done.append(f"#{i} {len(new)} field(s)")
    conv["abilities"] = abl
    return done


# 1.8.17 (donor DZ-BT12.2.3): the author's BanG Dream! name parts 410-423 are numbers our sets use for other names. Author first:
# in the add-on ours move to 488-501 (reserved on gfix_board.md). Only the add-on: the loader and vgsim keep our numbers.
PART_REMAP = {410: 488, 411: 489, 412: 490, 413: 491, 414: 492, 415: 493, 416: 494, 417: 495, 418: 496, 419: 497, 420: 498,
              421: 499, 422: 500, 423: 501,
              # 1.8.28 (adopt-13, donor DZ-BT13.0.5): his DZ-BT13 cards declare parts 430-438 (Alphard, Berucrea, Magick Caster,
              # LettiaMateS, Odium, Amorta, Odium|Amorta, Putzen Schwestern, Draconis); ours (Shirayuki ... Dorint) -> 510-518
              430: 510, 431: 511, 432: 512, 433: 513, 434: 514, 435: 515, 436: 516, 437: 517, 438: 518,
              # 1.8.29-T (ids-sprites, donor DZ-BT13.1.0): his VGR cards declare 439 Shirley / 440 Mira; ours (Magatsu /
              # Claret Sword Dragon, vintage_g_bt02) -> 519 / 520
              439: 519, 440: 520,
              # 1.8.42 (adopt-13.3.1, donor DZ-BT13.3.0): his D-PR/382 declares 521 Fujin Raijin (+ 536-538); ours 521 Luxury Wave -> 539
              521: 539,
              # 1.8.57 (adopt-1400, donor DZ-BT14.0.0): his Yakuza cards declare 566 Kazuma Kiryu / 567 Akira Nishikiyama; Kaleb's
              # 566 God Hand / 567 Sora -> 398 / 399 (free in his 14.0.0 and ours, below the 521+ we told him is his)
              566: 398, 567: 399}


def _replace_pairs(flat):
    """(replace key, value key) of every effect pair (an effect's replace / replace_value = {type, value}, as 77 / 701 / 1972
    read it); 2026-12-08: G-BT14/001 Gyze's race pair was never remapped (128 shipped where the race is 130 on I:)"""
    return [(k, k + "_value") for k in flat if k.endswith(".replace") and k + "_value" in flat]


def _filter_pairs(flat):
    """(filter key, value key) of every filter field in a decoded row (abilities.decode keys = the spec "set" paths)"""
    return [(k, k + "_value") for k in flat if "filter" in k.rsplit(".", 1)[-1] and not k.endswith(("_value", "filters"))
            and k + "_value" in flat]


def rows_913_is(built_rows):
    """(card id, ability index, filter key) of every row using filter 913 with the IS bit (value | 0x100, gc1.c GC1_913_IS)"""
    return [(cid, i, k) for cid, rows in built_rows.items() for i, f in rows.items() for k, vk in _filter_pairs(f)
            if f[k] & 0xFFFF == 913 and f[vk] & 0x100]


def gate_913_is(mod, built_rows, engine_bytes):
    """g-engine 2026-11-26 port trap: an engine without GC1_913_IS reads 913 | 0x100 as 'NOT chosen, no list' = EVERY card
    passes. The self test string below is compiled only with GC1_913_IS, so its absence in the dll refuses the set."""
    hits = rows_913_is(built_rows)
    if hits and b"913 IS:" not in engine_bytes:
        return [f"{mod}: {len(hits)} row(s) use filter 913 IS (e.g. card {hits[0][0]} #{hits[0][1]}) but the add-on engine has "
                "no GC1_913_IS: every card would pass them"]
    return []


def rows_gz_counts(built_rows):
    """(card id, ability index, key) of every select whose count word is gc1.c number 963 / 964 (GC1_GZ_COUNTS)"""
    return [(cid, i, k) for cid, rows in built_rows.items() for i, f in rows.items() for k, v in f.items()
            if k.endswith(".number") and ".selects[" in k and isinstance(v, int) and (v >> 16) & 0xFFFF in (963, 964)]


def gate_gz_counts(mod, built_rows, engine_bytes):
    """g-engine 2026-11-27 port trap: an engine without GC1_GZ_COUNTS reads count 963 / 964 as a literal 'up to 963' = every
    card. The self test string below is compiled only with GC1_GZ_COUNTS, so its absence in the dll refuses the set."""
    hits = rows_gz_counts(built_rows)
    if hits and b"963: two for each" not in engine_bytes:
        return [f"{mod}: {len(hits)} select(s) count with number 963 / 964 (e.g. card {hits[0][0]} #{hits[0][1]}) but the add-on "
                "engine has no GC1_GZ_COUNTS: the select would take every card"]
    return []


def gate_stride_effect(mod, built_rows, engine_bytes):
    """g-engine 2026-11-27 port trap: action 968 (gunits.c GU_STRIDE_EFFECT, Stride by an effect) means nothing to an engine without
    it (the G unit just stays in the G zone). Its self test string is compiled only with GU_STRIDE_EFFECT."""
    hits = [(cid, i) for cid, rows in built_rows.items() for i, f in rows.items()
            if any(k.endswith(".action") and v in (968, 1968) for k, v in f.items())]
    if hits and b"968: FightActStride built" not in engine_bytes:
        return [f"{mod}: {len(hits)} row(s) use action 968 (Stride by an effect, e.g. card {hits[0][0]} #{hits[0][1]}) but the "
                "add-on engine has no GU_STRIDE_EFFECT"]
    return []


def gate_kaleb(mod, engine_bytes):
    """ours 2026-12-10: Kaleb's sets need kaleb_clan.c / kaleb_points.c / kaleb_xaccess.c (their rows use clan 28, filter 931,
    conditions / actions / numbers / events 2790-2799); an engine built without VGDD2_ADDON_KALEB=1 would leave them dead."""
    if mod not in KALEB_MODS:
        return []
    need = (b"kaleb: a TD01 card is also Tetsugai (28)", b"kaleb: point counters (hit +1, max 5, cleared at the end of your turn)",
            b"kaleb: X-Access skips the Stride act (event 2798 to the card)",
            b"kaleb: action 2795 - one G Order a turn",                    # 2026-12-11: the G Orders (020) need condition 2795
            b"kaleb: action 2796 unhomes only the face-up G Order (then the game's action 20 keeps it in the drop)",   # 2026-12-12:
            b"kaleb: event 24 (attack hits) counted from fire_list_hook (the live attacker's owner)")   # 020 rows' 2796; Tap's hit
    miss = [n.decode() for n in need if n not in engine_bytes]
    return [f"{mod}: the add-on engine lacks Kaleb's pieces ({miss[0]}...): build it with VGDD2_ADDON_KALEB=1"] if miss else []


def gate_cost_971(mod, built_rows, engine_bytes):
    """card-fixer 2026-12-01 (user bug 10, Ziegenburg): a cost amount of gc1.c number 971 (the opponent's rear-guards) is a literal
    971 to an engine without it. Its self test string is compiled only with that piece."""
    hits = [(cid, i) for cid, rows in built_rows.items() for i, f in rows.items()
            if any(".costs[" in k and k.endswith(".cost") and isinstance(v, int) and (v >> 16) & 0xFFFF == 971 for k, v in f.items())]
    if hits and b"971: the opponent's rear-guards" not in engine_bytes:
        return [f"{mod}: {len(hits)} cost(s) pay number 971 (e.g. card {hits[0][0]} #{hits[0][1]}) but the add-on engine has no "
                "971 (the opponent's rear-guards): the cost would ask for 971 cards"]
    return []


def remap_parts_in_rows(conv, rows, remap, ftype=2, replace=False):
    """A name-part filter (type 2) of OUR built row whose value moves gets an explicit "set" at that exact path: "set" is applied
    last by the author's installer, so it wins whether the value came from "from", "entries" or a super: row. rows = {index:
    abilities.decode(row)} of this card in its built mod. Returns the paths changed, or None when the rows do not line up."""
    abl = conv.get("abilities") or []
    done = []
    for i, flat in sorted(rows.items()):
        for fk, vk in _filter_pairs(flat) + (_replace_pairs(flat) if replace else []):
            # low half = filter type; a join flag in the high half (0x10002, "when your vanguard with X attacks" triggers) is still a
            # name part (2026-12-01 card-fixer: Jannat / Reseph kept 418 / 423 = the author's BanG Dream parts, user bugs 5 + 9)
            if flat[fk] & 0xFFFF == ftype and flat[vk] in remap:
                # a built row the spec does not list (a reprint's rows come from its "base", donor_build's added rows):
                # no "set" can reach it, so the build stops instead of shipping the old number
                if i >= len(abl) or not isinstance(abl[i], dict):
                    return None
                abl[i].setdefault("set", {})[vk] = remap[flat[vk]]
                done.append(f"#{i} {vk} {flat[vk]}->{remap[flat[vk]]}")
    return done


def shift_badges(conv, badge_map):
    """{i:N} card-text badges of ours renumbered by badge_map {our code: shipped code} in every text of the spec"""
    pat = re.compile(r"\{i:(\d+)\}")
    def fix(o):
        if isinstance(o, str):
            return pat.sub(lambda m: f"{{i:{badge_map.get(int(m.group(1)), int(m.group(1)))}}}", o)
        if isinstance(o, list):
            return [fix(x) for x in o]
        if isinstance(o, dict):
            return {k: fix(v) for k, v in o.items()}
        return o
    return fix(conv)


def mod_dir(mod):
    """mods/<mod>, or output/test_mods/<mod> for a set that is only in the tester pack (1.8.14: G-LD01 / G-FC01 / G-BT03 are
    kept out of mods/, which the loader install builds its presets from; run_set.mod_path does the same)"""
    import os
    ov = os.environ.get("VGDD2_ADDON_MOD_OVERRIDE")   # 1.8.15: staged copies of some sets (tools/addon/stage_legion_heart.py)
    p = GAME / "Modding Stuff" / "source" / "mods" / mod
    p = p if p.exists() else WORK / "output" / "test_mods" / mod
    # 2026-11-22: a set rebuilt with build_mods.py --test-mods (vintage_fc02 0.3.26) is newer in test_mods than in mods/ (installed
    # 0.3.25): VGDD2_ADDON_FROM_TEST_MODS="mod1,mod2" takes those from output/test_mods
    if mod in {m.strip() for m in os.environ.get("VGDD2_ADDON_FROM_TEST_MODS", "").split(",") if m.strip()}:
        p = WORK / "output" / "test_mods" / mod
        if not (p / "mod.json").exists():
            raise SystemExit(f"VGDD2_ADDON_FROM_TEST_MODS: {p} has no mod.json")
        print(f"mod {mod}: from output/test_mods (VGDD2_ADDON_FROM_TEST_MODS), version {json.loads((p / 'mod.json').read_text(encoding='utf-8'))['version']}")
        return p          # beats the 1.8.15 staged copy too (fc02 0.3.26 has the 19 Legion heart rows itself, checked 2026-11-22)
    if ov and (Path(ov) / mod).exists():
        # 1.8.17-T (2026-11-21): a staged copy OLDER than the set's real build is stale (G-BT02: the 11-19 heart-pick copy of 0.1.0
        # also said 0.1.1, the Phoeniciax-fix build 0.1.1 is newer and has the heart rows itself): the real build wins
        rows = "compiled/ability_rows.bin"
        if (p / rows).exists() and (p / rows).stat().st_mtime > (Path(ov) / mod / rows).stat().st_mtime:
            print(f"mod {mod}: the staged copy in {ov} is older than {p}: using {p}")
            return p
        return Path(ov) / mod
    return p


def shop_texts(tile):
    """Name and description of one of our packs, as the game shows them (en + jp): mods/shared with shop_texts.json applied,
    as build_presets does (a set rebuild writes its own "(fan-made)" text into mods/shared; 1.1.1's first build took it)."""
    out = {}
    for lang, rel in (("en", "language/en/table/common/supply/supply_list.mbb"), ("jp", "table/common/supply/supply_list.mbb")):
        t = tbb.Tbb(shop_style.apply((GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / rel).read_bytes(), lang))
        out[lang] = (t.sections[0].get(tile), t.sections[1].get(tile))
    name = {"en": out["en"][0], "jp": out["jp"][0].replace("", "\n")}
    desc = {"en": out["en"][1], "jp": out["jp"][1]}
    for n in (name, desc):
        n["zh-hans"] = n["zh-hant"] = n["jp"]
    return name, desc


def read_assignment(path, name):
    import ast
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit(f"{name} not in {path}")


# 1.8.30 (icons-6, user 2026-11-28): the game draws U+E07C + N as sprite N + 74, so only GB1-3 have pictures (N 4 = the bare GB,
# N 8 = the circled "2" of the counts): GB4 / GB8 are badges of ours. Badge words opening a text -> our badge (G-BT10+ specs kept
# "[G Guardian]" as words). Codes = build_text_icons.BADGES; shift_badges moves them to the shipped codes (13.1.0: 65-68).
GB_BADGES = {4: 62, 8: 63}
BADGE_WORDS = [(re.compile(r"\[G Guardian\]|【Ｇガーディアン】"), "{i:60}"),   # 2026-12-01 (user: Tara G-BT10/100): anywhere, not only first
               # 2026-11-29 (user screenshot, Zoa G-EB02/001 on 1.8.31-T): the Zeroth Dragons open with "[UStride]" / "[Ultimate Stride]"
               (re.compile(r"^(?:Ultimate \{i:30\}|\[UStride\]|\[Ultimate Stride\]|【究極超越】)"), "{i:61}")]
if os.environ.get("VGDD2_ADDON_KALEB") == "1":   # ours 2026-12-10: Kaleb's X-Access keyword logo (the user's picture), only with his sets
    if not any(b[1] == "X-Access" for b in build_text_icons.BADGES):
        assert build_text_icons.BADGES[-1][0] == 63, "build_text_icons.BADGES grew: give X-Access the next code"
        build_text_icons.BADGES.append((64, "X-Access", WORK / "sets" / "kaleb_gstd01_wings_that_guide_home" / "icons" / "x_access.png"))
    BADGE_WORDS.append((re.compile(r"^\[X-Access\]"), "{i:64}"))
assert {build_text_icons.BADGES[c - 50][1] for c in (60, 61, *GB_BADGES.values())} == {
    "G Guardian", "Ultimate Stride", "Generation Break 4", "Generation Break 8"}


def convert(spec, by_code=None):
    s = {k: spec[k] for k in KEEP if k in spec}
    for key in ("art", "art_jp"):
        if s.get(key):
            s[key] = "art/" + Path(s[key]).name
    abilities = spec.get("abilities")
    # a printing whose spec keeps only the text (DZ-BT12/FR39, SR38): its rows are its source card's. The author's installer
    # needs a "from" on every ability (KeyError 'from' at card 2039 of 3066 in 1.6.0-1.6.2: the install stopped there)
    source = (by_code or {}).get(spec.get("_printing_of"))
    if abilities and any("from" not in a for a in abilities) and source and source.get("abilities"):
        abilities = source["abilities"]
    if abilities is not None:
        s["abilities"] = [{k: a[k] for k in ABILITY_KEEP if k in a} for a in abilities]
        # user 2026-11-18 (screenshot): "{GB:1}" showed as raw text. The author's abilities.markup has no GB (ours does): write
        # the badge itself, U+E07C + N, as ours makes it (the retail G cards' form, D-SS03/001); his markup passes it through
        for a in s["abilities"]:
            for key in ("text", "text_jp"):
                if isinstance(a.get(key), str):
                    a[key] = re.sub(r"\{GB:(\d)\}", lambda m: (f"{{i:{GB_BADGES[int(m.group(1))]}}}" if int(m.group(1)) in GB_BADGES
                                                            else "" + chr(int(m.group(1)))), a[key])
                    for words, badge in BADGE_WORDS:
                        a[key] = words.sub(badge, a[key])
    return s


def abilities_without_from(conv):
    return [i for i, a in enumerate(conv.get("abilities") or []) if "from" not in a]


def webp_pictures(folder, *refs):
    """1.8.4: every .png in folder -> lossless WebP (72 % of the PNG, checked pixel-equal; the author's DZ-BT12.1.1 install.exe
    reads WebP), "../addon/packs/X.png" in refs (lists / dicts, changed in place) -> .webp"""
    names = {}
    for png in sorted(folder.glob("*.png")):
        rgba = Image.open(png).convert("RGBA")
        webp = png.with_suffix(".webp")
        rgba.save(webp, "WEBP", lossless=True, exact=True, method=6)
        if Image.open(webp).convert("RGBA").tobytes() != rgba.tobytes():
            raise SystemExit(f"{webp.name}: lossless WebP does not give the PNG's pixels back")
        png.unlink()
        names[png.name] = webp.name

    def walk(x):
        items = x.items() if isinstance(x, dict) else enumerate(x)
        for k, v in list(items):
            if isinstance(v, str) and v.startswith("../addon/packs/") and v.rsplit("/", 1)[1] in names:
                x[k] = v.rsplit("/", 1)[0] + "/" + names[v.rsplit("/", 1)[1]]
            elif isinstance(v, (dict, list)):
                walk(v)
    for r in refs:
        walk(r)


# 1.8.19 (2026-11-23): the id map of the DZ-BT12.2.7 move (str old -> new), shipped so the installer converts saves
_moves = sorted((WORK / "output" / "backups").glob("renumber_author_227_*/id_map.json"))
ID_MOVES = json.loads(_moves[-1].read_text(encoding="utf-8")) if _moves else {}
# 1.8.25 (DZ-BT12.3.0, 2026-11-24): our G-EB01 ... G-CMB01 20000-20999 -> +11000 (31241-31965) (renumber_author_230.py); shipped as a 2nd set
_moves230 = sorted((WORK / "output" / "backups").glob("renumber_author_230_*/id_map.json"))
ID_MOVES_230 = json.loads(_moves230[-1].read_text(encoding="utf-8")) if _moves230 else {}
# 1.8.28 (DZ-BT13.0.3 / 13.0.5, 2026-11-27, adopt-13 + ids-sprites): our promo DZ-BT13/088 Durable Pacifist (18701, sets/pr) is
# his DZ-BT13/088 (21288): ours is dropped (author first) and saves / user decks take HIS id. Shipped UNFILTERED: the target is
# the author's card, not one of ours (the 227 / 230 sets keep only targets this add-on ships)
ID_MOVES_1303 = {"18701": 21288}
# 1.8.42 (DZ-BT13.3.1, 2026-12-03): his DZ-SS13 / DZ-SS14 + promos own 28001-28354: our Touken Ranbu G-TB01 / G-TTD01 / G-TB02
# 28001-28265 -> +1000 (29001-29265), map written by the renumber (output/backups/renumber_author_1331/id_map.json)
_moves1331 = WORK / "output" / "backups" / "renumber_author_1331" / "id_map.json"
ID_MOVES_1331 = json.loads(_moves1331.read_text(encoding="utf-8")) if _moves1331.exists() else {}
# 1.8.57 (DZ-BT14.0.0, 2026-12-14): his DZ-BT14 owns 28801-29188 (and we told him 28000-29900 is his): Touken 29001-29265 -> -1500
# (27501-27765), map from tools/mod_pipeline/renumber_author_1400.py. A save never converted by "1331" goes straight to the new id
# (its "1331" targets follow the move); one already converted takes "1400" next.
_moves1400 = WORK / "output" / "backups" / "renumber_author_1400" / "id_map.json"
ID_MOVES_1400 = json.loads(_moves1400.read_text(encoding="utf-8")) if _moves1400.exists() else {}
ID_MOVES_1331 = {k: ID_MOVES_1400.get(str(v), v) for k, v in ID_MOVES_1331.items()}


def vintage_fillers(src, dst):
    """1.8.25 (DZ-BT12.3.0): his modtool.deck_updates skips a taken index with "filler_recipes" (hidden recipe rows) for standard
    decks only. His D-TTD02 / D-TTD03 (standard) take index 133 / 134 = the next vintage rows, so our TD14 needs the same skip on the
    vintage table (index = 100 + row). His file + that one generalisation; each anchor once (his file changed -> the build stops)."""
    c = src.read_text(encoding="utf-8")
    for old, new in (("        while reg == 'standard' and idx in used_index and fillers:\n",
                      "        while idx in used_index and fillers:   # add-on 1.8.25: vintage too (TD14 past D-TTD02 / 03)\n"),
                     ("            row = len(t.sections[0].rows)\n            idx = row\n",
                      "            row = len(t.sections[0].rows)\n            idx = 100 + row if reg == 'vintage' else row\n")):
        if c.count(old) != 1:
            raise SystemExit(f"modtool.py: anchor found {c.count(old)}x: {old[:70]!r}")
        c = c.replace(old, new)
    dst.write_text(c, encoding="utf-8")
    print("source/modtool.py: his + vintage filler recipes")


def green_effcolor(src, dst):
    """His effcolor.py + two JOBS (eff_fight_frame_9002 / 9012 = his red frames recoloured green, rows 186-189) that the vt67 engine's
    "G guard green" palette plays on a G zone card's border. The installer's "Recolouring effects" step writes them into the
    archive. Each anchor must be there once (his file changed -> the build stops)."""
    c = src.read_text(encoding="utf-8").replace("\r\n", "\n")

    def sub(old, new, n=1):
        nonlocal c
        if c.count(old) != n:
            raise SystemExit(f"effcolor.py: anchor found {c.count(old)}x (want {n}): {old[:70]!r}")
        c = c.replace(old, new)
    sub("\nJOBS = [\n", "\nJOBS = [\n"
        "    # add-on 1.8.20-T: G guard by pick (engine gunits.c / effcolor.c palette \"G guard green\"): a G zone card's border in green\n"
        "    {'name': 'eff_fight_frame_9002', 'base': 'eff_fight_frame_0002', 'ref': 'eff_fight_frame_0001',\n"
        "     'colors': RED_FRAME, 'rows': [186, 187], 'recolor': 'g_guard_green'},\n"
        "    {'name': 'eff_fight_frame_9012', 'base': 'eff_fight_frame_0012', 'ref': 'eff_fight_frame_0011',\n"
        "     'colors': RED_FRAME, 'rows': [188, 189], 'recolor': 'g_guard_green'},\n")
    sub("PARSED_JOBS = [\n", "GREEN_HUE = 120.0      # the AUTO skill burst green (eff_fight_skill_cutin_0012: 00ff00)\n\n\n"
        "def g_guard_green(hexrgb):\n    \"\"\"The red frame's colour with a green hue (saturation and brightness kept).\"\"\"\n"
        "    import colorsys\n"
        "    r, g, b = (int(hexrgb[i:i + 2], 16) / 255 for i in (0, 2, 4))\n    _, s, v = colorsys.rgb_to_hsv(r, g, b)\n"
        "    r, g, b = colorsys.hsv_to_rgb(GREEN_HUE / 360.0, s, v)\n"
        "    return '%02x%02x%02x' % (round(r * 255), round(g * 255), round(b * 255))\n\n\n"
        "def _recolor(job):\n    return globals()[job.get('recolor', 'link_joker')]\n\n\nPARSED_JOBS = [\n")
    sub("            out[k:k + 3] = bytes.fromhex(link_joker(c))\n", "            out[k:k + 3] = bytes.fromhex(_recolor(job)(c))\n")
    sub("'spots': [(k, c, link_joker(c)) for k, c in spots]})", "'spots': [(k, c, _recolor(job)(c)) for k, c in spots]})")
    if "RED_FRAME" not in c.split("\nJOBS = [")[0]:
        raise SystemExit("effcolor.py: RED_FRAME is not defined before JOBS")
    import ast
    ast.parse(c)
    dst.write_text(c, encoding="utf-8")
    print(f"source/effcolor.py: his + the G guard green frames 9002 / 9012")


def built_rows_of(mod):
    """(card id -> {ability index: decoded row}, card id -> {ability index: raw row}) of our built mod."""
    import abilities                 # tools/donor_modtool
    built_rows = {}                  # card id -> {ability index: decoded row} of our built mod (for PART_REMAP)
    built_raw = {}                   # card id -> {ability index: raw row} (pin_rule_fields: decode drops zero fields)
    rb = (mod_dir(mod) / "compiled" / "ability_rows.bin").read_bytes()
    for at in range(0, len(rb), 7144):
        f = abilities.decode(rb[at:at + 7144])
        built_rows.setdefault(f["card_id"], {})[f.get("index", 0)] = f
        built_raw.setdefault(f["card_id"], {})[f.get("index", 0)] = rb[at:at + 7144]
    return built_rows, built_raw


def badges_of(author):
    """(our badge code -> shipped code, his badge codes, his badge name -> code) for the author package."""
    his_badge_rows = json.loads((author / "data" / "icons" / "icons.json").read_text(encoding="utf-8")).get("badges", [])
    his_badges = [b["code"] for b in his_badge_rows]
    his_by_name = {b.get("name"): b["code"] for b in his_badge_rows}
    our_badge_rows = [(code, bname) for code, bname, src in build_text_icons.BADGES if src.parent != build_text_icons.DONOR]
    our_badges = [code for code, _ in our_badge_rows]
    # 1.8.25 (DZ-BT12.3.1): a badge of ours he ships under the same name is HIS (not shipped, texts point at his code); the rest
    # follow his last badge in order (3.1: his 55-59 = our Legion seals, 60-62 Imaginary Gift -> our G Guardian 60 -> 63)
    badge_map, nxt = {}, max(his_badges, default=49) + 1
    for code, bname in our_badge_rows:
        if bname in his_by_name:
            badge_map[code] = his_by_name[bname]
        else:
            badge_map[code], nxt = nxt, nxt + 1
    return badge_map, his_badges, his_by_name


def card_conv(spec, mod, set_specs, built_rows, built_raw, tokens, badge_map, super_all, super_used, problems, part_moves,
              first_parts=None):
    """One add-on card spec -> the JSON the pack ships: main()'s per-card steps, shared with fix_card.py (one-card fix).
    built_rows / built_raw = built_rows_of(mod); first_parts = the set's name parts (its first card only);
    problems / part_moves / super_used are filled in."""
    conv = convert(spec, set_specs)
    # 1.8.19: a mod not rebuilt since the DZ-BT12.2.7 move (mods/dzbt12's Dinofest) still has the old id
    old_id = next((int(k) for k, v in ID_MOVES.items() if v == spec["id"]), None)
    moved = remap_parts_in_rows(conv, built_rows.get(spec["id"]) or built_rows.get(old_id, {}), PART_REMAP)   # 1.8.17, before the heart row
    if moved is None:
        problems.append(f"{spec['code']}: built rows {sorted(built_rows.get(spec['id'], {}))} do not line up with "
                        f"{len(conv.get('abilities') or [])} spec abilities (name part remap)")
    elif moved:
        part_moves.append(f"{spec['code']}: {', '.join(moved)}")
    # 1.8.42: our G races 127-133 -> 129-135 (RACE_REMAP): race filters (type 7) of the built rows + the card's own races
    rrows = built_rows.get(spec["id"]) or built_rows.get(old_id, {})
    rmoved = remap_parts_in_rows(conv, rrows, RACE_REMAP, 7, replace=True)   # 2026-12-08: effect pairs too
    r930 = remap_parts_in_rows(conv, rrows, RACE_REMAP, 930, replace=True)   # gc1.c filter 930 = NOT race V (Gyze call ban)
    rmoved = None if rmoved is None or r930 is None else rmoved + r930
    if rmoved is None:
        problems.append(f"{spec['code']}: built rows do not line up with the spec abilities (race remap)")
    elif rmoved:
        part_moves.append(f"{spec['code']}: races {', '.join(rmoved)}")
    st = conv.get("stats")
    if st and any(st.get(rk) in RACE_REMAP for rk in ("race", "race2")):
        conv["stats"] = st = dict(st)   # a copy: the spec's own dict may be read again (a reprint's base)
        for rk in ("race", "race2"):
            if st.get(rk) in RACE_REMAP:
                st[rk] = RACE_REMAP[st[rk]]
    if not os.environ.get("VGDD2_ADDON_HEART_MODS") or mod in os.environ["VGDD2_ADDON_HEART_MODS"].split(","):
        add_legion_heart_row(conv)   # 1.8.15: the hidden "choose the heart" row of a Legion leader (g_grants.py);
        #                            the env list limits it to the sets the user approved (1.8.15: 9 sets)
    if add_eot_rows(conv, spec["code"]):   # 1.8.46: g_grants EOT_TARGETS / EOT_HOLD / ROW_SETS (1.8.45 shipped without)
        part_moves.append(f"{spec['code']}: g_grants end-of-turn / row sets")
    # 1.8.48: donor_modtool _gb_single_gate / _cc_on_selected (1.8.47-T shipped 43 rows without)
    pinned = pin_rule_fields(conv, built_raw.get(spec["id"]) or built_raw.get(old_id, {}))
    if pinned is None:
        problems.append(f"{spec['code']}: a built row needing a GB / Counter Charge pin has no spec ability")
    elif pinned:
        part_moves.append(f"{spec['code']}: GB gate / CC pins {', '.join(pinned)}")
    for a in conv.get("abilities") or []:
        # 1.8.16-T: every super: row the ability names, not only "from" (G-TD09/014's "steps" took
        # super:14604#2:0, which was not shipped: the author's installer stopped after removing the old install)
        for key in sorted(set(re.findall(r"super:(\d+#\d+)", json.dumps(a)))):
            if key in super_all:
                super_used[key] = super_all[key]
            else:
                problems.append(f"{spec['code']}: super:{key} is in no sets/*/_data/super_rows.json")
    if abilities_without_from(conv):
        problems.append(f"{spec['code']}: abilities {abilities_without_from(conv)} have no \"from\" "
                        "(the author's installer stops on them)")
    # no pinned choice labels: the author's installer numbers its own cards' labels while it installs, so any
    # number of ours can be taken (1.6.0: DZ-BT12/FR01 label 1200); without label_ids it picks free ones
    for ch in conv.get("choices") or []:
        ch.pop("label_ids", None)
    if spec["id"] in tokens:
        conv["token"] = {k: tokens[spec["id"]][k] for k in ("row", "count", "position", "kind")}
    if conv.get("name_parts"):   # 1.8.17: a spec's own declarations move with PART_REMAP too
        conv["name_parts"] = {str(PART_REMAP.get(int(k), int(k))): v for k, v in conv["name_parts"].items()}
    if first_parts:              # the set's name parts ride on its first card
        conv["name_parts"] = {**first_parts, **(conv.get("name_parts") or {})}
    if any(k != v for k, v in badge_map.items()):   # 1.8.17 / 1.8.25: our badges follow his (by name)
        conv = shift_badges(conv, badge_map)
    return conv


def main():
    if C3_LEFT_OUT:   # 1.8.29-T: name every C3 set not handed over (VGDD2_ADDON_C3_READY)
        print(f"C3 LEFT OUT (not handed over vgsim-tested): {', '.join(C3_LEFT_OUT)}")
    author = Path(sys.argv[1]).resolve()
    theirs = json.loads((author / "data" / "package.json").read_text(encoding="utf-8"))
    if "addon" in theirs:   # a folder the add-on was installed from: his own file is the copy addon_install kept
        theirs = json.loads((author / "data" / "package.author.json").read_text(encoding="utf-8"))
        if "addon" in theirs:
            raise SystemExit("data/package.author.json is not the author's file: use a clean author package")
    their_codes, their_ids = {c["code"] for c in theirs["cards"]}, {c["id"] for c in theirs["cards"]}
    their_parts = {}                 # parts the author's own specs declare (DZ-BT12.0.0: 285-292): theirs, never re-declared
    for c in theirs["cards"]:
        sp = json.loads((author / "data" / c["spec"]).read_text(encoding="utf-8"))
        their_parts.update({k: (v.get("en") if isinstance(v, dict) else v) for k, v in (sp.get("name_parts") or {}).items()})
    # 1.8.17: our parts that clash with his move (PART_REMAP); the new numbers must be free in his package and in every mod of ours
    import abilities                 # tools/donor_modtool: decode() keys = the spec "set" paths
    every_part = set(int(k) for k in their_parts)
    users = {int(k): "the author's package" for k in their_parts}   # 2026-11-26: name who holds a clashing part (G-BT10 had 488)
    our_name = {}
    our_names = {}                   # adopt-1400: every name our mods give a part
    for mj in list((GAME / "Modding Stuff" / "source" / "mods").glob("*/mod.json")) + list((WORK / "output" / "test_mods").glob("*/mod.json")):
        for k, v in (json.loads(mj.read_text(encoding="utf-8-sig")).get("name_parts") or {}).items():
            every_part.add(int(k))
            users.setdefault(int(k), str(mj.parent))
            our_name.setdefault(int(k), v.get("en") if isinstance(v, dict) else v)
            our_names.setdefault(int(k), set()).add(v.get("en") if isinstance(v, dict) else v)
    # 1.8.48 (DZ-BT13.3.4): his EB11 / EB12 / BT17 specs (our PR 24) declare our remapped parts 488-493 under the same names:
    # a target he declares with our name is shared, not a clash (and is not declared again below)
    shared_parts = {t for s, t in PART_REMAP.items() if their_parts.get(str(t)) is not None and their_parts.get(str(t)) == our_name.get(s)}
    # adopt-1400: our upstream-PR test mods (pr_gwave1_*, make_upstream_gwave1.py, 2026-12-13) declare the moved parts at their
    # targets under the same names (492 Perdition = our 414 Perdition): the same part, not a clash. Guard only: the add-on still
    # declares them (shared_parts = HIS declarations, which skip ours below)
    same_ours = {t for s, t in PART_REMAP.items() if our_names.get(t) and our_names[t] <= our_names.get(s, set())}
    if (set(PART_REMAP.values()) - shared_parts - same_ours) & every_part:
        clash = sorted((set(PART_REMAP.values()) - shared_parts - same_ours) & every_part)
        raise SystemExit("PART_REMAP targets already used (keep 488-501 free; move the set's own part):\n  "
                         + "\n  ".join(f"{p}: {users.get(p, '?')}" for p in clash))
    # 1.8.17: card-text badges of ours follow his without a gap (addon_install.merged_icons): his DZ-BT12.2.1 took 54 (Arma Arms)
    badge_map, his_badges, his_by_name = badges_of(author)
    engine = WORK / "output" / "addon" / f"engine_{ENGINE_ADDON_VERSION}" / "dinput8.dll"   # 1.8.16: one folder per profile's engine
    if not engine.exists():
        engine = WORK / "output" / "addon" / "engine" / "dinput8.dll"
    if os.environ.get("VGDD2_ADDON_ENGINE"):   # 2026-12-10: Kaleb's -K copy ships its own engine build (no swap of the shared folder)
        engine = Path(os.environ["VGDD2_ADDON_ENGINE"])
    if engine.exists() and f"+{ENGINE_ADDON_VERSION}".encode() not in engine.read_bytes():
        raise SystemExit(f"{engine} is not the {ENGINE_ADDON_VERSION} engine: build_engine_1_8_16.ps1 first")
    if not engine.exists():
        raise SystemExit("build the engine first: make_addon_engine.py AUTHOR_PACKAGE_DIR output/addon/engine")
    engine_bytes = engine.read_bytes()
    name =f"VGDD2-Vintage-Addon-{ADDON_VERSION}"
    out = pack_dir() / name
    if out.exists():
        shutil.rmtree(out)
    cards_dir, packs_dir = out / "data" / "addon" / "cards", out / "data" / "addon" / "packs"
    (cards_dir / "art").mkdir(parents=True)
    packs_dir.mkdir(parents=True)
    # 2026-12-07: fix_card.py converts one card the way this pack did (the env is read at import); beside the zip, not shipped
    (pack_dir() / f"build_env_{ADDON_VERSION}.json").write_text(json.dumps(
        {"author": str(author), "env": {k: v for k, v in sorted(os.environ.items())
                                        if k.startswith("VGDD2_ADDON_") and k != "VGDD2_ADDON_OUT"}},   # OUT = where, not how
        indent=1) + "\n", encoding="utf-8")
    entries, problems, counts, lines = [], [], {}, []
    problems += gate_rules_mirrored()    # 1.8.48: a donor_modtool rule the add-on does not mirror stops the build
    part_moves = []                  # 1.8.17: PART_REMAP "set" overrides written
    super_all, super_used = {}, {}   # 1.8.5: 'super:' rows the add-on cards use -> data/addon/super_rows.json
    for f in (WORK / "sets").glob("*/_data/super_rows.json"):
        super_all.update(json.loads(f.read_text(encoding="utf-8")))
    part_jp = {}                     # part -> (jp, mod): the author's installer keeps the LAST set's text for a part
    for label, dirs, mod, only in SETS:
        info = json.loads((mod_dir(mod) / "mod.json").read_text(encoding="utf-8-sig"))
        parts = {}
        for k, v in (info.get("name_parts") or {}).items():
            if k in their_parts and their_parts[k] == v.get("en"):
                continue                 # his, the same name: his declaration serves
            if k in their_parts and int(k) not in PART_REMAP:
                problems.append(f"name part {k}: his package says {their_parts[k]!r}, {mod} says {v.get('en')!r} (add it to PART_REMAP)")
            if PART_REMAP.get(int(k)) in shared_parts:
                continue                 # 1.8.48: his declaration of our remapped number (same name) serves
            parts[str(PART_REMAP.get(int(k), int(k)))] = v
        built_rows, built_raw = built_rows_of(mod)
        problems += gate_913_is(mod, built_rows, engine_bytes)
        problems += gate_gz_counts(mod, built_rows, engine_bytes)
        problems += gate_stride_effect(mod, built_rows, engine_bytes)
        problems += gate_cost_971(mod, built_rows, engine_bytes)
        problems += gate_kaleb(mod, engine_bytes)
        # 1.6.3: EB10 / FC02 declared 406 Deletor as デリーター after BT16's 根絶者, so no Deletor check matched (user 2026-11-11)
        for k, v in parts.items():
            if k in part_jp and part_jp[k][0] != v.get("jp"):
                problems.append(f"name part {k} \"{v.get('en')}\": {part_jp[k][1]} says {part_jp[k][0]}, {mod} says {v.get('jp')}")
            part_jp.setdefault(k, (v.get("jp"), mod))
        tokens = {t["card_id"]: t for t in info.get("tokens") or []}
        built = {c["card_number"] for c in json.loads((mod_dir(mod) / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
        first = True
        set_specs = {}
        for d in dirs:
            for path in (WORK / "sets" / d / "cards").glob("**/*.json"):
                s = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(s, dict) and "code" in s:
                    set_specs[s["code"]] = s
        for d in dirs:
            # 1.8.32 (user 2026-11-29: "gyze is a double sided card so we should be able to flip him"): sets/<d>/flip_faces/*.json
            # = the other face of a double-faced card, for the CARD DATA Flip button only (the author's faceview.c; the pair is
            # in make_addon_engine.FLIP_PAIRS). Like his D-VGR01/R005: copies 0, deck_limit 0, a code no pack prefix matches,
            # never built into our own mod (the set build and vgsim do not see it).
            flip_faces = sorted((WORK / "sets" / d / "flip_faces").glob("*.json")) if TRISTEN else []
            for path in sorted((WORK / "sets" / d / "cards").glob("**/*.json")) + flip_faces:
                spec = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(spec, dict) or "code" not in spec or (only and spec["code"] not in only):
                    continue
                if path in flip_faces:
                    pair = next((p for p in make_addon_engine.FLIP_PAIRS if p[1] == spec["id"]), None)
                    if (pair is None or spec.get("copies") != 0 or (spec.get("stats") or {}).get("deck_limit") != 0
                            or any(spec["code"].startswith(pre) for p in PACKS for pre in [p[0] + "/"] + PACK_EXTRA_PREFIXES.get(p[0], []))):
                        problems.append(f"{spec['code']} (flip face, id {spec['id']}): needs a make_addon_engine.FLIP_PAIRS row, "
                                        "copies 0, stats.deck_limit 0 and a code outside every pack's prefixes")
                        continue
                elif spec["code"] not in built:    # left out of our own mod (e.g. DZ-BT12/026: Arma Arms needs engine work)
                    continue
                if spec["code"] in their_codes or spec["id"] in their_ids:
                    problems.append(f"{spec['code']} (id {spec['id']}) is already in the author's package")
                    continue
                conv = card_conv(spec, mod, set_specs, built_rows, built_raw, tokens, badge_map, super_all, super_used,
                                 problems, part_moves, parts if first else None)
                if first and parts:
                    first = False
                for field in ("art", "art_jp"):
                    if spec.get(field):
                        src = (path.parent / spec[field]).resolve()
                        if not src.exists():
                            problems.append(f"{spec['code']}: missing art {src}")
                        else:              # JPEG q92: 18% of the PNG size, the game scales faces down anyway (user OK'd the size)
                            jpg = cards_dir / "art" / (src.stem + ".jpg")
                            if not jpg.exists():
                                Image.open(src).convert("RGB").save(jpg, "JPEG", quality=ART_JPEG_QUALITY)
                            conv[field] = "art/" + jpg.name
                fname = spec["code"].replace("/", "_") + ".json"
                (cards_dir / fname).write_text(json.dumps(conv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
                entries.append({"code": spec["code"], "id": spec["id"], "name": spec["name"], "spec": f"addon/cards/{fname}",
                                "copies": spec.get("copies", 4), "set": label})
                counts[label] = counts.get(label, 0) + 1
                lines.append(f"{spec['code']:<14} {spec['id']:>5}  {spec['name']}")
    ids = [e["id"] for e in entries]
    if len(set(ids)) != len(ids):
        problems.append("duplicate card ids inside the add-on")
    # packs + TD13 deck
    packs = []
    make_pack_texts()
    if [p[0] for p in PACKS] != [code for _, code, _, _ in SHOP_ROWS]:
        raise SystemExit("PACKS and make_addon_engine.SHOP_ROWS list different packs or order")
    for code, tile, sort, featured, rates, d, logo, art in PACKS:
        nm, desc = shop_texts(tile) if tile is not None else PACK_TEXTS[code]
        shutil.copyfile(WORK / "sets" / d / "pack" / logo, packs_dir / logo)
        shutil.copyfile(WORK / "sets" / d / "pack" / art, packs_dir / art)
        packs.append({"code": code, "sort": sort, "cards": [code + "/"] + PACK_EXTRA_PREFIXES.get(code, []), "logo": f"../addon/packs/{logo}", "name": nm,
                      "description": desc, "shop": {"art": f"../addon/packs/{art}", "featured": featured, "rates_from": rates}})
    decks = []   # TD13 is the author's own deck since DZ-LBT02.2.0 (index 131, recipe 162); TD14 (135, recipe 163 + fillers 188 / 189) and
    # TD16 (136, recipe 164) his since DZ-BT13.2.1 (our PR): TD17 follows at 137 / 165 as before
    # 1.8.10 (user 2026-11-17: "tester packs are only things missing from the main mod", "if its not ours its ok to drop them"):
    # no HD logo / shop / deck art over the author's own packs and decks any more (1.6.1-1.8.9 shipped BT11 / BT12 / TD08-TD12)
    pack_logos, pack_art, deck_art = {}, {}, {}
    # TD17 (137, recipe 165): his since DZ-BT13.3.4 (our PR 24, same index / recipe); ours start at 138 as before (1.8.48)
    # G-TD01-03: 50 main + 2 G units each (the game's own G-era recipe layout, D-SS03); the installer only warns for 52
    def g_deck(g_dir, code, deck_file, clan, clan_jp, index, recipe, title, title_jp):
        g_specs = {}
        for path in (g_dir / "cards").glob("**/*.json"):
            c = json.loads(path.read_text(encoding="utf-8"))
            g_specs[c["code"]] = c
        lines = (g_dir / "decks" / f"{deck_file}.txt").read_text(encoding="utf-8").splitlines()
        first = next(ln.split(":", 1)[1].strip() for ln in lines if ln.startswith("first:"))
        cards = [[m.group(2), int(m.group(1))] for m in (re.match(r"^(\d+) (\S+)", ln) for ln in lines) if m]
        g_units = sum(n for c, n in cards if (g_specs.get(c) or {}).get("stats", {}).get("type") == 22)   # 1.8.16-T: by type (G-LD02 has 6)
        hm = re.search(r"\+ (\d+) G units", lines[0]) if lines else None
        want = int(hm.group(1)) if hm else 4 if code.startswith("G-LD") else 2   # 1.8.14: G-LD01 holds 4 G units (printed list)
        if sum(n for _, n in cards) - g_units != 50 or g_units != want:
            problems.append(f"{code} list is not 50 cards + {want} G units")
        key = g_specs[f"{code}/001"]
        art = f"{code.lower()}_deck.png"
        shutil.copyfile(g_dir / "pack" / art, packs_dir / art)
        g_name = {"en": f"[{code}] {title}", "jp": f"【{code}】\n{title_jp}"}   # not `name`: the add-on's folder name
        kind_en, kind_jp = (("G legend deck", "Gレジェンド") if code.startswith("G-LD") else ("G start deck", "Gスタート")
                            if code.startswith("G-SD") else ("G trial deck", "Gトライアル"))
        g_desc = {"en": f"{kind_en} of {clan} with \"{key['name']}.\"\nCards and the deck recipe are available by purchasing.",
                "jp": f"「{key['name_jp']}」を軸とした\n{clan_jp}の{kind_jp}"
                      "デッキです\n購入するとカードとデッキ"
                      "レシピが入手できます"}
        for n in (g_name, g_desc):
            n["zh-hans"] = n["zh-hant"] = n["jp"]
        decks.append({"code": code, "index": index, "recipe": recipe, "price": 500, "tab": 5, "group": 4, "regulation": "vintage",
                      "clan": CLAN_IDS.get(clan, clan), "key": f"{code}/001", "first_vanguard": first, "cards": cards,
                      "art": f"../addon/packs/{art}", "name": g_name, "description": g_desc})
    for entry in G_DECKS:
        g_deck(WORK / "sets" / "g_td01_td03", *entry)
    for code, folder, *entry in G_DECKS_LATE:   # vt43
        g_deck(WORK / "sets" / folder, code, *entry)
    # 1.8.17: MT01 is the author's deck (index 132, recipe 171, DZ-BT12.2.0): not shipped
    for code, folder, *entry in G_DECKS_AFTER_MT01:   # 1.8.14
        g_deck(WORK / "sets" / folder, code, *entry)
    for d in decks:   # 1.8.42
        if d["code"] in DECK_FILLERS:
            d["filler_recipes"] = DECK_FILLERS[d["code"]]
    # 1.8.16: the author's installer numbers recipe rows in list order and stops (after removing the old install) unless
    # index = 100 + row: our decks must run on from his last one without a gap, in list order. 1.8.17: recipe ids stay as
    # shipped (his MT01 took index 132 but kept recipe 171), so check them against his instead of index + 31
    idx = [d["index"] for d in decks]
    their_decks = json.loads((author / "data" / "packs" / "packs.json").read_text(encoding="utf-8")).get("decks", [])
    their_rec = {int(r) for d in their_decks for r in [d["recipe"], *(d.get("filler_recipes") or [])]}
    for cf in (author / "data" / "packs" / "cpus").glob("*.json"):   # 2026-11-22: his CPU decks own recipe ids too (Misaki 173 vs our G-SD02)
        their_rec |= {int(d["id"]) for d in (json.loads(cf.read_text(encoding="utf-8")).get("decks") or []) if d and "id" in d}
    our_rec = [r for d in decks for r in [d["recipe"], *(d.get("filler_recipes") or [])]]
    # shortcut: each of his decks without an "index" (standard, 3.0: D-TTD02 / D-TTD03) is assumed to take the next index after
    # his vintage run (his own note: fillers push them past 132); our first vintage deck skips them with filler recipes
    # 1.8.35 (DZ-BT13.2.1): only those AFTER his highest-indexed deck count (his TD14 / TD16 135 / 136 come after D-TTD02 / 03)
    # 1.8.42 (DZ-BT13.3.1): his "free_index" decks (DZ-SS13 / DZ-SS14 148 / 149) take a fixed index outside his run: not counted
    # here; our deck that would land on one needs filler recipes, used exactly as his modtool.deck_updates uses them
    top = max(k for k, d in enumerate(their_decks) if "index" in d and not d.get("free_index"))
    first = int(their_decks[top]["index"]) + 1 + sum("index" not in d for d in their_decks[top + 1:])
    free = {int(d["index"]) for d in their_decks if d.get("free_index")}
    want, n = [], first
    for d in decks:
        fill = list(d.get("filler_recipes") or [])
        while n in free and fill:
            fill.pop(0)
            n += 1
        if fill:
            problems.append(f"deck {d['code']}: {len(fill)} filler recipe(s) left unused (index {n})")
        want.append(n)
        n += 1
    if (idx != want or set(idx) & free or len(set(our_rec)) != len(our_rec)
            or set(our_rec) & their_rec):
        raise SystemExit(f"shop decks out of order (the installer would stop half-way): {[(d['code'], d['index'], d['recipe']) for d in decks]}")
    # replacements of the author's own cards (REPLACE)
    replace_dir = out / "data" / "addon" / "replace"
    (replace_dir / "art").mkdir(parents=True)
    replaced = []
    their_specs = {c["code"]: author / "data" / c["spec"] for c in theirs["cards"]}
    ours_by_code = {}
    for d in ({r[2] for r in REPLACE if r[1] == "ours"} | {r[2][1] for r in REPLACE if r[1] == "ability"}
              | (set(APPEND_FROM) if any(r[1] == "append" for r in REPLACE) else set())):
        for path in (WORK / "sets" / d / "cards").glob("**/*.json"):
            spec = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(spec, dict) and spec.get("code"):
                ours_by_code[spec["code"]] = (path, spec)
    # 1.8.35 (DZ-BT13.2.1): TD14 / BT16 / TD16 are his now (our PR, same ids); our builds gave their Legion leaders the 1.8.15
    # heart-pick row (Stride onto Legion, action 1948): kept as "heart" replacements = his spec + that one hidden row, his rows as
    # they are. Only when the build asks for heart rows on those sets (VGDD2_ADDON_HEART_MODS, unset = every set).
    hm = os.environ.get("VGDD2_ADDON_HEART_MODS")
    heart_codes = ([c["code"] for c in theirs["cards"] if c["code"].split("/")[0] in ("TD14", "BT16", "TD16", "FC02", "EB11", "EB12", "BT17", "TD17")]   # FC02 (1.8.36): his Legion leaders 001-002, same old gap; EB11 / EB12 / BT17 / TD17 (1.8.48): his since 13.3.4, 56 leaders
                   if not hm or {"vintage_bt15", "vintage_bt16"} & set(hm.split(",")) else [])
    replace_codes = {r[0] for r in REPLACE}
    for code, kind, what in REPLACE + [(c, "heart", None) for c in heart_codes if c not in replace_codes]:
        if code not in their_specs:
            problems.append(f"replace {code}: not in the author's package")
            continue
        if kind == "ours":
            path, spec = ours_by_code[code]
            conv = convert(spec, {c: s for c, (_, s) in ours_by_code.items()})
            if abilities_without_from(conv):
                problems.append(f"replace {code}: abilities {abilities_without_from(conv)} have no \"from\"")
            for field in ("art", "art_jp"):
                if spec.get(field):
                    src = (path.parent / spec[field]).resolve()
                    jpg = replace_dir / "art" / (src.stem + ".jpg")
                    if not jpg.exists():
                        Image.open(src).convert("RGB").save(jpg, "JPEG", quality=ART_JPEG_QUALITY)
                    conv[field] = "art/" + jpg.name
        elif kind == "append":
            path, spec = ours_by_code[code]
            tail = convert(spec, {c: s for c, (_, s) in ours_by_code.items()})["abilities"][-what:]
            conv = json.loads(their_specs[code].read_text(encoding="utf-8"))
            conv["abilities"] = conv.get("abilities", []) + tail
            for field in ("art", "art_jp", "illust_art"):   # their own art next to their spec (SPs: illust_art = the base card's)
                if conv.get(field):
                    conv[field] = "../../" + Path(their_specs[code].parent.name, conv[field]).as_posix()
        elif kind == "ability":
            index, _d = what
            conv = json.loads(their_specs[code].read_text(encoding="utf-8"))
            path, spec = ours_by_code[code]
            mine = convert(spec, {c: s for c, (_, s) in ours_by_code.items()})["abilities"][index]
            his = conv["abilities"][index]
            conv["abilities"][index] = {**{k: v for k, v in mine.items() if k not in ("text", "text_jp")},
                                        "text": his.get("text", ""), "text_jp": his.get("text_jp", "")}
            hs, ms = his.get("set") or {}, conv["abilities"][index].get("set") or {}
            for k in [k for k in ms if k.endswith("filter_value") and k in hs]:   # his name-part numbers (our Witch 410 = his 488)
                ms[k] = hs[k]
            if code in heart_codes:
                add_legion_heart_row(conv)
            for field in ("art", "art_jp", "illust_art"):   # his own art next to his spec
                if conv.get(field):
                    conv[field] = "../../" + Path(their_specs[code].parent.name, conv[field]).as_posix()
        elif kind == "heart":
            conv = json.loads(their_specs[code].read_text(encoding="utf-8"))
            if not add_legion_heart_row(conv):
                continue                             # no Legion ACT (or his spec has the row): his card as it is
            for field in ("art", "art_jp", "illust_art"):   # his own art next to his spec
                if conv.get(field):
                    conv[field] = "../../" + Path(their_specs[code].parent.name, conv[field]).as_posix()
        else:
            index, fields = what
            conv = json.loads(their_specs[code].read_text(encoding="utf-8"))
            conv["abilities"][index]["set"] = {**(conv["abilities"][index].get("set") or {}), **fields}
            for field in ("art", "art_jp"):          # their own art, in their package next to their spec
                if conv.get(field):
                    conv[field] = "../../" + Path(their_specs[code].parent.name, conv[field]).as_posix()
        if conv.get("id") != next(c["id"] for c in theirs["cards"] if c["code"] == code):
            problems.append(f"replace {code}: id differs from the author's")
        fname = code.replace("/", "_") + ".json"
        (replace_dir / fname).write_text(json.dumps(conv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        replaced.append({"code": code, "spec": f"addon/replace/{fname}"})
    if problems:
        print("\n".join(problems[:40]))
        raise SystemExit(f"{len(problems)} problem(s): not packed")
    webp_pictures(packs_dir, packs, decks, pack_logos, pack_art, deck_art)
    fighters = addon_fighters.export_fighters(out / "data" / "addon", author)
    # 1.8.4: chars_addon.bin ships deduplicated + LZMA-packed; install-addon unpacks it with the author's packblob.py
    packed = addon_pack.pack_bin(str(out / "data" / "addon" / "chars" / "chars_addon"), "data/addon/chars/chars_addon.bin",
                                 author / "source")
    # 1.8.7: voice files that differ from the author's fighters (quieter levels, Emi Sendou's ZERO voice), over theirs
    voice_updates = addon_fighters.export_voice_updates(out / "data" / "addon", author)
    if voice_updates:
        packed.update(addon_pack.pack_bin(str(out / "data" / "addon" / "chars" / "chars_voices"), "data/addon/chars/chars_voices.bin",
                                          author / "source"))
    # card-text badges of ours after the author's ({i:55}-{i:59} = vintage Legion seals, TD14+): the installer appends them to their
    # icons.json "badges", so their build-icons puts them on the sheet (1.0.4 shipped without them: TD14 texts lost the seal)
    badges = []
    for code, bname, src in build_text_icons.BADGES:
        if src.parent != build_text_icons.DONOR and bname not in his_by_name:   # 1.8.25: his own same-name badge is used
            shutil.copyfile(src, out / "data" / "addon" / "icons" / src.name)
            badges.append({"code": badge_map[code], "name": bname, "image": f"../addon/icons/{src.name}"})   # after his
    print(f"badges: ours {badge_map} -> shipped {[b['code'] for b in badges]} (his {his_badges}); name parts moved on "
          f"{len(part_moves)} cards ({sum(m.count('->') for m in part_moves)} filters)")
    (out / "data" / "addon" / "part_moves.txt").write_text("".join(m + "\n" for m in part_moves), encoding="utf-8")
    # 1.8.5 Buddyfight: nation 19's name / description + races 99-240 (our mods/shared text fixes, "old": null = new rows;
    # addon_install.merged_text_fixes), its flag + emblem sprites for collabnat.c (addon_install.nation_icons_step, pages from
    # our built icon sheet = sets/dz_tb_buddyfight/_data/nation_icons.py) and token row 19 (addon_install.token_rows_patch)
    # 2026-11-16: + every collab nation's name / description and flag / emblems (collabnat.c 10.6.182, listed once it has cards)
    bf_fixes = [f for f in json.loads((GAME / "Modding Stuff" / "source" / "mods" / "shared" / "data" / "text_fixes.json").read_text(encoding="utf-8"))["fixes"]
                if f.get("_why", "").startswith(("dz_tb_buddyfight", "collab nations"))
                and f.get("section") != 9   # 1.8.29-T (commander #5, author first): his 13.1.0 race slots 99-126 overlap our
                #                             Buddyfight races 99-240 (section 9) and no card we ship uses them
                and not (f.get("section") in (4, 5) and f.get("key") == 19)]   # 1.8.47 (Buddyfight REMOVED 2026-12-06): no
    #                                         nation-19 name / description; the other collab nations' 72 rows stay (collabnat.c)
    if len(bf_fixes) != 72:
        raise SystemExit(f"collab text fixes: {len(bf_fixes)}, expected 72 (nation rows 7-10 + 16-18 + 20-21, name + description, "
                         "4 languages; Buddyfight's 19 removed 2026-12-06)")
    # card-fixer 2026-12-02 (user: G cards showed BanG Dream races): the game's race table (section 9) ends at his 126 and has none
    # of these G races; sets/g_era_race_fix_20261202.py moved our cards / filters to 127-133. New rows after his (author first).
    his_fixes = (json.loads((author / "data" / theirs["text_fixes"]).read_text(encoding="utf-8"))["fixes"]
                 if theirs.get("text_fixes") else [])
    his_races = {int(f["key"]) for f in his_fixes if str(f.get("section")) == "9" and f.get("key") is not None}
    if his_races and max(his_races) >= min(G_RACES):
        raise SystemExit(f"his package has race rows up to {max(his_races)}: our G races {min(G_RACES)}-{max(G_RACES)} must move "
                         "after his (sets/g_era_race_fix_20261202.py NEW + SUPER, G_RACES here)")
    for key, (en, jp) in sorted(G_RACES.items()):
        for path, txt in (("table/common/common.mbb", jp), ("language/en/table/common/common.mbb", en),
                          ("language/zhch/table/common/common.mbb", en), ("language/zhtw/table/common/common.mbb", en)):
            bf_fixes.append({"path": path, "section": 9, "key": key, "old": None, "new": txt,
                             "_why": "G races after the author's last (card-fixer 2026-12-02)"})
    (out / "data" / "addon" / "text_fixes_addon.json").write_text(json.dumps({"fixes": bf_fixes}, ensure_ascii=False, indent=1) + "\n",
                                                                  encoding="utf-8")
    import atlas
    sheet = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "ui" / "common" / "icon" / "icon"
    g, nbf = atlas.Gtsf((sheet.with_suffix(".gtx")).read_bytes()), atlas.Nbf((sheet.with_suffix(".tpc")).read_bytes())
    icon_dir = out / "data" / "addon" / "nation_icons"
    icon_dir.mkdir()
    nation_pages, nation_sprites = [], []
    for n in (19, 7, 8, 9, 10, 16, 17, 18, 20, 21):                # = nation_icons.NATIONS: sprites 199 + 4 * index
        flag, emblem = f"flag{n:02d}_mod_8888", f"nation{n:02d}_4444"
        for page in (flag, emblem):
            (icon_dir / (page + ".dds")).write_bytes(dict(nbf.pages)[page + ".dds"])
            nation_pages.append({"name": page, "dds": f"addon/nation_icons/{page}.dds", "rect": list(next(pg for pg in g.pages if pg[0] == page)[1][0])})
        nation_sprites += [[47, flag], [80, emblem], [68, emblem], [74, emblem]]
    nation_icons = {"sheet": "ui/common/icon/icon", "first_sprite": 199, "pages": nation_pages, "sprites": nation_sprites}
    # 2026-11-27 (ids-sprites, DZ-BT13.0.3; since 3.1): his build-icons already puts these 10 nations on sprites 199 + 4k (icons.json
    # collab_nations, same order, 2 shared pages), so ours would only refuse ("239 sprites, expected 199"): author first, skip ours
    his_nations = {x.get("nation") for x in json.loads((author / "data" / "icons" / "icons.json").read_text(encoding="utf-8")).get("collab_nations", [])}
    if his_nations >= {19, 7, 8, 9, 10, 16, 17, 18, 20, 21}:
        nation_icons = None
    # 2026-11-30 card filter: the Touken Ranbu clan logo (clan 27, engine cardfilter.c) on every language copy of UI sheet 9,
    # appended after his grade icons by addon_install.clan_logo_step; pictures = make_touken_clan_logo.py
    (out / "data" / "addon" / "clan_logos").mkdir()
    clan_logos = []
    for lang, tag in (("", "jp"), ("language/en/", "en"), ("language/zhch/", "sc"), ("language/zhtw/", "tc")):
        shutil.copyfile(WORK / "output" / "addon" / "touken_clan_logo" / f"touken_clan_{tag}.png",
                        out / "data" / "addon" / "clan_logos" / f"touken_clan_{tag}.png")
        clan_logos.append({"lang": lang, "sheet": "ui/common/icon/icon_language/icon_language", "page": f"icon_clan_mod_{tag}_8888",
                           "image": f"addon/clan_logos/touken_clan_{tag}.png"})
    # the game's English clan 1 logo (sprite 190) says "Clay Elemental": our "Cray Elemental" on its own page, 190 pointed at it
    shutil.copyfile(WORK / "output" / "addon" / "touken_clan_logo" / "cray_clan_en.png", out / "data" / "addon" / "clan_logos" / "cray_clan_en.png")
    clan_logos.append({"lang": "language/en/", "sheet": "ui/common/icon/icon_language/icon_language", "page": "icon_clan_mod_cray_en_8888",
                       "image": "addon/clan_logos/cray_clan_en.png", "replace": 190})
    token_rows = sorted({c["token"]["row"] for c in (json.loads((cards_dir / (e["code"].replace("/", "_") + ".json")).read_text(encoding="utf-8"))
                                                    for e in entries) if c.get("token") and c["token"]["row"] > 6})
    (out / "data" / "addon" / "engine").mkdir()
    shutil.copyfile(engine, out / "data" / "addon" / "engine" / "dinput8.dll")
    # 1.8.12 (user: "like how steam does the dlc"): every set is a DLC the switches window can leave out; its pack / deck by code
    def set_of(code):
        hit = [lb for lb, *_ in SETS if code in lb.replace(" + ", " ").replace("promos", "").split()]
        if len(hit) != 1:
            problems.append(f"pack / deck {code}: no single set for it ({hit})")
            return None
        return hit[0]
    for x in packs + decks:
        x["set"] = set_of(x["code"])
    if problems:
        raise SystemExit("\n".join(problems))
    addon = {"name": "Vintage add-on (Tristen)", "version": TESTER_NUMBER, "label": ADDON_VERSION, "for_author_version": theirs["version"],
             "engine": "addon/engine/dinput8.dll",
             "engine_sha256": hashlib.sha256(engine.read_bytes()).hexdigest(), "cards": entries,
             "packs_before": ["CUSTOM"], "packs": packs, "decks": decks, "replace": replaced,
             "pack_logos": pack_logos, "pack_art": pack_art, "deck_art": deck_art,
             "tiles": {code: tile for tile, code, _, _ in SHOP_ROWS}, "engine_version": ENGINE_ADDON_VERSION,
             "chars": fighters["chars"], "navigator_pictures": fighters["navigator_pictures"], "cpu": fighters["cpu"], "badges": badges, "text_fixes": "addon/text_fixes_addon.json", "nation_icons": nation_icons, "clan_logos": clan_logos,
             "token_rows": token_rows, "packed": packed, "voice_updates": voice_updates and voice_updates["chars"], "built": datetime.date.today().isoformat(),
             "sets": [lb for lb, *_ in SETS],
             # 1.8.19: our cards that moved off the author's DZ-BT12.2.7 numbers (renumber_author_227.py): addon_install converts
             # the players' saves once before his installer runs (moved_ids_step); only ids of cards this add-on ships
             "id_moves": {k: v for k, v in ID_MOVES.items() if v in {e["id"] for e in entries}}, "id_moves_tag": "227",
             # 1.8.25: every move set in order, each with its own marker (addon_install.moved_ids_step); 1.8.24 installers read the 227 keys above
             "id_move_sets": [{"tag": t, "moves": {k: v for k, v in mv.items() if v in {e["id"] for e in entries}}}
                              for t, mv in (("227", ID_MOVES), ("230", ID_MOVES_230), ("1331", ID_MOVES_1331), ("1400", ID_MOVES_1400))]
                             + [{"tag": "1303", "moves": ID_MOVES_1303}],
             "source_overrides": ["effcolor.py"]}   # 1.8.44: testers too (G guard green, same as I:)   # 1.8.35: his modtool does vintage filler recipes itself (DZ-BT13.2.1)   # 1.8.20-T: addon_install puts its size / CRC in his manifest
    # the retail 1.7.2 COMP bundle index (the author's modtool.bundle_map of an unmodded game): addon_install.seed_bundle_map
    # puts it in place so the first install skips ~9 minutes of indexing
    shutil.copyfile(HERE / "retail_bundle_map_1_7_2.json", out / "data" / "addon" / "bundle_map.json")
    (out / "data" / "addon" / "super_rows.json").write_text(json.dumps(super_used, sort_keys=True) + "\n", encoding="utf-8")
    (out / "data" / "addon" / "addon.json").write_text(json.dumps(addon, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (out / "source").mkdir()
    shutil.copyfile(HERE / "addon_install.py", out / "source" / "addon_install.py")
    shutil.copyfile(HERE / "addon_textures.py", out / "source" / "addon_textures.py")   # imported by addon_install
    # 1.8.35: vintage_fillers gone: his DZ-BT13.2.1 modtool skips taken vintage indexes itself (and TD14 is his)
    if True:   # 1.8.20-T (user 2026-11-23 "make it glow green"): his effcolor.py + the G guard green frames 9002 / 9012; 1.8.44: testers too
        green_effcolor(author / "source" / "effcolor.py", out / "source" / "effcolor.py")
    # DZ-BT12.1.3: their source/ lacks combos / study / deckread (only built into their install.exe); install-addon.exe runs
    # source/ and stopped at "import combos": author_missing_modules.py (exe venv) extracts them as 3.13 .pyc
    pyc = WORK / "output" / "addon" / "author_pyc"
    for f in sorted(pyc.glob("*.pyc")) if pyc.exists() else []:
        if not (author / "source" / f"{f.stem}.py").exists():
            shutil.copyfile(f, out / "source" / f.name)
            print(f"source/{f.name}: the author's module from their install.exe")
    # install-addon.exe carries its own Python + Pillow (testers without Python got an error from the old py / python .bat)
    exe = WORK / "output" / "addon" / "exe" / "install-addon.exe"
    if not exe.exists():
        raise SystemExit("build the installer exe first: make_addon_exe.py AUTHOR_PACKAGE_DIR")
    shutil.copyfile(exe, out / "install-addon.exe")
    for bat, cmd in (("install-addon.bat", "install"), ("install-addon-full.bat", "install fresh"), ("uninstall-addon.bat", "remove")):
        (out / bat).write_text(f'@"%~dp0install-addon.exe" {cmd}\r\n@pause\r\n', encoding="ascii")
    (out / "ADDON-README.txt").write_text((HERE / "ADDON-README.txt").read_text(encoding="utf-8").format(
        version=ADDON_VERSION, author_version=theirs["version"], whats_new=whats_new(theirs["version"], packs, decks),
        counts="\n".join(f"  - {k}: {v} cards" for k, v in counts.items()), total=len(entries)), encoding="utf-8")
    (out / "ADDON-CARDS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    zpath = out.parent / f"{name}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(out.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(out),          # no top folder: extract INTO the author's package folder
                        zipfile.ZIP_STORED if f.suffix in STORED else zipfile.ZIP_DEFLATED)
    print(f"{len(entries)} cards {counts}, {len(packs)} packs + {' + '.join(d['code'] for d in decks)} -> {zpath} ({zpath.stat().st_size / 1e6:.1f} MB)")
    rp_dlc(author)


NEW_FROM = "vintage_g_cb01"   # 1.8.16: the README's "NEW in" list = the sets from here on (the 1.8.14 / 1.8.15 sets have their own lines)


def whats_new(author_version, packs, decks):
    """1.8.16 / 1.8.16-T: the README's NEW block, made from SETS (with each set's mod version), the packs / decks and the engine's
    G pieces (output/addon/engine_<vt>/src/gpieces.txt, written by make_addon_engine.py)"""
    mods = [s[2] for s in SETS]
    new = [s for s in SETS[mods.index(NEW_FROM):] if s[2].startswith("vintage_g_")]
    out = [f"  NEW in {ADDON_VERSION} (for the author's {author_version}){': Tristen' + chr(39) + 's pack (alpha, not for testers)' if TRISTEN else ''}:",
           "    - Sets in English release order, each its own switch in Tester Switches (set: mod version):"]
    for label, _dirs, mod, _only in new:
        ver = json.loads((mod_dir(mod) / "mod.json").read_text(encoding="utf-8-sig")).get("version", "?")
        out.append(f"        {label:<8} {mod} {ver}")
    new_codes = {s[0] for s in new}
    out.append("    - Shop packs: " + ", ".join(p["code"] for p in packs if p["code"] in new_codes) +
               "; shop decks: " + (", ".join(d["code"] for d in decks if d["code"] in new_codes) or "none") + ".")
    if TRISTEN:
        out.append("      G-TD06, G-TD07, G-TD08 and G-SD01 have no printed deck list: no shop deck, their cards are in the collection.")
    gp = WORK / "output" / "addon" / f"engine_{ENGINE_ADDON_VERSION}" / "src" / "gpieces.txt"
    out.append(f"    - Engine: the author's engine + the add-on's parts ({ENGINE_ADDON_VERSION}), window title \"Tester add-on {ADDON_VERSION}\".")
    out.append("      G pieces for these sets' cards (piece: cards):")
    for ln in gp.read_text(encoding="utf-8").splitlines() if gp.exists() else []:
        if ln.startswith("piece: "):
            out.append("        " + ln[7:])
    out.append("      FIXED: G-EB01/004 Omega's 'power minus the chosen card's original power' (action 913) was missing from the")
    out.append("      add-on engine since G-EB01 came in; it works now.")
    out.append("    - Legion leaders of the new sets get the 1.8.15 heart pick.")
    out.append("    - Known: the G-TCB01 shop logo is its pack art (no logo scan). Rows marked INEXACT in each set's audit")
    out.append("      (sets/<set>/_data/audit_verdicts.json) play close to the text but not exactly.")
    return "\n".join(out)


def rp_dlc(author):
    """The RP fighters (Matt 58, Tristen 59, Hao 60, Harvey 62) as their own private DLC (user 2026-11-18), never in the shared
    pack: data/addon/dlc_rp/ (dlc.json + chars / icons / cpu), extracted over an add-on install; addon_install adds them only
    when the folder is there and the switches window has them on, after every fighter of the author's."""
    name = f"VGDD2-RP-Fighters-{ADDON_VERSION}"
    out = pack_dir() / name
    if out.exists():
        shutil.rmtree(out)
    dlc = out / "data" / "addon" / "dlc_rp"
    dlc.mkdir(parents=True)
    got = addon_fighters.export_fighters(dlc, author, rp=True)
    (dlc / "dlc.json").write_text(json.dumps({"name": "RP fighters (Tristen, private)", "version": TESTER_NUMBER,
                                              "needs_addon": TESTER_NUMBER, **got}, indent=1) + "\n", encoding="utf-8")
    zpath = out.parent / f"{name}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(out.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(out))
    print(f"RP fighters DLC {got['engine_list']} -> {zpath} ({zpath.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
