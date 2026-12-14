"""Legion PR v2 (2026-12-06; PR 23 was closed: it carried our whole tester engine). Builds the branch in authors_repo/wt-legion
(branch legion-rest-2 off his origin/main) from the closed PR's commit, keeping ONLY the agreed scope
(notes/upstream/pr_legion_rest_v2_plan_20261206.md):
  cards  EB11 / EB12 / BT17 ver.E + TD17 / PR Card Pack Vintage Vol.4 + their faces, pack art, packs.json rows, TD17 deck;
         the 44 "super:" rows rewritten as plain specs his modtool builds unpatched (scratch super_specs.json, proven
         byte-identical); the Legion heart rows (action 1948, only useful with Stride in vintage) dropped; his cards untouched.
  engine bt17.c, pr04.c (+ action 915 / filter 907), csleevesub.c (user: "the sub-sleeves are fine to stay in") and only
         their wiring: vgdd2_engine.c, aibridge.c (1 line), eb09.c (action 907 check), nounlock.c (action 906),
         egalt.c / skins.c (the sub sleeve pick + vintage Sub Sleeves tab). ENGINE_VERSION 10.6.311.
Nothing is committed or pushed here.
python -E -X utf8 make_upstream_legion2.py ENG_NEW_DIR SUPER_SPECS_JSON
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
UP = WORK / "authors_repo" / "wt-legion"
OLD = "8dbbb581"            # the closed PR 23 commit
V = "10.6.311"
GIT = r"C:\Program Files\Git\cmd\git.exe"
ENG_NEW = Path(sys.argv[1])
SUPER = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
SETS = ["eb11", "eb11_sp", "eb12", "eb12_sp", "bt17", "bt17_sp", "td17", "pr04_vintage"]
ART = ["eb11", "eb12", "bt17", "td17", "pr04_vintage"]
PACK_PNG = ["bt17_logo.png", "bt17_pack.png", "eb11_logo.png", "eb11_pack.png", "eb12_logo.png", "eb12_pack.png",
            "prv_logo.png", "prv_pack.png", "td17_deck.png"]
OUR_PACKS = ["EB11", "EB12", "BT17", "VINTAGE-PR04"]
KEEP_PARTS = {58, 488, 489, 490, 491, 492, 493}   # the name parts the PR cards' rows use (review 2026-12-06)
TEXT_FIXES = [("gc1.c 915", "pr04.c 915"),
              ("; add-on engines only, from the engine build that ships pr04.c)", ")"),
              ("engine pr04.c history 370", "engine pr04.c history 1370"),
              ("Witch (part 410)", "Witch (part 488)"), ("rear-guards (part 410)", "rear-guards (part 488)"),
              ("0x30006, part 410)", "0x30006, part 488)")]   # Witch moved 410 -> 488 (his 410 is another name)
LF = "\n"


def git(*args, env_skip=True):
    import os
    env = dict(os.environ, GIT_LFS_SKIP_SMUDGE="1") if env_skip else None
    return subprocess.run([GIT, "-C", str(UP), *args], capture_output=True, text=True, check=True, env=env).stdout


def edit(name, pairs):
    """each anchor exactly once; the file's own line endings kept"""
    f = UP / name
    raw = f.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else LF
    c = raw.replace("\r\n", LF)
    for old, new in pairs:
        if c.count(old) != 1:
            raise SystemExit(f"{name}: anchor found {c.count(old)} times: {old[:80]!r}")
        c = c.replace(old, new, 1)
    f.write_bytes(c.replace(LF, nl).encode("utf-8"))


def after(anchor, text):
    return (anchor, anchor + text)


