"""The donor modtool, read-only, on the project's game copy (I:\\Dear Days 2 Modded, never the Steam game):
only search-text, show-abilities, ability-catalog and build-card (always --dry-run). Its home (labels,
catalog, previews) is output/work/ro_modtool_home, so nothing is written next to the game.

python -E ro_modtool.py search-text "regex" [--full --limit N]
python -E ro_modtool.py show-abilities CODE...
python -E ro_modtool.py build-card SPEC_OR_FOLDER... [--show]      (dry run)
python -E ro_modtool.py ability-catalog                           (once: labels + ability_catalog.md)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[1]
HOME = HERE.parent / "output" / "work" / "ro_modtool_home"
sys.path.insert(0, str(HERE / "donor_modtool"))
import modtool  # noqa: E402

ALLOWED = {"search-text", "show-abilities", "build-card", "ability-catalog"}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ALLOWED:
        sys.exit(f"read-only wrapper: one of {sorted(ALLOWED)}")
    if sys.argv[1] == "build-card" and "--dry-run" not in sys.argv:
        sys.argv.append("--dry-run")
    HOME.mkdir(parents=True, exist_ok=True)
    modtool.set_home(str(HOME), str(GAME))
    modtool.SAVE_PREVIEWS = False
    modtool.main()


if __name__ == "__main__":
    main()
