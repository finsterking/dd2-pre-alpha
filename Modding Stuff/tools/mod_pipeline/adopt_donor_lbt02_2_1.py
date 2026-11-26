"""Donor package DZ-LBT02.2.1 (2026-11-12, tag dd2fan.56, their engine 10.6.94; reference references/donor_dzlbt02_2_1).
Card fixes: Myrtoa DZ-LBT02/017 + FFR16 + SR16, Wiola DZ-BT09/036 + FR33 + SR32, Zalgaugen D-PR/1451 + 1452, Timee DZ-BT11/118,
Riot Horn BT10/092 (event 95 -> 194). Their Danielle / Chatnoir are handled by our hand_encodings (bt13). This script: the
changed specs -> sets/ (where a set folder holds them) and their ability rows spliced into the mods (splice_card_rows.py).
Game closed; quick_install.py --changed after.

python -E -X utf8 adopt_donor_lbt02_2_1.py
"""
import json
import shutil
import tempfile
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
SRC = WORK / "references" / "donor_dzlbt02_2_1" / "data" / "cards"
ART = Path("B:/Cardfight Vanguard/VGDD2-Fan-Mod-DZ-LBT02.2.1/data/cards/art")     # the reference copy has no pictures (same art as 2.2.0)
CHANGED = {"dzlbt02": ["017_prism_on_the_water_myrtoa", "FFR16_prism_on_the_water_myrtoa", "SR16_prism_on_the_water_myrtoa"],
           "dzbt11": ["118_shyness_singer_timee"], "pr": ["1451_pure_spear_dragon_zelguogen", "1452_pure_spear_dragon_zelguogen"]}
NO_SETS_DIR = ["036_fast_lightning_in_the_dark_night_undercover_viola", "FR33_fast_lightning_in_the_dark_night_undercover_viola",
               "SR32_fast_lightning_in_the_dark_night_undercover_viola", "092_beast_deity_riot_horn"]   # dzbt09 has none; BT10/092 is vintage_bt10's


def with_art(names, scratch):
    """The specs in a scratch folder with the pictures they name (splice_card_rows reads them even without --no-art output)."""
    (scratch / "art").mkdir(parents=True, exist_ok=True)
    for n in names:
        shutil.copyfile(SRC / f"{n}.json", scratch / f"{n}.json")
        spec = json.loads((SRC / f"{n}.json").read_text(encoding="utf-8"))
        for k in ("art", "art_jp"):
            if spec.get(k):
                shutil.copyfile(ART / Path(spec[k]).name, scratch / "art" / Path(spec[k]).name)
    return [str(scratch / f"{n}.json") for n in names]


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    scratch = Path(tempfile.mkdtemp(prefix="adopt221_"))
    specs = with_art(NO_SETS_DIR, scratch)
    for sset, names in CHANGED.items():
        for n in names:
            dest = WORK / "sets" / sset / "cards" / f"{n}.json"
            if not dest.exists():
                raise SystemExit(f"{dest} missing")
            shutil.copyfile(SRC / f"{n}.json", dest)
            specs += with_art([n], scratch)
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(HERE / "splice_card_rows.py"), "--why",
                    "donor DZ-LBT02.2.1 fix (2026-11-12)", *specs], check=True)
    shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    main()