# ---- cards -------------------------------------------------------------------------------------------------------------
def cards():
    if not (UP / "cards" / "bt17").is_dir():   # the copy is slow (LFS art); a re-run keeps it and redoes the transforms
        git("checkout", OLD, "--", *[f"cards/{s}" for s in SETS], *[f"art/{a}" for a in ART], *[f"packs/{p}" for p in PACK_PNG])
    hearts = supers = parts_dropped = 0
    for s in SETS:
        for f in sorted((UP / "cards" / s).glob("*.json")):
            d = json.loads(f.read_text(encoding="utf-8"))
            rel = f"{s}/{f.name}"
            ab = SUPER.get(rel, d.get("abilities"))
            if rel in SUPER:
                supers += sum(1 for a in ab if isinstance(a, dict) and "Super mod row" in str(a.get("_note", "")))
            keep = []
            for a in ab or []:
                if isinstance(a, dict) and ((a.get("set") or {}).get("steps[0].effects[0].action") == 1948
                                            or "legion_heart_row" in str(a.get("_note", ""))):
                    hearts += 1
                    continue
                keep.append(a)
            if "abilities" in d:
                d["abilities"] = keep
            if isinstance(d.get("_source"), str):   # "tester add-on 1.8.44 on DZ-BT13.3.2, 2026-12-05" -> his base + today
                d["_source"] = re.sub(r"tester add-on [\d.]+ on DZ-BT[\d.]+, \d{4}-\d\d-\d\d", "on DZ-BT13.3.3, 2026-12-06", d["_source"])
            if any(isinstance(a, dict) and str(a.get("from", "")).startswith("super:") for a in keep):
                raise SystemExit(f"{rel}: a super: row is left")
            if isinstance(d.get("name_parts"), dict):   # only the parts the PR's rows use (review: 86 leftover G / Touken parts)
                gone = [k for k in d["name_parts"] if int(k) not in KEEP_PARTS]
                for k in gone:
                    del d["name_parts"][k]
                parts_dropped += len(gone)
                if not d["name_parts"]:
                    del d["name_parts"]
            s_ = json.dumps(d, ensure_ascii=False, indent=2)
            for a, b in TEXT_FIXES:
                s_ = s_.replace(a, b)
            with open(f, "w", encoding="utf-8", newline=LF) as out:
                out.write(s_ + LF)
    print(f"cards: {parts_dropped} unused name parts dropped")
    return hearts, supers


def packs():
    old = json.loads(git("show", f"{OLD}:packs/packs.json"))
    p = UP / "packs" / "packs.json"
    cur = json.loads(p.read_text(encoding="utf-8"))
    new = [x for x in old["packs"] if x.get("code") in OUR_PACKS]
    for x in new:
        sh = x.get("shop") or {}
        if "_about" in sh:
            sh["_about"] = sh["_about"].replace("engine v10.6.309", f"engine v{V}")
        if x["code"] == "VINTAGE-PR04":   # exact codes ($): "PR/0116" would also take his PR/0116EN (prefix match)
            x["cards"] = [c if c.endswith(("/", "$")) else c + "$" for c in x["cards"] if c != "VINTAGE-PR04/"]
    fc02 = next(x for x in cur["packs"] if x.get("code") == "FC02")
    k = fc02["cards"].index("PR/0159")    # his prefix would also take our PR/0159JP: exact, same cards for him
    fc02["cards"][k] = "PR/0159$"
    i = next(k for k, x in enumerate(cur["packs"]) if x.get("code") == "CUSTOM")
    cur["packs"][i:i] = new
    td17 = [x for x in old["decks"] if x.get("code") == "TD17"]
    if any(x.get("index") == td17[0]["index"] or x.get("recipe") == td17[0]["recipe"] for x in cur["decks"]):
        raise SystemExit("TD17 deck index / recipe clashes with his decks")
    cur["decks"] += td17
    with open(p, "w", encoding="utf-8", newline=LF) as out:
        json.dump(cur, out, ensure_ascii=False, indent=2)
        out.write(LF)


def make_package():
    """the closed PR's make_package.py hunks (package lists, vintage set prefixes, credits, summary lines), on his newest"""
    diff = git("diff", "c3e474ad", OLD, "--", "package/make_package.py")
    diff = diff.replace("engine v10.6.309 = the tester add-on engine", f"engine v{V}: bt17.c / pr04.c / csleevesub.c")
    pf = UP / "_pr_make_package.diff"
    pf.write_text(diff, encoding="utf-8", newline=LF)
    try:
        git("apply", "--3way", "--whitespace=nowarn", str(pf))
    finally:
        pf.unlink()
    git("reset", "-q", "--", "package/make_package.py")   # 3way stages; keep it a plain working-tree change


