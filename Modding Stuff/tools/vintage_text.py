"""DingDongDB vintage card text (EN "txt" / JP "txtJa") -> the game's card-text markup (abilities.markup input).

Calibrated against the game's own vintage texts (calibrate_vintage_text.py: BT09 from DingDongDB vs card_text).
One returned string per ability paragraph (the game keeps one ability per text column).

EN examples:  [ACT](VC)[Limit-Break 4](This ability ...):[Counter-Blast 2]-card with "X" in its card name] Retire ...
          ->  {ACT}{{VC}}{LB:4}(This ability ...):[{CB:2}-card with "X" in its card name] Retire ...
JP examples:  【起】【(V)】【リミットブレイク】(4)（...）：[【カウンターブラスト】(2)]...このユニットのパワー＋10000。
          ->  {ACT}【{VC}】{LB:4}（...）：[{CB:2}]...このユニットの{POWER}10000。
"""
import re

COUNTED_EN = {"Counter-Blast": "CB", "Soul-Blast": "SB", "Counter-Charge": "CC", "Soul-Charge": "SC"}
PLUS_EN = {"Power": "POWER", "Critical": "CRIT", "Shield": "SHIELD"}
ICON_EN = {"Stand": "{STAND}", "Rest": "{REST}", "Boost": "{i:38}", "Intercept": "{i:37}"}
CIRCLE = {"VC": "{VC}", "RC": "{RC}", "GC": "{GC}"}
MINUS = ""   # the game's minus sign after the power icon: {i:11} (icon without the plus) + U+E071

COUNTED_JP = {"カウンターブラスト": "CB", "ソウルブラスト": "SB", "カウンターチャージ": "CC", "ソウルチャージ": "SC"}
HEAD_JP = {"起": "{ACT}", "自": "{AUTO}", "永": "{CONT}"}
CIRCLE_JP = {"V": "{VC}", "R": "{RC}", "G": "{GC}"}

COST_EN = "(Counter-Blast|Soul-Blast|Counter-Charge|Soul-Charge)"


def _circles(s: str) -> str:
    """(VC/RC) -> {VC}/{RC} (inside a header), (RC) -> {RC} anywhere."""
    return re.sub(r"\((VC|RC|GC)(?:/(VC|RC|GC))?\)",
                  lambda m: CIRCLE[m.group(1)] + ("/" + CIRCLE[m.group(2)] if m.group(2) else ""), s)


def _box(m: re.Match) -> str:
    """The cost box right after the header colon; DingDongDB merges its '[' into the first cost tag:
    '):[Counter-Blast 2] Text' -> '):[{CB:2}] Text'; '[Counter-Blast 2]-card ...]' and '[Counter-Blast 1 & ...]'
    stay open to their own ']'."""
    lead, name, count, closer, nxt = m.groups()
    tag = "{" + COUNTED_EN[name] + ":" + count + "}"
    if closer == "]" and nxt == " " and m.string[m.end():].startswith("& "):   # DDB "[Counter-Blast 2]，Choose ...]"
        return lead + ":[" + tag + " "
    if closer == "]":
        return lead + ":[" + tag + ("" if nxt == "-" else "]") + nxt
    return lead + ":[" + tag + closer + nxt


def cost_icons(p: str) -> str:
    """Counted costs DingDongDB left without their own brackets, inside a cost box: '[Counter-Blast 1-card with "X" ...]',
    '[{CB:1} & Soul-Blast 1]', '[Counter-Blast 1,Soul-Blast 1]' -> {CB:1} / {SB:1} icons (written out, the game shows plain
    words: user 2026-11-11, FC02 Brutus). vgsim textcheck rule "cost icon" flags any left."""
    def box(m):
        b = re.sub(COST_EN + r" (\d+)", lambda k: "{" + COUNTED_EN[k.group(1)] + ":" + k.group(2) + "}", m.group(0))
        return re.sub(r"\}\s*,\s*\{", "} & {", b)
    return re.sub(r"\[[^\[\]]*\]", box, p)


