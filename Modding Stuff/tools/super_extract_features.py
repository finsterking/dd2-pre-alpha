"""Features of the DD2 Super mod -> F:\\DD2 Super Mod Data\\features (run after super_extract.py; user 2026-11-14).

Its dinput8.dll writes log lines tagged "[Tag] ..." per subsystem: those lines (+ the ini keys and their comments) are the
best record of how each feature works. Per group folder: README.md + one <Tag>.md per tag with the ini lines and every
DLL string of that tag. Also: the Lua CPU AI blocks, a byte diff of their VGDD2.exe against ours, the deck TSV split by
format and by set (decks.tsv in each set folder), texreplace / ReShade files, and a "their engine code" section in each
set's how.md (DLL strings naming the set code).
cd "Modding Stuff/tools" && python -E -X utf8 super_extract_features.py
"""
import pickle
import re
import shutil
from collections import defaultdict
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
SUPER = Path(r"F:\DD2 Super mod")
OUR_EXE = TOOLS.parents[1] / "VGDD2.exe"
OUT = Path(r"F:\DD2 Super Mod Data")
F = OUT / "features"

GROUPS = {   # group folder: (what it is, tags; a tag ending in * is a prefix)
    "premium_vintage_rules": ("'Premium' = their Vintage: D/DZ cards in Vintage decks plus old-era mechanics as rules "
                              "(Lord, Delete, LB enablers, Legion, Stride, G guardians, Ultimate Stride, hearts, Gifts, "
                              "markers, tickets). Ours: Vintage per set with card-specific engine code.",
                              ["Premium", "PremiumAI", "W2P*", "P7", "DeckRulesP20", "StdRestrict", "ZerithRule", "Grade5"]),
    "set_engine_extensions": ("Engine code for the mechanics of their extra sets (Buddyfight, Monster Strike, Touken, "
                              "BanG Dream, Shaman, CoroCoro, Mushiking ...) and new card ops / filters / conditions. "
                              "W2Mxx = their work-package items (card mechanics).",
                              ["TB01Ext", "BT09Ext", "ToukenExt", "MonstExt", "MonsterBox", "Mushiking", "CoroCoro",
                               "ShamanExt", "CollabExt", "W2M*", "StepExt", "PlaceExt", "CallExt", "BattleExt", "UnlockExt",
                               "RedirectAttack", "BoosterEnd", "ZoneBackRow", "WinOp", "NotHit", "RideLockNotRace",
                               "LoveBerryCall", "VTC", "DLegion", "Music", "Volundr", "Kiwame", "KiryuCount", "OverSoul",
                               "CostCancel", "SeratousiaCost", "ExtOps", "ExtFilters", "ExtCond", "Drive", "Critical",
                               "Power", "RideCopy", "AnswerBoost", "Forge", "ParAlias", "AliasLimit", "A8*", "LastEffects"]),
    "cpu_fight": ("CPU Fight modes and CPU behaviour outside the Lua AI: Extreme / Clan Fight, Yuki random decks, final-turn "
                  "music, fight start, AI fixes (AutoPickPos exe patch).",
                  ["AutoFight", "CpuFlair", "FinalTurn", "ClanFight", "CpuFightModes", "FightStart", "FightDirect",
                   "FightMenu", "YukiDeck*", "AiFix*", "Headless", "Training"]),
    "deck_editor": ("Deck editor and deck storage: 200 slots, legality guard, Auto Fill, deck copy key, G deck in the editor.",
                    ["SmEditor", "XnEditor", "DeckLimit", "DeckLegalGuard", "DeckUX", "DeckCopy", "DeckDelete", "AutoFill",
                     "DeckEditorGTrig", "EditorPerf", "PoolUnpin", "AbilityPool", "NgWordFilter"]),
    "ui_and_text": ("UI art (rarity marks, nation flags), yes/no prompt text, ability text boxes, pack screens, Energy "
                    "Generator / token art choice.",
                    ["UiArt", "UiBranding", "Nations", "YesNoText", "TextSlot", "AbilGuard", "PackCap", "PackCap2",
                     "PackWide", "PackDetailCap", "EgAlt", "TokAlt", "SpPrev", "Capture", "FaIndex"]),
    "performance": ("High-refresh rendering (144 fps, logic at 60), texture / Lua / zlib speedups, timer and thread fixes.",
                    ["SmoothFPS", "RefreshRate", "WindowedRefresh", "TexPerf", "TexUpload", "StutterProbe", "LuaPerf",
                     "ZlibPerf", "LoopPerf", "StartupPerf", "GpuPollFix", "NoBgThrottle", "TimerRes1ms", "TickRate"]),
    "misc": ("Everything else: VP bonus, skip splash, phase skip, offline switch, their self-tests.",
             ["VpBonus", "SkipSplash", "PhaseSkip", "DisableOnline", "Test"]),
}
OURS = {   # checked against our memory notes 2026-11-14 (ours / partly / no); every other tag says "not checked"
    "DLegion": "ours: D-Legion handling (engine code since v9)", "Test": "ours: EngineSelfTest export",
    "SmoothFPS": "partly: donor 90 fps + our display.c draw rate (no 144 / logic split)",
    "RefreshRate": "partly: display.c keeps the draw rate when the option says 60",
    "DeckLimit": "ours: unlimited library.bin deck library (other design)", "Nations": "partly: nation tabs in the deck library (deckfilter.c)",
    "ClanFight": "partly: donor One Clan Vintage", "CpuFightModes": "partly: donor EXTREME fights",
    "Music": "partly: Music cards per set where built", "DisableOnline": "no (do not copy: ours keeps online play)",
    "Premium": "partly: Vintage per set with card engine code (legion.c, gunits.c, markers.c, delete.c), not as format rules",
    "AiFix.AutoPickPos": "no: not needed for our cards (all ability indices 0..n-1)", "AiFix": "partly: our trained per-card AI",
    "TB01Ext": "partly: our private dz_tb_buddyfight test mod (vgsim only)", "Training": "partly: our vgsim learn / train",
    "Headless": "partly: our autoplay (engine 10.6.119)", "Capture": "partly: our replays (.vgr)",
}

