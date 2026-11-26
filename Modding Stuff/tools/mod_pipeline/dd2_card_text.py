"""Encode official Cardfight!! Vanguard ability text for Dear Days 2.

Official English card data uses readable markers such as ``[AUTO]``, ``(RC)``,
``[Counter-Blast 1]`` and ``[Power]+5000``.  Dear Days 2 does not interpret
those strings directly.  Its card-detail renderer expects compact control-code
pairs and explicit U+E001 soft-wrap markers.

This module only normalizes display text.  It does not implement card effects.
Unknown semantic markers (for example ``[Happy Toys]``) remain readable text so
new keywords can be supplied by a later renderer/runtime extension.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata


# Dear Days 2 text-control introducer and explicit soft line break.
CONTROL = "\ue06e"
SOFT_BREAK = "\ue001"

# Numeric decoration/count introducers.
PLUS = "\ue070"
MINUS = "\ue071"
COUNTER_COUNT = "\ue079"
SOUL_COUNT = "\ue07a"
SOUL_CHARGE_COUNT = "\ue07b"
ENERGY_COUNT = "\ue07d"

# Transient separator. Never emitted.
_HARD_BREAK = "\uf8ff"


def _glyph(code: int) -> str:
    return CONTROL + chr(code)


AUTO = _glyph(0x01)
CONT = _glyph(0x02)
ACT = _glyph(0x03)
HEAL = _glyph(0x04)
VC = _glyph(0x05)
RC = _glyph(0x06)
GC = _glyph(0x07)
COUNTER_BLAST = _glyph(0x08)
SOUL_BLAST = _glyph(0x09)
COST = _glyph(0x0A)
POWER = _glyph(0x0B)
CRITICAL = _glyph(0x0C)
SOUL_CHARGE = _glyph(0x0D)
REST = _glyph(0x0F)
ONCE_PER_TURN = _glyph(0x10)
STAND = _glyph(0x11)
COUNTER_CHARGE = _glyph(0x12)
SHIELD = _glyph(0x13)
OVER = _glyph(0x18)
STRIDE = _glyph(0x1E)
ENERGY_BLAST = _glyph(0x20)
ENERGY_CHARGE = _glyph(0x21)


_TIMING = {"AUTO": AUTO, "CONT": CONT, "ACT": ACT}
_ZONE = {"VC": VC, "RC": RC, "GC": GC}

_HEADER_RE = re.compile(
    r"\[(AUTO|CONT|ACT)\]"
    r"(?P<qualifier>[^:\r\n\"]{0,40}?)"
    r"(?P<once>\[1/Turn\])?:",
    re.IGNORECASE,
)

_COUNTED_MECHANICS: tuple[tuple[re.Pattern[str], str, str], ...] = (
    (re.compile(r"\[Counter-Blast\s+(\d+)\]", re.I), COUNTER_BLAST, COUNTER_COUNT),
    (re.compile(r"\[Counter-Charge\s+(\d+)\]", re.I), COUNTER_CHARGE, COUNTER_COUNT),
    (re.compile(r"\[Soul-Blast\s+(\d+)\]", re.I), SOUL_BLAST, SOUL_COUNT),
    (re.compile(r"\[Soul-Charge\s+(\d+)\]", re.I), SOUL_CHARGE, SOUL_CHARGE_COUNT),
    (re.compile(r"\[Energy-Blast\s+(\d+)\]", re.I), ENERGY_BLAST, ENERGY_COUNT),
    (re.compile(r"\[Energy-Charge\s+(\d+)\]", re.I), ENERGY_CHARGE, ENERGY_COUNT),
)

_SIMPLE_MECHANICS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\[Counter-Blast\]", re.I), COUNTER_BLAST),
    (re.compile(r"\[Counter-Charge\]", re.I), COUNTER_CHARGE),
    (re.compile(r"\[Soul-Blast\]", re.I), SOUL_BLAST),
    (re.compile(r"\[Soul-Charge\]", re.I), SOUL_CHARGE),
    (re.compile(r"\[Energy-Blast\]", re.I), ENERGY_BLAST),
    (re.compile(r"\[Energy-Charge\]", re.I), ENERGY_CHARGE),
    (re.compile(r"\[1/Turn\]", re.I), ONCE_PER_TURN),
    (re.compile(r"\[Stand\]", re.I), STAND),
    (re.compile(r"\[Rest\]", re.I), REST),
    (re.compile(r"\[Stride\]", re.I), STRIDE),
    (re.compile(r"\[Heal\]", re.I), HEAL),
    (re.compile(r"\[Over\]", re.I), OVER),
)


def _protect_explicit_breaks(text: str) -> str:
    """Protect source newlines without touching CONTROL+U+000A (COST)."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    output: list[str] = []
    for char in text:
        if char == SOFT_BREAK:
            output.append(_HARD_BREAK)
        elif char == "\n" and (not output or output[-1] != CONTROL):
            output.append(_HARD_BREAK)
        else:
            output.append(char)
    return "".join(output)


