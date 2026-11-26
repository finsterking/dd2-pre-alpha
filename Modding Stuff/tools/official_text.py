"""Official EN card text (en.cf-vanguard.com detail pages) -> the donor modtool's card-text markup
({AUTO}{{VC}}{1/TURN}:{COST}[{CB:1}], {POWER}5000, ...), as the spec "text" fields use it.

Replaces the original author's ddbtext.en_markup (not handed over). Calibrated on DZ-BT10: the official text
of each card vs the donor's hand-checked spec text, 195/197 paragraphs identical (calibrate() reports the
paragraphs that differ; the two left are donor slips where the game's own texts use the icon: DZ-BT10/025
"[Counter-Charge]" (game {i:18}, DZ-BT04/041) and DZ-BT10/038 "original [AUTO]" (game {ACT}, DZ-BT05/053)). Rules:
- ability header anywhere (start, after a bullet, inside quotes, after a badge "X - "): [AUTO](VC)[1/Turn]: ->
  {AUTO}{{VC}}{1/TURN}: ; zones of a header are one brace group: (RC)/(GC)/Soul and (VC/RC) -> {{RC}/{GC}/Soul},
  (Drop) -> {Drop}, Back Row (RC) -> {Back Row {RC}}, Front Row (RC) -> {Front Row {RC}}
- header extras: [Generation Break N] -> {GB:N} (game form E06E 10 E07C N, DZ-BT06/005; markup key added to the
  donor abilities.COUNTED); anything else before the colon ([Arma Arms], Ritual 5) is kept as written
- badge prefixes lose their spaces: "Friend - [CONT]" -> "Friend-{CONT}" (not "Overcharge - "), "[Divine Skill] - " -> "{i:34}-"
- keyword icons (game / donor texts): [Heal] {i:4}, [Over] {i:24}, [Stride] {i:30}, [Regalis Piece] {i:31},
  [Divine Skill] {i:34}, [Malwyrm] {i:40}, [D-Legion] {i:50} (+ a space before a quoted name), bare cost words
  [Counter-Blast] {i:8}, [Soul-Blast] {i:9}, [Soul-Charge] {i:13}, [Counter-Charge] {i:18}, [Energy-Blast] {i:32},
  [Energy-Charge] {i:33}
- cost box keeps its brackets: [COST][Counter-Blast 1 & ...] -> {COST}[{CB:1} & ...]; official slips (box closed
  after its first part) are merged back into one box
- [Power]+N -> {POWER}N ; a bare [Power]/[Critical]/[Shield] -> {i:11}/{i:12}/{i:19} ; other +N -> U+E070 N
Kept as written (no game icon known): [Happy Toys], [Mate Unit], [Arma Arms], [Glitter], [Mental Pollution].
"""
import re

PLUS_GLYPH = chr(0xE070)
OPEN, CLOSE = chr(0), chr(1)                          # protected cost-box brackets while converting
TIMING = {"AUTO": "{AUTO}", "ACT": "{ACT}", "CONT": "{CONT}"}
COUNTED = {"Counter-Blast": "CB", "Soul-Blast": "SB", "Counter-Charge": "CC", "Soul-Charge": "SC",
           "Energy-Blast": "EB", "Energy-Charge": "EC"}
PLUS = {"Power": "POWER", "Critical": "CRIT", "Shield": "SHIELD"}
BARE = {"Power": "{i:11}", "Critical": "{i:12}", "Shield": "{i:19}"}
ICONS = {"Heal": 4, "Over": 24, "Stride": 30, "Regalis Piece": 31, "Divine Skill": 34, "Malwyrm": 40, "D-Legion": 50,
         "Counter-Blast": 8, "Soul-Blast": 9, "Soul-Charge": 13, "Counter-Charge": 18, "Energy-Blast": 32,
         "Energy-Charge": 33}
KEEP_SPACED = {"Overcharge"}                          # badge words the game prints as "X - [AUTO]"
SIMPLE = {"[Stand]": "{STAND}", "[Rest]": "{REST}", "[1/Turn]": "{1/TURN}"}

_ZONE_TOKEN = r"(?:(?:Back|Front) Row \((?:RC|VC)\)|\((?:VC|RC|GC)(?:/(?:VC|RC|GC))*\)|\(?[A-Z][a-z]+(?: [A-Z][a-z]+)*\)?)"
_HEADER = re.compile(r"\[(AUTO|ACT|CONT)\]((?:" + _ZONE_TOKEN + r"(?:/" + _ZONE_TOKEN + r")*)?)((?:\[1/Turn\])?)"
                     r"((?:\[[A-Za-z][A-Za-z0-9 ]*\]|Ritual \d+(?: \([^)]*\))?)*):")