# plain-English "what it is" per tag, read from its log strings 2026-11-14 ("unclear" where the strings do not say)
LABELS = {
    "AiFix.AutoPickPos": "CPU uses optional AUTO abilities of cards whose list does not start at ability 0 (exe patch)",
    "AiFix": "switch for their CPU AI fixes (off when the exe differs)",
    "AutoFight": "CPU-vs-CPU fights run automatically, results logged",
    "ClanFight": "Clan Fight mode: one-clan decks, Link Joker Reverse rule, saved settings",
    "CpuFightModes": "CPU Fight 3-way toggle Standard / Extreme / Clan Fight, 46 NPCs unlocked",
    "CpuFlair": "CPU decks randomly use other printings (foils / parallels) of their cards",
    "FightDirect": "main menu Fight goes straight to CPU Fight",
    "FightMenu": "reworked CPU Fight menu: format toggle, Random Deck button",
    "FightStart": "Auto Janken: random rock-paper-scissors winner, minigame skipped",
    "FinalTurn": "CPU declares Final Turn (music + VP bonus when you survive it)",
    "Headless": "game window kept off-screen, never steals focus (for automatic runs)",
    "Training": "Training mode: ride deck of 5 with one chosen card allowed in the editor",
    "YukiDeck.HideDifficulty": "Yuki random deck: difficulty plate hidden",
    "YukiDeck": "Yuki random decks for CPU fights",
    "AbilityPool": "ability slots raised from 512",
    "AutoFill": "deck editor Auto Fill",
    "DeckCopy": "deck copy key in the deck list",
    "DeckDelete": "deck delete in the deck list",
    "DeckEditorGTrig": "deck editor G zone panel and 7-trigger stats / filters",
    "DeckLegalGuard": "illegal decks repaired in the fight's copy instead of soft-locking; restriction list enforced",
    "DeckLimit": "more deck slots (200), save area extended",
    "DeckUX": "decks with errors save without the warning",
    "EditorPerf": "faster deck editor search (name table, pool index)",
    "NgWordFilter": "NG-word masking of names switched off",
    "PoolUnpin": "engine threads no longer pinned to one CPU",
    "SmEditor": "Stride Deckset dialog in the deck editor",
    "XnEditor": "special deck construction rules in the editor (Gehenna Prisoners, Zerith Fantome G3, Raindalt, Gacha Redora)",
    "DisableOnline": "online play switched off",
    "PhaseSkip": "end-phase confirmations follow the Play Confirmation setting",
    "SkipSplash": "logo splash screens skipped",
    "Test": "their self-tests (nation pages, VTC)",
    "VpBonus": "extra VP bonuses on the fight result (last stand, big hit, full field ...)",
    "GpuPollFix": "GPU poll Sleep(1) replaced by a 1 ms wait",
    "LoopPerf": "main loop clamp / pool lock fixes",
    "LuaPerf": "faster Lua AI: arena allocator, chunk cache, GC control",
    "NoBgThrottle": "Windows power throttling (EcoQoS) switched off",
    "RefreshRate": "draw rate for the 60 Hz option",
    "SmoothFPS": "high-refresh drawing (e.g. 144 Hz) with the logic left at its rate",
    "StartupPerf": "faster startup (scene pump, deck check batch)",
    "StutterProbe": "frame-time logging per minute (stutter hunt)",
    "TexPerf": "texture loading speedups (pool, fast TGA, DDS)",
    "TexUpload": "one texture upload instead of two",
    "TickRate": "logic tick rate forced",
    "TimerRes1ms": "1 ms Windows timer resolution",
    "WindowedRefresh": "no refresh-rate change while windowed",
    "ZlibPerf": "faster zlib inflate for archive reads",
    "DeckRulesP20": "deck rules: same-name copy limit, Aqua 6 cap, Pearl Sisters mixed limit",
    "Grade5": "grade 5 cards as their own grade",
    "P7": "retire of a 'mate' unit with its leader (attach statuses end)",
    "Premium": "Premium (their Vintage) format rules: Lord, all-clan, Delete, Limit Break, Stride, hearts, Ultimate Stride",
    "PremiumAI": "CPU AI state for Premium (legion, delete, LB, accel, gift)",
    "StdRestrict": "official Standard restriction list in the editor and fights",
    "W2P10": "Premium package 10: success / replacement / column / Brave / Regiment-battle numbers 812-939",
    "W2P11": "Premium package 11: Hollow / G rear-guard races (race 985)",
    "W2P12": "Premium package 12: exact Ultimate Stride, Gyze unlock",
    "W2P13": "Premium package 13: Gifts (unclear beyond 'gift' and 'skills' counts)",
    "W2P14": "Premium package 14 (unclear: logs only a skill count)",
    "W2P15": "Premium package 15 (unclear: logs only a skill count)",
    "W2P16": "Premium package 16 (unclear: logs only a skill count)",
    "W2P17": "Premium package 17 (unclear: logs only a skill count)",
    "W2P18": "Premium package 18 (unclear: logs only a skill count)",
    "W2P19": "Premium package 19 (unclear: logs only a skill count)",
    "W2P6": "Premium package 6: trigger effects nullified by a CONT (numbers 760-933)",
    "W2P7": "Premium package 7: change the attacked unit, guards moved (numbers 785-969)",
    "W2P8": "Premium package 8: AUTO pays no cost until paid once / end of turn (numbers 790-997)",
    "W2P9": "Premium package 9: Gift acquisition, Protect identity",
    "ZerithRule": "Zerith ride deck rule: Fantome grade 3s count as Zerith (Kiwame extension)",
    "A8Club": "card 'club' resolution (unclear from the log)",
    "A8Dress": "Dress host / originals moves (unclear beyond that)",
    "A8DressDeck": "Dress cards going to the deck (unclear beyond that)",
    "A8Seza": "Seza Soul Charge counted in the turn history",
    "A8SezaHistory": "Seza Soul Charge history counts",
    "A8SezaNative": "Seza Soul Charge history (native path)",
    "A8Workshop": "Workshop chooses a Zedhlans card (unclear beyond that)",
    "A8Xover": "crossover (Xover) Dress role selection (unclear beyond that)",
    "AliasLimit": "alias cards share the copy limit of the name they count as",
    "AnswerBoost": "native decimal number declaration",
    "BattleExt": "battle extensions: attackable circles, grade 2+ rear-guards also battled",
    "BoosterEnd": "new timing: end of the battle your rear-guard boosted",
    "BT09Ext": "D-BT09-era mechanics: chosen grade +-1, name-keyword counts, timings 500-501",
    "CallExt": "call extensions: new call destinations 40-42, ride by ability",
    "CollabExt": "collab-set mechanics: same race as vanguard, not in bind, Quintuplets' Memories",
    "CoroCoro": "CoroCoro collab mechanics (ops, conditions, timings)",
    "CostCancel": "X Cancel in cost-choice menus",
    "Critical": "critical (unclear: empty log line)",
    "DLegion": "D-Legion (ride-deck card returned face up)",
    "Drive": "scripted input driver for automatic tests",
    "ExtCond": "table of their new condition numbers",
    "ExtFilters": "table of their new card filters",
    "ExtOps": "table of their new action (op) numbers",
    "Forge": "Forge (order zone count, reveal from deck, power)",
    "KiryuCount": "count of ride-deck card names in soul / drop (grade / power up)",
    "Kiwame": "Kiwame crests: cards named like the vanguard become grade 3 Twin Drive",
    "LastEffects": "Over Trigger flow and Growth Factor detach fixes",
    "LoveBerryCall": "witch order count by distinct names (Love Berry)",
    "MonsterBox": "Monster Strike Monster BOX zone and Scout",
    "MonstExt": "Monster Strike mechanics: declared grade, different names, retire raises",
    "Mushiking": "Mushiking collab: Attack cards, set-order lock",
    "Music": "Music orders on the back-row centre RC, dropped at end of turn",
    "NotHit": "new timings: when this / your unit's attack does not hit",
    "OverSoul": "Over Soul",
    "ParAlias": "parallel printings share their base card's ability classes",
    "PlaceExt": "position / persona timings and filters",
    "Power": "power (unclear: one log word)",
    "RedirectAttack": "change the attacked unit",
    "RideCopy": "ride copying names and abilities (op 928)",
    "RideLockNotRace": "filter 'NOT race' for ride locks",
    "SeratousiaCost": "Seratousia cost payable when grade <= opponent's",
    "ShamanExt": "Shaman King collab mechanics",
    "StepExt": "forced intercept, late boost, trigger unit",
    "TB01Ext": "Buddyfight (D-TB01-era) mechanics: trigger orders to GC, shields, draw / critical triggers",
    "ToukenExt": "Touken Ranbu collab mechanics (Training ride names, same-column back row)",
    "UnlockExt": "unlock at the end of the opponent's next turn",
    "Volundr": "Arms orders on units, removes 'cannot activate AUTO'",
    "VTC": "trigger power / critical given to the vanguard (VTC)",
    "W2M10": "mechanics package 10: chosen columns",
    "W2M11": "mechanics package 11: Music locks the back-centre RC",
    "W2M12": "mechanics package 12: opponent drive-check Critical",
    "W2M13": "mechanics package 13: attack-power conditions",
    "W2M14": "mechanics package 14: token alt art ids (Persona Shield, Energy, Dragontree, Infinity Eyes)",
    "W2M15": "mechanics package 15: Buddy Monster (Buddyfight)",
    "W2M16": "mechanics package 16: attack without [Rest], extra attacks",
    "W2M17": "mechanics package 17: data only, parallel ability pairs",
    "W2M18": "mechanics package 18: Sin Skill",
    "W2M19": "mechanics package 19: tokens and the gauge zone",
    "W2M22": "mechanics package 22: trigger shared with front-row collab rear-guards",
    "W2M3": "mechanics package 3: marked cards, VG trigger replay",
    "W2M4": "mechanics package 4: set-order ACT once per turn, Regiment Battle",
    "W2M5": "mechanics package 5: prison calls, LIVE",
    "W2M6": "mechanics package 6: keyword of the unit on a circle",
    "W2M7": "mechanics package 7: guardian effects switched off",
    "W2M9": "mechanics package 9: Divine Skill",
    "WinOp": "action: a fighter loses",
    "ZoneBackRow": "abilities active on back-row left / right RC",
    "AbilGuard": "ability text box fixes (missing / granted abilities)",
    "Capture": "frame capture bursts (screenshots)",
    "EgAlt": "Energy Generator alt printings tab and crest art",
    "FaIndex": "faster ability record search (index)",
    "Nations": "nation flags / emblems and nation page order",
    "PackCap": "booster pack count cap check",
    "PackCap2": "more booster packs (multi-table index)",
    "PackDetailCap": "bigger shop pack detail card list",
    "PackWide": "booster packs beyond 64 in shop and filters",
    "SpPrev": "previous-position offset switch for W2M14/18/19",
    "TextSlot": "ability text slot mapping",
    "TokAlt": "token alt art choice per deck (Tokens tab)",
    "UiArt": "mod rarity marks, nation flags 20/21, emblems",
    "UiBranding": "their mode sprites and strings (GTSF branding)",
    "YesNoText": "yes/no prompt text per ability (parallels use the base card's)",
}