def _find_cost_end(text: str, start: int) -> int:
    """Find punctuation ending official ``[COST][...]`` pseudo-markup.

    Official data is not balanced markup.  Atomic icon brackets may close
    before a compound cost continues, while descriptive compound costs often
    have one extra closing bracket.  Punctuation outside quotes and bracketed
    descriptions is therefore the reliable boundary.
    """
    depth = 0
    quoted = False
    escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if escaped:
            escaped = False
            continue
        if char == "\\" and quoted:
            escaped = True
            continue
        if char == '"':
            quoted = not quoted
            continue
        if quoted:
            continue
        if char == "[":
            depth += 1
        elif char == "]":
            depth = max(0, depth - 1)
        elif char in ",!;" and depth == 0:
            return index
        elif char == _HARD_BREAK and depth == 0:
            return index
    return len(text)


def _replace_counted_mechanics(text: str) -> str:
    for pattern, glyph, count_prefix in _COUNTED_MECHANICS:
        text = pattern.sub(lambda match: glyph + count_prefix + chr(int(match.group(1))), text)
    return text


def _replace_simple_mechanics(text: str) -> str:
    text = _replace_counted_mechanics(text)
    for pattern, replacement in _SIMPLE_MECHANICS:
        text = pattern.sub(lambda _match, value=replacement: value, text)
    return text


def _encode_costs(text: str) -> str:
    marker = "[COST]"
    output: list[str] = []
    cursor = 0
    while True:
        found = text.upper().find(marker, cursor)
        if found < 0:
            output.append(text[cursor:])
            break
        output.append(text[cursor:found])
        cost_start = found + len(marker)
        cost_end = _find_cost_end(text, cost_start)
        raw_cost = text[cost_start:cost_end].strip()
        if not raw_cost:
            output.append(COST)
            cursor = cost_end
            continue

        # Convert atomic mechanics first, then remove only official syntax's
        # outermost pseudo-brackets. Unknown semantics inside remain intact.
        content = _replace_simple_mechanics(raw_cost).strip()
        if content.startswith("["):
            content = content[1:]
        if content.endswith("]"):
            content = content[:-1]
        output.append(COST + "[" + content.strip() + "]")
        cursor = cost_end
    return "".join(output)


def _encode_qualifier(qualifier: str) -> str:
    value = qualifier.strip()
    if not value:
        return ""
    for name, glyph in _ZONE.items():
        value = re.sub(rf"\({name}\)", glyph, value, flags=re.I)
    value = re.sub(r"\((Soul|Drop)\)", lambda match: match.group(1).title(), value, flags=re.I)
    return "{" + value + "}"


