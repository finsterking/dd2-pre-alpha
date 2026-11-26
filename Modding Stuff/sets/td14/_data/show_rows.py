"""Decode real game ability rows on one line each, for writing hand_encodings.py.

python -E -X utf8 show_rows.py CODE#k [CODE#k ...]
"""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[2] / "tools"
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool")]
import abilities  # noqa: E402
import modtool  # noqa: E402
from find_rows import compact  # noqa: E402

modtool.set_home(tempfile.mkdtemp(prefix="td14_rows_"), str(HERE.parents[3]))
arc = modtool.Archive(modtool.APP_DIR)
for ref in sys.argv[1:]:
    try:
        _, row = modtool.find_ability(arc, ref)
        print(ref, compact(abilities.decode(row)))
    except BaseException as e:
        print(ref, "ERROR", e)
