"""vgdd2_ai_cards.txt next to VGDD2.exe: the card knowledge of the author's fan CPU AI (engine aibridge.c Fan.Card, donor
DZ-LBT02.2.1) for the cards THIS install plays. The author's aicards.py reads only the game archive; on the I: install the
ModLoader never changes the archive, so the file is built here from the archive + what the loader serves
(modloader/cache/runtime: card_registry.bin, the donor's retail additions / replacements, the mods' ability_rows.bin).
Lines come from the author's own aicards / aitext / abilities / modtool (Modding Stuff/authors_repo/VGDD2-Fan-Mod): they go
first on sys.path (ours of the same names differ).

python -E -X utf8 make_ai_cards.py [--check]       (--check: also compare the retail cards with the author's build_text)
"""
import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
RUNTIME = GAME / "Modding Stuff" / "source" / "loader_cache_frozen" / "runtime"
UPSTREAM = HERE.parents[1] / "authors_repo" / "VGDD2-Fan-Mod"
ROW = 7144
sys.path = [str(UPSTREAM)] + [p for p in sys.path if Path(p or ".").resolve() != HERE]
import abilities  # noqa: E402
import aicards  # noqa: E402
import aitext  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402
from lpkg import Archive  # noqa: E402

modtool.APP_DIR = str(GAME / "app")             # never the default (a folder next to the clone) or the Steam copy


def loader_masters():
    """{card id: 172-byte master row} the ModLoader adds (card_registry.bin, layout as vgsim/carddb.py reads it)."""
    b = (RUNTIME / "card_registry.bin").read_bytes()
    _ver, count, stride, ntexts = struct.unpack_from("<4I", b, 4)
    out, cur = {}, 52
    for _ in range(count):
        r = b[cur:cur + stride]
        out[struct.unpack_from("<I", r, 0)[0]] = r
        cur += stride
        for _t in range(ntexts):
            size = struct.unpack_from("<I", b, cur)[0]
            cur += 4 + (size if size != 0xFFFFFFFF else 0)
    return out


def loader_abilities():
    """{(card id, ability index): row} the ModLoader puts over the archive's rows, in its order (a later file wins)."""
    out = {}
    for name in ("donor_v30_retail_additions.bin", "donor_v30_retail_replacements.bin", "ability_rows.bin"):
        p = RUNTIME / name
        if p.exists():
            b = p.read_bytes()
            for k in range(0, len(b) - ROW + 1, ROW):
                out[struct.unpack_from("<II", b, k)] = b[k:k + ROW]
    return out


def build(arc):
    """(file text, cards, abilities, overlaid card ids): aicards.build_text with the loader's rows on top."""
    rows = {}
    for _, e in modtool.ability_tables(arc):
        for r in tbb.Tbb(arc.read(e)).sections[0].rows:
            rows.setdefault(modtool.card_id_of(r), {}).setdefault(struct.unpack_from("<I", r, 4)[0], bytes(r))
    over = loader_abilities()
    for (cid, idx), r in over.items():
        rows.setdefault(cid, {})[idx] = r
    masters = {modtool.card_id_of(r): bytes(r) for r in modtool.master_rows(arc)}
    added = loader_masters()
    masters.update(added)
    text = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES["en"])))
    lines, n_ab = [], 0
    for cid in sorted(masters):
        row = masters[cid]
        mine = [rows[cid][i] for i in sorted(rows.get(cid, {}))]
        paras = [text.sections[s].get(cid) for s in aicards.TEXT_COLUMNS
                 if s < len(text.sections) and isinstance(text.sections[s], tbb.Mtbl)]
        paras = [abilities.plain(p) for p in paras if p]
        ab = [aicards.ability_line(r) for r in mine]
        if not mine and paras:                      # hard-coded abilities: what the card text says (as aicards.build_text)
            ab = aitext.card_lines(paras, row[0x3C])
        lines.append(aicards.card_line(row, len(ab), not mine and aitext.has_ability_text(paras)))
        lines += ab
        n_ab += len(ab)
    body = "\n".join([f"V {aicards.FORMAT} {len(masters)} {n_ab}"] + lines) + "\n"
    return body, len(masters), n_ab, set(added) | {c for c, _ in over}


def blocks(body):
    """{card id: its C line + A lines}"""
    out, cur = {}, None
    for line in body.splitlines()[1:]:
        if line.startswith("C "):
            cur = int(line.split()[1])
            out[cur] = [line]
        else:
            out[cur].append(line)
    return out


def main():
    arc = Archive(modtool.APP_DIR)
    body, n_cards, n_ab, overlaid = build(arc)
    if "--check" in sys.argv:                       # the author's own build of the plain archive: only overlaid cards may differ
        theirs, mine = blocks(aicards.build_text(arc)[0]), blocks(body)
        odd = [c for c in theirs if theirs[c] != mine.get(c) and c not in overlaid]
        assert not odd, f"retail cards that differ without a loader row: {odd[:10]}"
        print(f"check: {sum(theirs[c] != mine.get(c) for c in theirs)} of {len(theirs)} retail cards changed, all by loader rows; "
              f"{len(set(mine) - set(theirs))} cards only the loader has")
    path = GAME / aicards.FILE_NAME                 # next to VGDD2.exe: aibridge.c reads it from the exe's folder
    if path.exists() and path.read_text(encoding="ascii") == body:
        print(f"{path.name}: up to date ({n_cards} cards, {n_ab} abilities)")
        return
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(body)
    print(f"{path.name}: {n_cards} cards, {n_ab} abilities, {len(body) / 1e6:.1f} MB")


if __name__ == "__main__":
    # retired 2026-12-02 with the ModLoader: the author's installer (fanmod_install.py, aicards.py) writes vgdd2_ai_cards.txt
    # into the play install from its own archive, which already holds our add-on's cards
    raise SystemExit("make_ai_cards.py is retired: the author's installer writes vgdd2_ai_cards.txt on the play install")