def _encode_headers(text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        timing = _TIMING[match.group(1).upper()]
        qualifier = _encode_qualifier(match.group("qualifier"))
        once = ONCE_PER_TURN if match.group("once") else ""
        return timing + qualifier + once + ":"

    return _HEADER_RE.sub(replace, text)


def _encode_mechanics(text: str) -> str:
    text = _replace_simple_mechanics(text)

    # Timing words that are mentions rather than ability headers.
    for name, glyph in _TIMING.items():
        text = re.sub(rf"\[{name}\]", glyph, text, flags=re.I)

    # Fixed stat values use a separating space in retail strings. Modifiers do
    # not: POWER+5000 is POWER + U+E070 + "5000".
    for name, glyph in (("Power", POWER), ("Shield", SHIELD), ("Critical", CRITICAL)):
        text = re.sub(rf"\[{name}\](?=\d)", glyph + " ", text, flags=re.I)
        text = re.sub(rf"\[{name}\]", glyph, text, flags=re.I)

    for name, glyph in _ZONE.items():
        text = re.sub(rf"\({name}\)", glyph, text, flags=re.I)

    # Official text spells stat and drive deltas with ASCII signs. Retail uses
    # U+E070/U+E071 so the renderer selects its compact sign glyphs.
    text = re.sub(r"\+(\d+)", lambda match: PLUS + match.group(1), text)
    text = re.sub(r"(?<![\w])-(\d+)", lambda match: MINUS + match.group(1), text)
    return text.replace("・", "･")


@dataclass(frozen=True)
class _Atom:
    text: str
    width: int


def _atom_width(char: str) -> int:
    if ord(char) < 32:
        return 0
    return 2 if unicodedata.east_asian_width(char) in ("W", "F") else 1


def _atoms(text: str) -> list[_Atom]:
    result: list[_Atom] = []
    index = 0
    while index < len(text):
        char = text[index]
        if char == CONTROL and index + 1 < len(text):
            result.append(_Atom(text[index : index + 2], 2))
            index += 2
            continue
        if char in (COUNTER_COUNT, SOUL_COUNT, SOUL_CHARGE_COUNT, ENERGY_COUNT) and index + 1 < len(text):
            result.append(_Atom(text[index : index + 2], 1))
            index += 2
            continue
        result.append(_Atom(char, _atom_width(char)))
        index += 1
    return result


def _trim_plain_spaces(text: str) -> str:
    """Trim only standalone source spaces, never low bytes of control pairs."""
    atoms = _atoms(text)
    first = 0
    last = len(atoms)
    while first < last and atoms[first].text in (" ", "\t"):
        first += 1
    while last > first and atoms[last - 1].text in (" ", "\t"):
        last -= 1
    return "".join(atom.text for atom in atoms[first:last])


def _collapse_plain_spaces(text: str) -> str:
    """Collapse standalone spaces while preserving encoded whitespace bytes."""
    output: list[str] = []
    pending_space = False
    for atom in _atoms(text):
        if atom.text in (" ", "\t"):
            pending_space = True
            continue
        if pending_space and output:
            output.append(" ")
        output.append(atom.text)
        pending_space = False
    return "".join(output)


def display_width(text: str) -> int:
    """Return conservative renderer-cell width without splitting controls."""
    return sum(atom.width for atom in _atoms(text))


def _split_long_word(word: list[_Atom], hard_limit: int) -> list[list[_Atom]]:
    pieces: list[list[_Atom]] = []
    current: list[_Atom] = []
    width = 0
    for atom in word:
        if current and width + atom.width > hard_limit:
            pieces.append(current)
            current = []
            width = 0
        current.append(atom)
        width += atom.width
    if current:
        pieces.append(current)
    return pieces


def _paragraph_words(text: str, hard_limit: int) -> list[list[_Atom]]:
    """Split words while keeping short ``[semantic markers]`` indivisible."""
    atoms = _atoms(_trim_plain_spaces(text))
    words: list[list[_Atom]] = []
    current: list[_Atom] = []
    index = 0
    while index < len(atoms):
        atom = atoms[index]
        if atom.text == "[":
            end = index + 1
            while end < len(atoms) and atoms[end].text != "]":
                end += 1
            if end < len(atoms):
                group = atoms[index : end + 1]
                group_width = sum(item.width for item in group)
                current_width = sum(item.width for item in current)
                if current_width + group_width <= hard_limit:
                    current.extend(group)
                    index = end + 1
                    continue
        if atom.text in (" ", "\t"):
            if current:
                words.append(current)
                current = []
        else:
            current.append(atom)
        index += 1
    if current:
        words.append(current)
    return words


def _wrap_paragraph(text: str, target_width: int, hard_limit: int) -> str:
    words = _paragraph_words(text, hard_limit)
    if not words:
        return ""

    expanded: list[list[_Atom]] = []
    for word in words:
        expanded.extend(_split_long_word(word, hard_limit))

    lines: list[str] = []
    line: list[str] = []
    line_width = 0
    for word in expanded:
        word_text = "".join(atom.text for atom in word)
        word_width = sum(atom.width for atom in word)
        projected = line_width + (1 if line else 0) + word_width
        may_use_slack = line_width < (target_width * 3 // 4) and projected <= hard_limit
        if line and projected > target_width and not may_use_slack:
            lines.append(" ".join(line))
            line = [word_text]
            line_width = word_width
        else:
            line.append(word_text)
            line_width = projected
    if line:
        lines.append(" ".join(line))
    # Retail keeps normal inter-word space before a soft-wrap control.
    return (" " + SOFT_BREAK).join(lines)


def wrap_encoded_text(text: str, *, target_width: int = 56, hard_limit: int = 64) -> str:
    """Insert token-safe U+E001 wraps near retail's 56-cell line length."""
    if target_width <= 0 or hard_limit < target_width:
        raise ValueError("require 0 < target_width <= hard_limit")
    paragraphs = text.split(_HARD_BREAK)
    return SOFT_BREAK.join(
        _wrap_paragraph(paragraph, target_width, hard_limit) for paragraph in paragraphs
    )


def encoded_line_widths(text: str) -> list[int]:
    """Widths of encoded lines, ignoring retail's trailing pre-wrap space."""
    return [display_width(_trim_plain_spaces(line)) for line in text.split(SOFT_BREAK)]


def normalize_ability_text(
    text: str, *, target_width: int = 56, hard_limit: int = 64
) -> str:
    """Convert official English ability markup to Dear Days 2 display text."""
    value = _protect_explicit_breaks(str(text))
    # U+0009/U+0020 are also low bytes of SOUL_BLAST/ENERGY_BLAST glyphs.
    # Token-aware collapse keeps already-encoded input safe too.
    value = _collapse_plain_spaces(value)
    value = _encode_costs(value)
    value = _encode_headers(value)
    value = _encode_mechanics(value)
    return wrap_encoded_text(value, target_width=target_width, hard_limit=hard_limit)


# Friendly alias for callers that describe this operation as encoding.
encode_ability_text = normalize_ability_text