def _zone(token: str) -> str:
    m = re.fullmatch(r"(Back|Front) Row \((RC|VC)\)", token)
    if m:
        return m.group(1) + " Row {" + m.group(2) + "}"
    m = re.fullmatch(r"\(((?:VC|RC|GC)(?:/(?:VC|RC|GC))*)\)", token)
    if m:
        return "/".join("{" + z + "}" for z in m.group(1).split("/"))
    return token.strip("()")


def _header(m: re.Match) -> str:
    zones = m.group(2)
    out = TIMING[m.group(1)]
    if zones:
        out += "{" + "/".join(_zone(t) for t in re.findall(_ZONE_TOKEN, zones)) + "}"
    if m.group(3):
        out += "{1/TURN}"
    extra = re.sub(r"\[Generation Break (\d+)\]", r"{GB:\1}", m.group(4) or "")
    return out + extra + ":"


def paragraph(p: str) -> str:
    p = p.strip()
    for name, n in ICONS.items():                        # "[Divine Skill] - " -> "{i:34}-"
        p = re.sub(r"\[" + re.escape(name) + r"\]\s+-\s+", "{i:%d}-" % n, p)
    p = re.sub(r"\b(\w+)\s+-\s+(?=\[(?:AUTO|ACT|CONT)\])",   # "Friend - [CONT]" -> "Friend-[CONT]"
               lambda m: m.group(0) if m.group(1) in KEEP_SPACED else m.group(1) + "-", p)
    p = _HEADER.sub(_header, p)
    # the cost box keeps its brackets (protected while the bracketed counts inside it lose theirs)
    p = re.sub(r"\[COST\]\[((?:[^\[\]]|\[[^\]]*\])*)\]", lambda m: "{COST}" + OPEN + m.group(1) + CLOSE, p)
    for name, tag in COUNTED.items():                    # [Soul-Charge 1] and, inside cost boxes, Counter-Blast 1
        p = re.sub(r"\[" + name + r" (\d+)\]", lambda m, t=tag: "{%s:%s}" % (t, m.group(1)), p)
        p = re.sub(name + r" (\d+)", lambda m, t=tag: "{%s:%s}" % (t, m.group(1)), p)
    p = p.replace("[COST][", "{COST}[").replace("[COST]", "{COST}")
    for name, tag in PLUS.items():
        p = re.sub(r"\[" + name + r"\]\+", "{" + tag + "}", p)
        p = re.sub(r"\[" + name + r"\]-", "{" + tag + "}-", p)
        p = p.replace("[" + name + "]", BARE[name])
    p = re.sub(r"\[D-Legion\]\s*\"", '{i:50} "', p)
    for name, n in ICONS.items():
        p = p.replace("[" + name + "]", "{i:%d}" % n)
    for k, v in SIMPLE.items():
        p = p.replace(k, v)
    for k, v in TIMING.items():                          # "original [ACT] ability" (game: DZ-BT05/053)
        p = p.replace("[" + k + "]", v)
    p = re.sub(r"\((VC|RC|GC)\)", r"{\1}", p)
    p = re.sub(r"(?<![\w}])\+(\d)", PLUS_GLYPH + r"\1", p)
    p = p.replace("・", "･").replace(OPEN, "[").replace(CLOSE, "]")
    # official slips: a cost box closed after its first part ("[COST][Energy-Blast 2] & bind this card]",
    # "[COST][Counter-Blast 1] or [Soul-Blast 2]") -> one box
    p = re.sub(r"\{COST\}\[([^\]]*)\]( & [^\[\]]*)\]", r"{COST}[\1\2]", p)
    p = re.sub(r"\{COST\}\[([^\]]*)\]((?: or \{[A-Z]+:\d+\})+)", r"{COST}[\1\2]", p)
    return p


def en_markup(text: str) -> str:
    """the whole effect field (paragraphs separated by newlines) -> markup paragraphs joined with \\n"""
    return "\n".join(paragraph(p) for p in (text or "").split("\n") if p.strip())


def calibrate(official_en: dict, specs: dict) -> list[tuple[str, str, str]]:
    """official_en: {'DZ-BT10/001EN': {...effect...}}, specs: {'DZ-BT10/001': [ability texts]} ->
    [(code, ours, theirs)] for each paragraph that differs"""
    diffs = []
    for number, card in official_en.items():
        code = re.sub(r"EN$", "", number)
        theirs = [t for t in specs.get(code, []) if t]
        if not theirs:
            continue
        ours = en_markup(card.get("effect") or "").split("\n")
        theirs_paras = "\n".join(theirs).split("\n")
        for a, b in zip(ours, theirs_paras):
            if a != b:
                diffs.append((code, a, b))
        if len(ours) != len(theirs_paras):
            diffs.append((code, f"<{len(ours)} paragraphs>", f"<{len(theirs_paras)} paragraphs>"))
    return diffs