def group_of(tag):
    for g, (_d, tags) in GROUPS.items():
        if any(tag == t or (t.endswith("*") and tag.startswith(t[:-1])) for t in tags):
            return g
    return "misc"


def main():
    # 2026-12-03: newest DLL = the FIX54 patch's (saved in changelog/; the installed one was still P22DB's)
    fix = sorted((OUT / "changelog").glob("FIX*_patch_*/dinput8_FIX*.dll"))
    dll = (fix[-1] if fix else SUPER / "dinput8.dll").read_bytes()
    runs = [(m.start(), m.group().decode("latin1")) for m in re.finditer(rb"[\x20-\x7e\t\r\n]{6,}", dll)]
    big, end = [], -1                         # Lua blocks run to their NUL; UTF-8 inside them splits the ASCII runs
    for o, s in runs:
        if len(s) > 1500 and o > end:
            end = dll.index(b"\0", o)
            big.append((o, dll[o:end].decode("utf-8", "replace")))
    small = [(o, s) for o, s in runs if len(s) <= 1500 and not any(b <= o < b + len(t.encode("utf-8")) for b, t in big)]
    ini = (SUPER / "VGDD2Mod.ini").read_text(encoding="utf-8", errors="replace").splitlines()

    if F.exists():
        shutil.rmtree(F)
    (F / "_dll").mkdir(parents=True)
    (F / "_dll" / "strings.txt").write_text("\n".join(f"{o:08x} {s!r}" for o, s in small), encoding="utf-8")

    # Lua CPU AI (and any other big text block) as files
    ai = F / "cpu_ai_lua"
    ai.mkdir()
    for o, s in big:
        (ai / (f"dll_{o:08x}" + (".lua" if re.match(r"\s*(do\b|local\b|--)", s) else "_aob_pattern.txt"))).write_text(s, encoding="utf-8")
    (ai / "README.md").write_text(
        "# Their CPU AI (Lua inside dinput8.dll)\n\n"
        "Text blocks cut from dinput8.dll at the file offsets in the names (offsets move with every DLL build): the biggest "
        ".lua = main AI (aigood*.lua rules + PM.* Premium wrappers), the small one = accel-circle helper / AF_DeckFix. It wraps the game's fight_ai functions and replaces "
        "chosen decisions (ride, call position, order, attack, guard, cost, target, lock, Music, gifts, G assist, mulligan).\n\n"
        "Missing piece: the per-deck prelude (`local A = {...}` card tags, AG_Sw switches) is written by a C analyser at run "
        "time and is NOT in these files; without it the AI cannot be run faithfully "
        "(notes/tools_ports/super_mod_comparison_20261113.md, 'Measuring their AI'). Switches: the AiGood* / AiPm* keys "
        "named in ../_dll/strings.txt. dll_*_aob_pattern.txt = a byte-search pattern (exe signature), not Lua.\n\nOurs: per-card Lua tables + trained patches (vgsim learn).\n", encoding="utf-8")

    # tags -> group folders
    by_tag = defaultdict(list)
    for o, s in small:
        m = re.match(r"\[([A-Za-z0-9_.-]+)\]", s)
        if m:
            by_tag[m.group(1)].append((o, s))
    rows = defaultdict(list)
    for tag in sorted(by_tag):
        g = group_of(tag)
        d = F / g
        d.mkdir(exist_ok=True)
        key = tag.split(".")[0]
        ini_lines = [ln for ln in ini if re.search(rf"\b{re.escape(key)}\w*\s*=|\b{re.escape(key)}\b", ln)]
        summary = re.sub(r"^\[[^\]]+\]\s*", "", max(by_tag[tag], key=lambda x: len(x[1]))[1])[:140]
        md = [f"# [{tag}] {LABELS.get(tag, 'unclear from the log strings')} (DD2 Super mod dinput8.dll)", "",
              f"Ours: {OURS.get(tag) or 'not checked (no note of it in ours)'}", ""]
        if ini_lines:
            md += ["## VGDD2Mod.ini", "", "```ini", *ini_lines, "```", ""]
        md += ["## DLL log strings (file offset, text) - how it works", "", "```",
               *(f"{o:08x} {s}" for o, s in by_tag[tag]), "```", ""]
        (d / f"{tag}.md").write_text("\n".join(md), encoding="utf-8")
        rows[g].append((tag, len(by_tag[tag]), OURS.get(tag, ""), summary))
    for g, items in rows.items():
        desc = GROUPS.get(g, ("",))[0]
        md = [f"# {g}", "", desc, "", "| tag | what it is | lines | ours | longest log line |", "| --- | --- | --- | --- | --- |"]
        md += [f"| [{t}]({t}.md) | {LABELS.get(t, '?')} | {n} | {o} | `{s.replace('|', '/')}` |" for t, n, o, s in items]
        (F / g / "README.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    # settings files, ReShade, replaced textures
    st = F / "settings_and_graphics"
    st.mkdir()
    for n in ("VGDD2Mod.ini", "VGDD2Mod_eg.ini", "VGDD2Mod_vp.ini", "ReShade.ini", "ReShadePreset.ini", "DearDays2_Clear.ini"):
        if (SUPER / n).exists():
            shutil.copy2(SUPER / n, st / n)
    shutil.copytree(SUPER / "texreplace", st / "texreplace")
    (st / "README.md").write_text(
        "# Settings and graphics\n\n- VGDD2Mod*.ini: every switch of their engine with its own comments (the main feature list).\n"
        "- ReShade (dxgi.dll) + texture_dump / texture_replace add-ons: texreplace/ holds the replaced textures, named by "
        "texture hash. The add-on DLLs and texdump/ (705 MB raw dumps) are not copied.\n"
        "- Ours: no ReShade; textures change through mod assets.lpkg.\n", encoding="utf-8")

    # exe diff (theirs vs our VGDD2.exe)
    ex = F / "exe_patches"
    ex.mkdir()
    a, b = (SUPER / "VGDD2.exe").read_bytes(), OUR_EXE.read_bytes()
    diffs, i = [], 0
    while i < min(len(a), len(b)):
        if a[i] != b[i]:
            j = i
            while j < min(len(a), len(b)) and (a[j] != b[j] or j - i < 16 and a[j:j + 4] != b[j:j + 4]):
                j += 1
            diffs.append((i, b[i:j].hex(" "), a[i:j].hex(" ")))
            i = j
        i += 1
    md = ["# Their VGDD2.exe vs ours (I:\\Dear Days 2 Modded\\VGDD2.exe)", "",
          f"Sizes: theirs {len(a)}, ours {len(b)}. {len(diffs)} changed ranges (file offsets; ours -> theirs). Either side may "
          "hold the patch (our loader patches too). Known: AutoPickPos at RVA 0x14013dfa5 (44 3B 08 -> 44 3B 18) is applied by "
          "their DLL at run time, so it is not here.", "", "| file offset | ours | theirs | theirs as text |", "| --- | --- | --- | --- |"]
    md += [f"| {o:08x} | `{x[:120]}` | `{y[:120]}` | {t if t.isprintable() else ''} |"
           for o, x, y in diffs[:500] for t in [bytes.fromhex(y.replace(' ', '')).decode('latin1')]]
    md += ["", "Text ranges = the online lobby version string (theirs 'dd2fan.NN' = the author's fan lobby; ours keeps the "
           "retail string and sets the lobby tag in our engine). Code ranges = call sites redirected (e8 call) into code "
           "caves in the int3 padding (cc ...): their exe-side hooks."]
    (ex / "README.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    # decks: split by format, and per set by the key G3 card
    sup = pickle.load(open(TOOLS / "vgsim/cache/carddb_super.pkl", "rb"))["cards"]
    lines = (SUPER / "VGDD2Mod_decks.tsv").read_text(encoding="utf-8").splitlines()
    head = [ln for ln in lines if ln.startswith("#")]
    dd = F / "decks"
    dd.mkdir()
    per_fmt, per_set = defaultdict(list), defaultdict(list)
    for ln in lines:
        if ln.startswith("#") or not ln.strip():
            continue
        c = ln.split("\t")
        per_fmt[{"1": "standard", "2": "vintage"}.get(c[1], "other")].append(ln)
        key = sup.get(int(c[5])) if c[5].isdigit() else None
        if key:
            per_set[key.code.split("/")[0].upper()].append(ln)
    for k, v in per_fmt.items():
        (dd / f"{k}.tsv").write_text("\n".join(head + v) + "\n", encoding="utf-8")
    (dd / "README.md").write_text(
        "# Their deck lists (VGDD2Mod_decks.tsv)\n\n" + "\n".join(f"- {k}.tsv: {len(v)} decks" for k, v in per_fmt.items()) +
        "\n\nCard ids are THEIR ids. Also in each set folder as decks.tsv (decks whose key G3 is from that set). Used by their "
        "CPU / Yuki random decks; ours: vgsim.super_decks maps them to our ids (data/super_decks.json).\n\nHeader:\n\n```\n" +
        "\n".join(head) + "\n```\n", encoding="utf-8")

    # per set: decks.tsv + their DLL lines naming the set
    for d in (OUT / "sets").glob("*/*"):
        sc = d.name.split(" ")[0]                # "<CODE> - <product name>"
        if per_set.get(sc):
            (d / "decks.tsv").write_text("\n".join(head + per_set[sc]) + "\n", encoding="utf-8")
        named = sc[:-3] if " - promo printings of " in d.name else sc   # BT16-PR: the DLL names BT16
        hits = [(o, s) for o, s in small if re.search(rf"(?<![A-Z-]){re.escape(named)}(?![0-9])", s)]
        how = d / "how.md"
        txt = how.read_text(encoding="utf-8").split("\n## Their engine code for this set")[0].rstrip("\n") + "\n"
        txt += f"\n## Their engine code for this set\n\nDecks with a key card from this set: {len(per_set.get(sc, []))} (decks.tsv).\n"
        if hits:
            txt += "\nDLL strings naming the set (file offset, text; the tag says which feature file in features/ has the rest):\n\n```\n"
            txt += "\n".join(f"{o:08x} {s[:300]}" for o, s in hits[:60]) + "\n```\n"
        how.write_text(txt, encoding="utf-8")

    idx = ["# Super mod features", "",
           "From its dinput8.dll log strings (grouped by [Tag]), VGDD2Mod.ini, exe, decks and Lua AI. 'Ours' = checked against our notes (ours / partly / no); "
           "empty = not checked (most likely we lack it). Full comparison: Modding Stuff/notes/tools_ports/super_mod_comparison_20261113.md.", ""]
    for g in [*GROUPS, "cpu_ai_lua", "decks", "exe_patches", "settings_and_graphics"]:
        if (F / g).exists():
            desc = GROUPS[g][0] if g in GROUPS else (F / g / "README.md").read_text(encoding="utf-8").splitlines()[0].lstrip("# ")
            idx.append(f"- [{g}]({g}/README.md): {desc} ({len(rows.get(g, []))} tags)" if g in GROUPS else f"- [{g}]({g}/README.md): {desc}")
    idx += ["", "_dll/strings.txt: every string of the DLL (offset + text)."]
    (F / "INDEX.md").write_text("\n".join(idx) + "\n", encoding="utf-8")
    print(len(by_tag), "tags", len(big), "lua blocks", len(diffs), "exe diffs", sum(map(len, per_fmt.values())), "decks")


if __name__ == "__main__":
    main()