# ---- engine ------------------------------------------------------------------------------------------------------------
def engine():
    for f in ("bt17.c", "pr04.c", "csleevesub.c"):
        (UP / "engine" / f).write_bytes((ENG_NEW / f).read_bytes().replace(b"\r\n", b"\n"))
    T = f"/* v{V} vintage Legion PR (Tristen) */"
    edit("engine/vgdd2_engine.c", [
        (' * v10.6.289 (ranked.c / logscreen.c / season.c, 2026-12-03: Ranked Season 2)',
         f' * v{V} (PR by Tristen: the rest of vintage Legion, EB11 / EB12 / BT17 ver.E + TD17 / PR Card Pack Vintage Vol.4):' + LF +
         ' *  bt17.c (marker 0x110, actions 906-908, filter 900, condition 1067, the Limit Break 4 enablers; eb09.c checks 907,' + LF +
         ' *  nounlock.c keeps 906\'s cards locked), pr04.c (actions 1966 / 915, filter 907, history 1370 from aibridge.c\'s shuffle' + LF +
         ' *  detour), csleevesub.c (custom SUB sleeves: egalt.c " ss=" pick + Sub Sleeves list, a vintage Sub Sleeves tab with' + LF +
         ' *  skins.c g_acc_vsub). Zone lows 0xE0 / 0xE1 (approxfix.c, merged in v10.6.95 but never wired) now in zonehigh_hook and' + LF +
         ' *  its in-battle mid hook installed: BT17/044, BT17/084, EB11/009. Shop rows 80 EB11, 81 EB12 (tab 10), 82 BT17 (tab 9),' + LF +
         ' *  83 VINTAGE-PR04 (tab 11); CUSTOM moves to 84 (EXTRA_SHOP_MAX 30: his 2 spare rows kept).' + LF +
         ' * v10.6.289 (ranked.c / logscreen.c / season.c, 2026-12-03: Ranked Season 2)'),
        ('#define ENGINE_VERSION "10.6.310"', f'#define ENGINE_VERSION "{V}"'),
        after("static int dzbt11_e4_effect(int16_t action, uint8_t *targets);   /* DZ-BT11 E4 */" + LF,
              f"static int bt17_card_stays_locked(uint8_t *live, int32_t turn);   {T}" + LF +
              "static int bt17_null_check(void *card);" + LF +
              "static uint8_t bt17_behind_filter(void *card, int32_t value);" + LF +
              "static uint8_t bt17_marker_column(uint8_t *self, uint8_t *extra);   /* bt17.c: trigger marker 0x110 */" + LF +
              "static void bt17_break_effect(uint16_t player, uint8_t *targets);" + LF +
              "static int bt17_break_noted(uint8_t *mate);" + LF +
              "static uint8_t bt17_battle_phase(void *ctx);" + LF +
              "static void bt17_stay_locked_effect(uint8_t *targets);" + LF +
              "static void bt17_null_check_effect(uint16_t player);" + LF +
              "static void install_bt17(void);" + LF +
              "static void self_test_bt17(void);" + LF +
              "static void bt17_fight_reset(void);" + LF),
        after("static void lockleave_fight_reset(void);  /* v10.6.144 */" + LF,
              f"static void install_pr04(void);           {T} pr04.c: actions 1966 / 915, filter 907, history 1370" + LF +
              "static void self_test_pr04(void);" + LF +
              "static void pr04_fight_reset(void);" + LF +
              "static void pr04_on_shuffle(uint8_t *fighter, int zone);   /* pr04.c, from aibridge.c ai_shuffle_hook */" + LF +
              "static void *pr04_front_orig_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);" + LF +
              "static void *pr04_regard_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);" + LF +
              "static uint8_t pr04_pos_filter(void *card, int32_t value);" + LF),
        after("static void install_approxfix(void);" + LF,
              f"static void approxfix_vc_names(uint16_t player, uint8_t *q);    {T}" + LF +
              "static void approxfix_not_battle(uint16_t player, uint8_t *q);" + LF),
        after("        if (sel && q && *(uint16_t *)sel == 0xF7) GUARDED(\"zone low 0xF7\", namesel_zone_low_every(q));   /* v10.6.95: any chosen card's name, Master Wisteria (namesel.c) */" + LF,
              "        if (sel && q && *(uint16_t *)sel == 0xE0) GUARDED(\"zone low 0xE0\", approxfix_vc_names(player, q));   " + T + " approxfix.c: BT17/044, BT17/084" + LF +
              "        if (sel && q && *(uint16_t *)sel == 0xE1) GUARDED(\"zone low 0xE1\", approxfix_not_battle(player, q));   " + T + " approxfix.c: EB11/009" + LF),
        ("    (void)install_approxfix;  /* its in-battle mid hook (zone low 0xE1) is not installed: no row of this version uses it */",
         "    install_approxfix();      " + T + " its in-battle mid hook: zone low 0xE1 (EB11/009 Witch of Cursed Talisman, Etain)"),
        after("static void self_test_csleeve(void);" + LF,
              f"static void install_csleeve_sub(void);   {T} csleevesub.c" + LF + "static void self_test_csleeve_sub(void);" + LF),
        after("    if (kind == 1066) return legion_turn_condition(ctx);         /* v10.6.192: you performed Legion this turn (legion.c) */" + LF,
              f"    if (kind == 1067) return bt17_battle_phase(ctx);             {T} your battle phase (bt17.c)" + LF),
        after("            if (hi == 0x111) r = r && approxfix_marker_front(self, extra);   /* v10.6.264: the opponent's front-row card, your turn (approxfix.c) */" + LF,
              f"            if (hi == 0x110) r = r && bt17_marker_column(self, extra);   {T} the opponent's card from this unit's column (bt17.c)" + LF),
        after("    if (action == 905) { delete_effect(a, targets); return NULL; }  /* v10.6.264: delete the opponent's vanguards (delete.c) */" + LF,
              f"    if (action == 906) {{ bt17_stay_locked_effect(targets); return NULL; }}   {T} chosen cards stay locked (bt17.c)" + LF +
              "    if (action == 907) { bt17_null_check_effect(a); return NULL; }          /* the next check's trigger effect is nullified (bt17.c) */" + LF +
              "    if (action == 908) { bt17_break_effect(a, targets); return NULL; }      /* the opponent's Legion mate leaves (bt17.c) */" + LF),
        after("    if (action == 909) { approxfix_mark(a, eff, targets); return NULL; }    /* v10.6.95: turn slot used (approxfix.c) */" + LF,
              "    if (action == 1966) { void *r4 = NULL; GUARDED(\"pr04 front-row original power (1966)\", r4 = pr04_front_orig_effect(x, a, b, c, row, eff, targets, addl)); return r4; }   "
              + T + " pr04.c (VZ/001)" + LF +
              f"    if (action == 915) return pr04_regard_effect(x, a, b, c, row, eff, targets, addl);   {T} pr04.c: regarded as the chosen card" + LF),
        after("    if (type == 901 || type == 902) return approxfix_filter(rec ? LIVE(rec) : NULL, type, value);   /* v10.6.264: approxfix.c */" + LF,
              f"    if (type == 900) return bt17_behind_filter(rec ? LIVE(rec) : NULL, value);   {T} bt17.c" + LF +
              f"    if (type == 907) return pr04_pos_filter(rec ? LIVE(rec) : NULL, value);   {T} pr04.c position mask" + LF),
        after("    if (crit && (crit[0] == 901 || crit[0] == 902)) return approxfix_filter(card, crit[0], crit[2]);   /* v10.6.264: approxfix.c */" + LF,
              f"    if (crit && crit[0] == 900) return bt17_behind_filter(card, crit[2]);   {T} bt17.c" + LF +
              f"    if (crit && crit[0] == 907) return pr04_pos_filter(card, crit[2]);   {T} pr04.c" + LF),
        ("        if (dl_is_mate(card)) r->resume = (uint64_t)RVA(0x1400da4b7);",
         f"        if (dl_is_mate(card) && !bt17_break_noted(card)) r->resume = (uint64_t)RVA(0x1400da4b7);   {T} action 908"),
        ("                *(uint16_t *)(act + 0xD42) = 10;            /* soul */",
         f"                *(uint16_t *)(act + 0xD42) = bt17_break_noted(mate) ? 11 : 10;   /* soul; drop for action 908 (bt17.c, v{V}) */"),
        ("(uint32_t)FC_PLAYER(card) | (10u << 16);",
         f"(uint32_t)FC_PLAYER(card) | ((bt17_break_noted(card) ? 11u : 10u) << 16);   {T} action 908"),
        ('    {79, "D-PR-2026", 500, 7},  /* (80 CUSTOM, filter tile only) */',
         '    {79, "D-PR-2026", 500, 7},' + LF +
         f'    {{80, "EB11", 200, 10}},   {T}' + LF +
         f'    {{81, "EB12", 200, 10}},   {T}' + LF +
         f'    {{82, "BT17", 200, 9}},   {T}' + LF +
         f'    {{83, "VINTAGE-PR04", 300, 11}},   {T}  /* (84 CUSTOM, filter tile only) */'),
        ("#define EXTRA_SHOP_MAX 26", "#define EXTRA_SHOP_MAX 30"),
        after("    install_delete();        /* v10.6.264 */" + LF, f"    install_bt17();          {T}" + LF),
        after("    install_ai_bridge();      /* v10.6.84: the fan CPU AI's Lua bridge (aibridge.c), after sealed.c (shares its loader detour) */" + LF,
              f"    install_pr04();           {T} pr04.c" + LF),
        after("    install_csleeve();        /* v10.6.279: csleeve.c, after egalt.c */" + LF,
              f"    install_csleeve_sub();    {T} csleevesub.c, after csleeve.c" + LF),
        after('#include "delete.c"       /* v10.6.264: Link Joker delete (BT16 PR) */' + LF,
              f'#include "bt17.c"         {T} BT17 / TD17 (after delete.c, markers.c, dzbt11_e5.c)' + LF),
        ('#include "aibridge.c"    /* v10.6.84:',
         f'#include "pr04.c"         {T} VINTAGE-PR04 (after namesel.c, before aibridge.c)' + LF + '#include "aibridge.c"    /* v10.6.84:'),
        after('#include "csleeve.c"      /* v10.6.279: custom sleeve pictures (after egalt.c) */' + LF,
              f'#include "csleevesub.c"   {T} custom SUB sleeve pictures (after csleeve.c)' + LF),
        after("    delete_fight_reset();   /* v10.6.264 */" + LF, f"    bt17_fight_reset();     {T}" + LF + "    pr04_fight_reset();" + LF),
        after("    self_test_delete();      /* v10.6.264 */" + LF, f"    self_test_bt17();        {T}" + LF + "    self_test_pr04();" + LF),
        after("    self_test_csleeve();" + LF, f"    self_test_csleeve_sub(); {T}" + LF),
        # his skins / egalt checks are the game's 7-tab vintage mapping: run them with the vintage Sub Sleeves tab off
        ("    self_test_skins();                          /* +v10.6.121 */",
         "    { int vs0 = g_acc_vsub; g_acc_vsub = 0; self_test_skins(); g_acc_vsub = vs0; }   /* +v10.6.121; g_acc_vsub off: v" + V + " */"),
        ("    self_test_egalt();" + LF, "    { int vs0 = g_acc_vsub; g_acc_vsub = 0; self_test_egalt(); g_acc_vsub = vs0; }   " + T + LF),
    ])
    edit("engine/aibridge.c", [after(
        '    if (fighter) GUARDED("ai notes shuffle", ai_on_shuffle(fighter, (int)(int16_t)zone));' + LF,
        f'    if (fighter) GUARDED("pr04 history 1370", pr04_on_shuffle(fighter, (int)(int16_t)zone));   {T} pr04.c' + LF)])
    edit("engine/eb09.c", [
        ("        int nul = 0;" + LF + "        if (state >= 8 && state <= 13) {",
         "        int nul = 0, once = 0;" + LF +
         f"        GUARDED(\"trigger check (action 907)\", once = bt17_null_check(*(void **)(act + 0x1a0)));   {T} bt17.c: used up by any check" + LF +
         "        if (state >= 8 && state <= 13) {"),
        ("            if (nul) state = 0xe;", "            if (nul || once) state = 0xe;")])
    edit("engine/nounlock.c", [
        ("        if (g_nounlock_turn[p] == turn) continue;",
         "        if (g_nounlock_turn[p] == turn || bt17_card_stays_locked((uint8_t *)LIVE(r), turn)) continue;")])
    S = f" v{V} csleevesub.c"
    edit("engine/egalt.c", [
        ("char sl[64]; } EgPick;", "char sl[64]; char ss[64]; } EgPick;"),
        ("                k->sl[j] = 0;" + LF + "                p--;" + LF + "            }" + LF,
         "                k->sl[j] = 0;" + LF + "                p--;" + LF + "            }" + LF +
         f"            else if (strncmp(p + 1, \"ss=\", 3) == 0) {{   /*{S}: custom SUB sleeve file */" + LF +
         "                size_t j = 0;" + LF +
         "                for (p += 4; *p && *p != ' ' && j + 1 < sizeof k->ss; p++) k->ss[j++] = *p;" + LF +
         "                k->ss[j] = 0;" + LF + "                p--;" + LF + "            }" + LF),
        ('        if (k->sl[0] && n < cap) n += (size_t)snprintf(buf + n, cap - n, " sl=%s", k->sl);' + LF,
         '        if (k->sl[0] && n < cap) n += (size_t)snprintf(buf + n, cap - n, " sl=%s", k->sl);' + LF +
         f'        if (k->ss[0] && n < cap) n += (size_t)snprintf(buf + n, cap - n, " ss=%s", k->ss);   /*{S} */' + LF),
        ("static int cs_sw(Regs *r, int sw);", f"static int css_sw(Regs *r, int sw);   /*{S}: Sub Sleeves (list 2) */" + LF +
         "static int cs_sw(Regs *r, int sw);"),
        ("    if (v == 1 && cs_sw(r, sw)) return 0;" + LF, "    if (v == 1 && cs_sw(r, sw)) return 0;" + LF +
         f"    if (v == 2 && css_sw(r, sw)) return 0;   /*{S} */" + LF),
        ("    return 7 + (fmt == 1) + n;", f"    return 7 + (fmt == 1 || g_acc_vsub) + n;   /*{S}: vintage Sub Sleeves tab */"),
        ("    return k + (k >= 2 && *(const int32_t *)(obj + EG_FMT) == 2);",
         f"    return k + (!g_acc_vsub && k >= 2 && *(const int32_t *)(obj + EG_FMT) == 2);   /*{S} */"),
        ("    int n = 7 + (*(const int32_t *)(obj + EG_FMT) == 1);",
         f"    int n = 7 + (*(const int32_t *)(obj + EG_FMT) == 1 || g_acc_vsub);   /*{S} */")])
    edit("engine/skins.c", [
        ("static int g_acc_list_base = 0x4390;",
         f"static int g_acc_vsub;   /*{S}: vintage decks get the Sub Sleeves tab too (tab k = list k) */" + LF +
         "static int g_acc_list_base = 0x4390;"),
        ("    k = kind + (kind >= 2 && *(const int32_t *)(s + 0x4380) == 2);",
         f"    k = kind + (!g_acc_vsub && kind >= 2 && *(const int32_t *)(s + 0x4380) == 2);   /*{S} vintage tab */")])
    # "/* T */ words" -> "/* T: words */" (a bare tail after the comment would be code)
    tail = re.compile(re.escape(T) + r" (?!\s*/\*)([^\r\n]+)")
    for name in ("engine/vgdd2_engine.c", "engine/aibridge.c", "engine/eb09.c"):
        f = UP / name
        raw = f.read_bytes().decode("utf-8")
        f.write_bytes(tail.sub(lambda m: T[:-3].rstrip() + ": " + m.group(1).rstrip() + " */", raw).encode("utf-8"))
    # the shop table's row count = EXTRA_SHOP_MAX
    t = (UP / "engine" / "vgdd2_engine.c").read_text(encoding="utf-8")
    m = re.search(r"g_extra_shop\[\] = \{\n(.*?)\n\};", t.replace("\r\n", LF), re.S)
    n = len(re.findall(r'^\s*\{\d+, "', m.group(1), re.M))
    if n != 28:   # his 24 rows + our 4; EXTRA_SHOP_MAX keeps his 2 spare slots (24 / 26 -> 28 / 30)
        raise SystemExit(f"shop rows {n}, expected 28 (EXTRA_SHOP_MAX 30)")


def main():
    if git("rev-parse", "--abbrev-ref", "HEAD").strip() != "legion-rest-2":
        raise SystemExit("wt-legion must be on legion-rest-2")
    # a re-run: his files back to his main, our new engine files out; the copied card / art files stay (cards() redoes them)
    git("checkout", "HEAD", "--", "engine", "package/make_package.py", "packs/packs.json")
    for f in ("bt17.c", "pr04.c", "csleevesub.c"):
        (UP / "engine" / f).unlink(missing_ok=True)
    git("reset", "-q", "--", "engine/bt17.c", "engine/pr04.c", "engine/csleevesub.c")   # an intent-to-add (git add -N) from a review
    left = [l for l in git("status", "--porcelain").splitlines() if not any(s in l for s in ("cards/", "art/", "packs/"))]
    if left:
        raise SystemExit(f"wt-legion has other changes: {left[:5]}")
    hearts, supers = cards()
    packs()
    make_package()
    engine()
    print(f"cards: {supers} super rows as plain specs, {hearts} heart rows dropped; packs + TD17; make_package; engine v{V}")
    print(git("status", "--porcelain", "--", "engine", "package", "packs", "modtool.py").strip())


if __name__ == "__main__":
    main()