def en(text: str | None) -> list[str]:
    if not text:
        return []
    out = []
    text = re.sub(r"\[ +", "[", text)                              # DDB slip "[ Counter-Blast 1]" (TD11/002)
    for p in text.replace("［", "[").replace("］", "]").replace("，", " & ").split("\n"):
        p = p.strip()
        if not p:
            continue
        # ability headers anywhere (also inside quoted granted abilities): [CONT](VC/RC): -> {CONT}{{VC}/{RC}}:
        p = re.sub(r"\[(ACT|AUTO|CONT)\](\((?:VC|RC|GC)(?:/(?:VC|RC|GC))?\))?",
                   lambda m: "{" + m.group(1) + "}" + ("{" + _circles(m.group(2)) + "}" if m.group(2) else ""), p)
        # G texts' "[1/turn]" is the game's icon; converted before the cost box so its "}:[" lead matches (2026-11-18)
        p = re.sub(r"\[1/turn\]", "{1/TURN}", p, flags=re.I)
        # header zones that are words: "{ACT}Damage Zone:" -> "{ACT}{Damage Zone}:" (as BT09/076)
        p = re.sub(r"^(\{(?:ACT|AUTO|CONT)\})(Damage Zone|Drop Zone|Soul|Hand|Drop)(?=[:\[])", r"\1{\2}", p)
        p = re.sub(r"\[Limit-Break (\d+)\]", r"{LB:\1}", p)
        p = re.sub(r"(\)|\}):\[" + COST_EN + r" (\d+)(\]| &)(.)", _box, p, count=1)
        p = re.sub(r"\[" + COST_EN + r" (\d+)\]", lambda m: "{" + COUNTED_EN[m.group(1)] + ":" + m.group(2) + "}", p)
        p = re.sub(r"\[(Power|Critical|Shield)\] ?\+(\d+)", lambda m: "{" + PLUS_EN[m.group(1)] + "}" + m.group(2), p)
        p = re.sub(r"\[Power\] ?-(\d+)", lambda m: "{i:11}" + MINUS + m.group(1), p)
        p = re.sub(r"\[Heal\] ?", "{i:4}", p)                       # '"[Heal] HEAL"' -> '"{i:4}HEAL"'
        p = re.sub(r"\[(Stand|Rest|Boost|Intercept)\]", lambda m: ICON_EN[m.group(1)], p)
        p = re.sub(r"\[(Stand|Rest) (?=<)", lambda m: ICON_EN[m.group(1)] + " ", p)   # DDB slip "[Rest <Aqua Force>"
        p = re.sub(r"(?<!<)<([^<>]+)>(?!>)", r"<<\1>>", p)        # clan names: <Kagero> -> <<Kagero>>
        p = cost_icons(_circles(p))
        out.append(p)
    return out


def jp(text: str | None) -> list[str]:
    if not text:
        return []
    out = []
    text = re.sub(r"。(?=【(?:起|自|永)】)", "。\n", text)        # DDB slip: two abilities on one line (BT11/034)
    for p in text.split("\n"):
        p = p.strip()
        if not p:
            continue
        p = re.sub(r"【(起|自|永)】", lambda m: HEAD_JP[m.group(1)], p).replace("【ターン1回】", "{1/TURN}")
        p = re.sub(r"\((V|R|G)\)", lambda m: CIRCLE_JP[m.group(1)], p)
        p = re.sub(r"【リミットブレイク】\((\d+)\)", r"{LB:\1}", p)
        p = re.sub(r"【(カウンターブラスト|ソウルブラスト|カウンターチャージ|ソウルチャージ)】\((\d+)\)",
                   lambda m: "{" + COUNTED_JP[m.group(1)] + ":" + m.group(2) + "}", p)
        p = re.sub(r"パワー＋(\d+)", r"{POWER}\1", p)
        p = re.sub(r"パワー－(\d+)", lambda m: "{i:11}" + MINUS + m.group(1), p)
        p = re.sub(r"クリティカル＋(\d+)", r"{CRIT}\1", p)
        p = re.sub(r"シールド＋(\d+)", r"{SHIELD}\1", p)
        p = p.replace("【スタンド】", "{STAND}").replace("【レスト】", "{REST}")
        p = p.replace("【ブースト】", "{i:38}（ブースト）").replace("【インターセプト】", "{i:37}（インターセプト）")
        p = p.replace("【治】", "{i:4}")
        if p.startswith("（{i:4}") and p.endswith("）"):              # the game's heal reminder uses ASCII ( )
            p = "(" + p[1:-1] + ")"
        elif p.startswith("（") and out:                             # a reminder on its own line (Lock): it belongs
            out[-1] += p                                              # to the ability before, as in the EN text
            continue
        out.append(p)
    return out


if __name__ == "__main__":   # self-check: python -E -X utf8 vintage_text.py
    assert en("[ACT](VC)[1/Turn]:[Counter-Blast 1] Draw.") == ["{ACT}{{VC}}{1/TURN}:[{CB:1}] Draw."]
    assert jp("【起】【(V)】【ターン1回】：[【カウンターブラスト】(1)]引く。") == ["{ACT}【{VC}】{1/TURN}：[{CB:1}]引く。"]
    print("ok")
