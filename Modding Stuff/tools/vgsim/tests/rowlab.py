"""Row lab (g-gaps 2026-11-29): build a spec ability (from / steps / entries / clear / set, as a card spec has it) into real row
bytes with the build tool's own build_ability, decode it the way vgsim's card db does, and put it on a card of the loaded db
for the length of a `with` block. For forced tests of hand rows BEFORE their set is rebuilt (the rows are then copied into
sets/<set>/_data/hand_encodings.py as they are).

    from vgsim.tests import rowlab
    with rowlab.rows(cid, [spec, ...], keep=True):      # keep=True: after the card's own rows; False: only these rows
        ...
"""
import sys
import tempfile
from pathlib import Path

from vgsim import carddb as cdb
from vgsim import engine as E

TOOLS = Path(__file__).resolve().parents[3] / "tools"          # bench_NAME/vgsim/tests -> Modding Stuff/tools
if not (TOOLS / "donor_modtool").is_dir():                       # main: tools/vgsim/tests
    TOOLS = Path(__file__).resolve().parents[2]
for p in (str(TOOLS), str(TOOLS / "donor_modtool")):
    if p not in sys.path:
        sys.path.append(p)

_ARC = None


def _arc():
    global _ARC
    import modtool
    if _ARC is None:
        modtool.set_home(tempfile.mkdtemp(prefix="rowlab_"), str(TOOLS.parents[1]))
        _ARC = modtool.Archive(modtool.APP_DIR)
    return modtool, _ARC


def build(spec, cid, index):
    """spec -> (row bytes, cdb.Ability)"""
    import abilities
    modtool, arc = _arc()
    out = modtool.build_ability(arc, {k: v for k, v in spec.items() if not k.startswith("_") and k not in ("text", "text_jp")},
                                cid, index)
    row = out[0] if isinstance(out, tuple) else out
    return row, cdb._decode_ability(row, "rowlab", abilities)


class rows:
    def __init__(self, db, cid, specs, keep=True):
        self.c = db["cards"][cid]
        self.specs, self.keep = specs, keep

    def __enter__(self):
        self.old = self.c.abilities
        base = list(self.old) if self.keep else []
        self.c.abilities = base + [build(s, self.c.id, len(base) + i)[1] for i, s in enumerate(self.specs)]
        E._EVMAP.pop(self.c.id, None)
        return self.c.abilities

    def __exit__(self, *x):
        self.c.abilities = self.old
        E._EVMAP.pop(self.c.id, None)
