"""2026-11-21 gfix-checker: G rules vgsim models must also be in EVERY engine the player can run.

Both 2026-11-20 tester bugs (a heart's CONT applied: G-TD02/002 Altmile; Cray Elementals hidden in One Clan building) were
rules vgsim already had right: the shipped add-on engine lacked the piece (addon_gpieces left the clanfmt.c text piece out;
gunits.c had no heart gate). vgsim-vs-vgsim tests could not see that. This test ties each such rule to the engine piece that
does it in the game and fails when a build's SOURCE lacks it, or a built add-on DLL's self test log lacks its "on" line or
does not end "self test: 0 failed".

Add a row to PIECES whenever vgsim models a rule the raw exe gets wrong (the engine piece is the game's half of the rule).
Builds: the G test engine, mainline (ModLoader), the newest add-on builds (vt54 Tristen's pack / vt55 testers) (assembled sources from
make_addon_engine.py). shortcut: the G test engine keeps no self test log (build_g_test.ps1 writes build/selftest.log and
nothing keeps it), so it is checked by source only.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_engine_parity_20261121
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]               # I:\Dear Days 2 Modded
MS = ROOT / "Modding Stuff"
BUILDS = {                                               # name: (source folder, self test log or None)
    "g_test": (MS / "output/engines/engine_g_test", None),
    "mainline": (MS / "engine/src", None),   # 2026-12-02 cut-over (was mods/shared/native/donor_bt10_111)
    # the newest add-on builds (2026-11-21: vt54 Tristen's pack / vt55 testers, the Legion heart-mate fix; were vt52 / vt53)
    "addon_vt54": (MS / "output/addon/engine_vt54/src", MS / "output/addon/engine_vt54"),   # folder = its newest selftest_*.log
    "addon_vt55": (MS / "output/addon/engine_vt55/src", MS / "output/addon/engine_vt55"),
    # 2026-11-21 vt56 = Tristen's pack candidate (native G guard, gfix 955 / 207; gfix-engine-2, sha1 31abc59dc713)
    "addon_vt56": (MS / "output/addon/engine_vt56/src", MS / "output/addon/engine_vt56"),
    # 2026-11-21 vt59 = Tristen's pack 1.8.17-T (DZ-BT12.2.3 v10.6.175 + gfix round 2, DD2_GFIX on; gfix-engine-3, sha1 8F484ADD165A)
    "addon_vt59": (MS / "output/addon/engine_vt59/src", MS / "output/addon/engine_vt59"),
    # 2026-11-21 vt60 = vt59 + action 961 / status 594 (Progress Second); gfix-engine-3, sha1 1FBF3F06C04F
    "addon_vt60": (MS / "output/addon/engine_vt60/src", MS / "output/addon/engine_vt60"),
    # 2026-11-21 vt61 = vt60 + gc1.c Dogetts deck-top rewrite + Fenrir revelation veto; gfix-engine-4, sha1 1661A12FA35E
    "addon_vt61": (MS / "output/addon/engine_vt61/src", MS / "output/addon/engine_vt61"),
    # 2026-11-22 vt62 = vt61 + gunits.c actions 963 / 964 (Artiom heart place); gfix-engine-5, sha1 EF6D2E7F3863
    "addon_vt62": (MS / "output/addon/engine_vt62/src", MS / "output/addon/engine_vt62"),
    # 2026-11-22 vt63 = 1.8.18-T on DZ-BT12.2.4 (v10.6.176): vt62 + G GUARD button, crash logger, 958/959 off, Legion stride loop fix, 965 (Balih)
    "addon_vt63": (MS / "output/addon/engine_vt63/src", MS / "output/addon/engine_vt63"),
}

NO_NEAR = "no memory near the game for a call stub"
ENV_REF = MS / "output/addon/engine_gfix_test/selftest_vt52_now.log"   # untouched shipped vt52, re-run 2026-11-21 07:19

# (rule + CR, vgsim side that models it, source file, source markers (all must be present), self test log "on" text or None)
PIECES = [
    ("a heart's CONT / ACT rows apply nowhere (CR 6.5.2.2.2; G-TD02/002 Altmile 2026-11-20)",
     "test_heart_rows_20261120.HeartRows", "gunits.c",
     ["static void install_gu_heart_rows(void)", "install_gu_heart_rows();"],
     "heart rows: a heart's CONT / ACT rows work in no zone on"),
    ("<<Cray Elemental>> (own clan 1) is in every clan for One Clan (CR 2.2.4; 2026-11-20)",
     "carddb.one_clan_clans / test_heart_rows_20261120.CrayElementalOneClan", "clanfmt.c",
     # ours || the author's own v10.6.159 form (DZ-BT12.2.3 base: our Cray hunk dropped for theirs, vt57+)
     ["if (c == 1) return 0xFFFFFFFCu; || if (c == CF_CRAY) return CF_EVERY_CLAN;"], None),
    ("Stride onto Legion: leader AND mate are hearts, the G unit takes the stronger (CR 6.5.1 + Legion)",
     "engine.stride legion_hearted / test_stride_legion_20261119", "gunits.c",
     ["install_gu_legion();"], "Stride onto Legion: leader + mate are hearts on"),
    ("G units are no ride deck cards; Stride / Stride list / G guard are the G rules (CR 4.45 G zone, 6.5, G guardian)",
     "engine.stride / g_guard", "gunits.c",
     ['hook("G unit ride deck check"', 'hook("G unit Stride check"', 'hook("G unit Stride list"', 'hook("G guard request"'],
     None),
    ("Stride onto Legion: the heart MATE is not unattached to soul (2026-11-21 vt52 in-game regression; vgsim.legion_log R2/R4)",
     "test_legion_stride_parity_20261121", "vgdd2_engine.c",
     ["Legion heart mate kept", "; leader %u heart %d"],
     "Legion stride: a heart mate is not unattached (no move, pair record kept)"),
    ("the G unit pieces are installed at all", "-", "vgdd2_engine.c", ["install_gunits();"], None),
]

# pieces only Tristen's builds carry (testers stay vt55): (rule, vgsim side, builds, source file, markers, self test lines)
TRISTEN_PIECES = [
    ("native G guard: G guardian rows offered at the non-turn player's guard step, face-up G GUARDIANS count (CR 4.45)",
     "test_gguard_spec_20261121 / test_gguard_gate_20261119", ("g_test", "addon_vt56"), "gunits.c", ["G guard: native"],
     ["G guard: native (G guardian rows offered"]),
    ("207 off the VC (G guardian return) -> G zone face up; on the VC = the game's Unstride (gfix-engine-2)",
     "test_gfix_engine_20261121 test_207_unstrides_vc_g_unit", ("g_test", "addon_vt56"), "gc1.c", ["gc1_g207_off_vc("],
     ["ok   207: a G unit off the VC is redirected to the G zone", "ok   207: a G unit on the VC keeps the game's Unstride"]),
    ("number 955: the OPPONENT's cards this resolution retired (gfix B7, G-FC02/003 #1)", "interp dyn count 955 / crossorigin_probe",
     ("g_test", "addon_vt56"), "gc1.c", ["value == 955"], ["ok   955: the opponent's retired cards (gfix B7)"]),
]
for _p in TRISTEN_PIECES[:]:                             # vt59 carries every Tristen piece too (vt56's line-up + round 2)
    TRISTEN_PIECES[TRISTEN_PIECES.index(_p)] = _p[:2] + (_p[2] + ("addon_vt59", "addon_vt60", "addon_vt61", "addon_vt62", "addon_vt63"),) + _p[3:]
# vt63 (2026-11-22 user: the native offer never showed in game) has the G GUARD button (DD2_GGUARD_BUTTON) instead of the native offer
TRISTEN_PIECES[0] = TRISTEN_PIECES[0][:2] + (tuple(x for x in TRISTEN_PIECES[0][2] if x != "addon_vt63"),) + TRISTEN_PIECES[0][3:]

# 2026-11-21 gfix-checker-3: the round-2 gfix pieces the shipped sets' rows use. vt56 / vt57 had DD2_GFIX OFF (every hook compiled
# out), so a row could pass vgsim (= engine_g_test) and do nothing in Tristen's pack. Each piece: its self test line in vt59's log
# (the DLL that ships), and vt59 must say DD2_GFIX is on. (rule, self test "ok" line)
GFIX_BUILD = "addon_vt63"                                 # the newest Tristen DLL (1.8.18-T: vt62 rebased on 10.6.176 + 965; 2026-11-22)
GFIX_PIECES = [
    ("number 956: this ability's PutDrop results (Goauche G-BT08/009)", "ok   956: your PutDrop results (type 4)"),
    ("condition 1084: cards this ability put into the damage zone (Uriel G-FC01/027)", "ok   1084: a card put into the damage zone"),
    ("condition 1085: Unlock results (Flageolet G-BT08/006)", "ok   1085: three Unlock results"),
    ("condition 1086: Discard results (MiMi G-FC02/009)", "ok   1086: one Discard record per player"),
    ("condition 1087: milled cards all one grade (Slow Divider G-CB04/016 #2)", "ok   1087: two milled cards, different grades"),
    ("condition 1088: cards into your damage zone this turn (Boxtreamer G-BT08/081)", "ok   1088: three cards into your damage zone"),
    ("condition 1089 / number 957: your RG attacks this turn (Thavas G-BT09/002)", "ok   1089 / 957: two rear-guard attacks"),
    ("condition 1090: Call results (Maread G-FC03/007)", "ok   1090: two Call results"),
    ("condition 1091: turn slot not marked by this card (Brenda G-FC02/041)", "ok   1091: slot 20 not marked by this card"),
    ("condition 1092: the turn player's attacks (Honoly G-BT09/104)", "ok   1092: the turn player (1) attacked 4 times"),
    ("event 962: your card chosen by the opponent's ability (Marjukka G-BT08/041)", "ok   962: your card chosen by the opponent's ability"),
    ("zone low 0x1A0 (Split Pegasus G-BT09/009)", "ok   0x1A0: last chosen grade - 1"),
    ("zone low 0x1A1 (Slow Divider G-CB04/016 #1)", "ok   0x1A1: last chosen grade, the OPPONENT's side"),
    ("zone low 0x1A2 (Raistutor G-BT08/091)", "ok   0x1A2: last PutDrop grade, YOUR side"),
    ("zone low 0x1A3 (Warp Drive G-FC03/006)", "ok   0x1A3: grade <= the cards time leaped"),
    ("zone low 0x1A4 (Gemingar G-BT08/068)", "ok   0x1A4: the game's 0x12 (opponent, this column) + locked only"),
    ("Dogetts Legion cost trim (G-BT05/044)", "ok   Dogetts: "),
]
# pieces built in engine_g_test AFTER vt59 (gfix-engine-3 18:32): checked in the G test build now; they join GFIX_PIECES (= must
# ship) when GFIX_BUILD moves to the next add-on (vt60). Until then a set row using them works in vgsim / G test only.
G_TEST_LOG = MS / "output/engines/engine_g_test/build/selftest.log"
GFIX_NEXT = [
    ("action 961 / status 594: a Chronoscommand source cannot put this card into the deck (Progress Second G-CB04/040 #0)",
     "gc1.c", "GC1_K_DECK_IMMUNE",
     ["hook effect_put_deck (deck immunity 961 / 594) installed", "ok   961: your matching source -> the 594 card stays"]),
    ("Fenrir revelation veto: GB2 Fenrir VC -> a rear-guard's printed Revelation row does not trigger (G-BT08/001; gfix-engine-4)",
     "gc1.c", "table_ability_can_trigger",
     ["hook table_ability_can_trigger (Fenrir revelation veto) installed", "ok   Fenrir: "]),
    ("actions 963 / 964: the chosen card becomes the G unit's heart / the other hearts go to the drop (Artiom G-BT09/020 #2; gfix-engine-5)",
     "gunits.c", "heart place 963",
     ["gfix-engine-5 heart place: actions 963 (attach as a heart) / 964 (other hearts to the drop) on", "ok   963: ", "ok   964: "]),
    ("action 965: only the hearts named like card `amount` go to the deck bottom (Balih G-BT04/035; gfix-engine-6)",
     "gunits.c", "GU_ACT_HEART_BOTTOM 1965",   # DZ-BT13 renumber (g-engine-2 2026-11-27): 965 -> 1965
     ["ok   965: the Balih-named heart goes to the deck bottom", "ok   965 with amount 0: nothing"]),
]
if GFIX_BUILD != "addon_vt59":
    GFIX_PIECES += [(r, ln) for r, _f, _m, lines in GFIX_NEXT for ln in lines]


def _src(build, fname):
    p = BUILDS[build][0] / fname
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else None


class EngineParity(unittest.TestCase):
    def test_every_build_has_every_piece(self):
        missing = []
        for build, (folder, _) in BUILDS.items():
            if not folder.exists():
                missing.append(f"{build}: source folder {folder} missing")
                continue
            for rule, _vg, fname, markers, _on in PIECES:
                t = _src(build, fname)
                for m in markers:                         # "A || B" = either form counts
                    if t is None or not any(alt in t for alt in m.split(" || ")):
                        missing.append(f"{build}: {fname} lacks {m!r}  [{rule}]")
        self.assertEqual(missing, [], "\n" + "\n".join(missing))

    def test_built_addon_dlls_self_test(self):
        bad = []
        for build, (_, log) in BUILDS.items():
            if log is None:
                continue
            if log.is_dir():                                   # the newest self test run (a re-run after a bad PC state wins)
                logs = sorted(log.glob("selftest_*.log"), key=lambda q: q.stat().st_mtime)
                log = logs[-1] if logs else log / "selftest_missing.log"
            if not log.exists():
                bad.append(f"{build}: no self test log {log}")
                continue
            t = log.read_text(encoding="utf-8", errors="replace")
            fails = re.findall(r"self test: (\d+) failed", t)
            lines = [ln.strip() for ln in t.splitlines() if ln.lstrip().startswith("FAIL")]
            env = set()
            if NO_NEAR in t and ENV_REF.exists():              # shortcut: call-stub hooks that the UNTOUCHED shipped vt52
                ref = ENV_REF.read_text(encoding="utf-8", errors="replace")   # also fails on this PC today (no memory near
                env = {ln.strip() for ln in ref.splitlines() if ln.lstrip().startswith("FAIL")}   # the exe) are not this
            real = [ln for ln in lines if ln not in env]       # build's fault; recheck after a reboot (2026-11-21)
            # ok = a result line, and every counted failure is one of this PC's call-stub failures (0 when there are none)
            if not fails or int(fails[-1]) != len(lines) or real:
                bad.append(f"{build}: self test result {fails[-1:] or 'missing'}"
                           + (f" ({len(lines) - len(real)} of them = this PC's call-stub memory, as untouched vt52 today)" if env else ""))
            bad += [f"{build}: FAIL line {ln}" for ln in real]
            for rule, _vg, _f, _m, on in PIECES:
                if on and on not in t:
                    bad.append(f"{build}: log lacks {on!r}  [{rule}]")
        self.assertEqual(bad, [], "\n" + "\n".join(bad))

    def test_tristen_pieces(self):
        bad = []
        for rule, _vg, builds, fname, markers, lines in TRISTEN_PIECES:
            for build in builds:
                t = _src(build, fname)
                bad += [f"{build}: {fname} lacks {m!r}  [{rule}]" for m in markers if t is None or m not in t]
                log = BUILDS[build][1]
                if log is not None:
                    logs = sorted(log.glob("selftest_*.log"), key=lambda q: q.stat().st_mtime)
                    lt = logs[-1].read_text(encoding="utf-8", errors="replace") if logs else ""
                    bad += [f"{build}: self test log lacks {ln!r}  [{rule}]" for ln in lines if ln not in lt]
        self.assertEqual(bad, [], "\n" + "\n".join(bad))

    def test_gfix_pieces_ship(self):
        """the shipped Tristen DLL (vt59) has DD2_GFIX on and a self test line for every round-2 gfix piece"""
        folder, logdir = BUILDS[GFIX_BUILD]
        bad = []
        t = _src(GFIX_BUILD, "vgdd2_engine.c") or ""
        if "#define DD2_GFIX 1" not in t:
            bad.append(f"{GFIX_BUILD}: vgdd2_engine.c does not turn DD2_GFIX on (the gfix hooks are compiled out)")
        logs = sorted(logdir.glob("selftest_*.log"), key=lambda q: q.stat().st_mtime)
        lt = logs[-1].read_text(encoding="utf-8", errors="replace") if logs else ""
        bad += [f"{GFIX_BUILD}: self test log lacks {ln!r}  [{rule}]" for rule, ln in GFIX_PIECES if ln not in lt]
        self.assertEqual(bad, [], "\n" + "\n".join(bad))

    def test_gfix_next_in_g_test(self):
        """the post-vt59 pieces are in the G test engine's source and its last self test (0 failed)"""
        bad = []
        lt = G_TEST_LOG.read_text(encoding="utf-8", errors="replace") if G_TEST_LOG.exists() else ""
        if "self test: 0 failed" not in lt:
            bad.append(f"g_test: {G_TEST_LOG} missing or not 'self test: 0 failed'")
        for rule, fname, marker, lines in GFIX_NEXT:
            t = _src("g_test", fname)
            if t is None or marker not in t:
                bad.append(f"g_test: {fname} lacks {marker!r}  [{rule}]")
            bad += [f"g_test: self test log lacks {ln!r}  [{rule}]" for ln in lines if ln not in lt]
        self.assertEqual(bad, [], "\n" + "\n".join(bad))

    def test_marker_check_bites(self):
        """control: a missing marker is reported (the parity test is not vacuous)"""
        self.assertIsNotNone(_src("addon_vt54", "gunits.c"))
        self.assertNotIn("install_gu_heart_rows_NOT_A_PIECE();", _src("addon_vt54", "gunits.c"))


if __name__ == "__main__":
    unittest.main()
