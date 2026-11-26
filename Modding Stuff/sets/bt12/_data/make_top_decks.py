"""Real tournament decks for the new vintage cards -> Modding Stuff/decks/top_*.txt.
Source: the official deck recipes (https://en.cf-vanguard.com/deckrecipe/detail/<page>), Team League 2014, card numbers and
counts read from the pages. Only lists whose cards are all in the game (none needs BT13, BT14 or EB09).

python -E make_top_decks.py
"""
from pathlib import Path

DECKS = Path(__file__).resolve().parents[3] / "decks"
TOP = {
    "revengers_fr": ("Revengers (FR Champ)", "TL2014_FR_1", "France champion team, Vincent Van Der Schee",
                     "BT12_001:4 TD10_001:4 BT12_010:3 TD10_005:4 TD10_006:4 BT12_011:4 BT12_021:4 TD10_010:2 TD10_011:4 "
                     "BT12_023:1 BT12_049:4 TD10_014:4 TD10_015:4 TD10_017:4"),
    "revengers_mx": ("Revengers (MX Champ)", "TL2014_MX_1", "Mexico champion team, Arturo Licion Solis",
                     "BT12_001:4 TD10_001:4 BT12_010:3 TD10_005:4 TD10_006:4 BT12_011:4 BT12_021:4 BT12_046:2 TD10_011:4 "
                     "BT12_023:1 BT12_049:4 TD10_014:4 TD10_015:4 TD10_017:4"),
    "nebula_zero": ("Nebula Zero (FR 2nd)", "TL2014_FR_2", "France runner-up team, Axel Verdier",
                    "BT12_005:4 TD11_001:4 BT12_063:4 TD11_005:3 TD11_006:4 BT12_014:4 BT12_032:2 BT12_068:4 TD11_011:4 "
                    "BT12_033:1 BT12_072:1 BT12_073:3 BT12_074:2 TD11_014:1 TD11_015:2 TD11_016:3 TD11_017:4"),
    "luquier": ("Luquier (ID Champ)", "TL2014_ID_1", "Indonesia champion team, Fikari Raka Putra",
                "BT07_004:2 BT12_008:4 BT12_018:2 BT12_040:3 BT12_041:4 BT12_042:4 BT07_032:1 BT12_020:4 BT12_092:4 BT12_093:2 "
                "BT12_094:3 BT12_097:1 BT03_051:3 BT12_099:4 BT12_100:4 BT12_101:1 BT12_102:4"),
    "silverpop": ("Silverpop (FR 2nd)", "TL2014_FR_2", "France runner-up team, Lamontre Anthony",
                  "BT07_004:2 BT12_008:3 BT12_018:3 BT07_030:2 BT12_040:2 BT12_041:3 BT12_042:4 BT03_029:1 BT07_032:3 BT12_020:4 "
                  "BT12_092:4 BT12_093:2 BT07_075:1 BT03_054:4 BT07_079:4 BT12_099:3 BT12_100:1 BT12_102:4"),
    "garmore": ("Garmore (FR Champ)", "TL2014_FR_1", "France champion team, Liu Bo Chen",
                "BT10_003:4 BT12_002:4 BT10_012:3 TD08_004:2 TD08_005:4 TD08_006:2 BT10_011:4 BT10_025:4 TD08_010:4 TD08_012:2 "
                "BT12_056:1 BT10_059:4 TD08_014:4 TD08_015:4 TD08_017:4"),
    "vowing_saber": ("Vowing Saber (FR 2nd)", "TL2014_FR_2", "France runner-up team, Arnaud Faber",
                     "BT10_006:1 BT10_007:3 BT12_003:3 TD09_001:1 BT10_035:3 BT11_017:4 BT12_026:2 TD09_005:2 BT08_099:3 "
                     "BT10_017:4 BT11_039:4 TD09_010:3 BT10_038:1 BT10_087:3 BT12_060:4 TD09_014:4 TD09_015:1 TD09_017:4"),
    "sweep_command": ("Sweep Command (DE)", "TL2014_DE_1", "Germany champion team, Christopher Nguyen",
                      "BT10_006:2 BT11_006:2 TD09_001:4 BT10_035:4 BT11_017:3 TD09_005:4 BT10_017:4 BT10_037:3 BT11_039:4 "
                      "TD09_010:3 BT10_038:1 BT06_096:4 BT10_087:4 TD09_014:4 TD09_017:4"),
    "dauntless": ("Dauntless (CA Champ)", "TL2014_CA_1", "Canada champion team, Stephen Tran",
                  "BT05_005:4 BT11_005:3 BT01_022:3 BT11_031:4 BT11_060:2 EB01_012:1 TD02_005:2 BT01_048:4 BT01_049:2 BT11_011:4 "
                  "BT11_065:4 BT01_016:1 BT01_024:4 BT02_064:1 BT11_071:4 BT11_073:4 BT11_074:3"),
    "celestial_champ": ("Celestial (MX Champ)", "TL2014_MX_1", "Mexico champion team, Jose Angel Munoz Juarez",
                        "BT11_001:4 BT11_002:4 BT11_023:4 BT11_024:4 BT11_025:3 BT06_002:2 BT11_009:4 BT11_026:4 BT11_046:4 "
                        "BT11_049:1 BT06_058:4 BT11_051:4 BT11_052:4 BT11_054:4"),
    "celestial_2nd": ("Celestial (MX 2nd)", "TL2014_MX_2", "Mexico runner-up team, Emmanuel Antonio Gutierrez",
                      "BT11_001:4 BT11_002:4 BT11_023:4 BT11_024:4 BT11_025:4 BT11_009:4 BT11_026:3 BT11_046:4 BT11_047:2 "
                      "BT11_049:1 BT06_059:4 BT09_083:4 BT11_051:4 BT11_054:4"),
}
# not an official list: the fan deck profile https://cardfight.fandom.com/wiki/User_blog:Worldentertainment5/Dark_Irregulars_Deck_Profile
AMON = ("Amon (2014 Profile)",
        "BT12_083:1 BT12_080:3 BT12_017:3 BT12_079:4 BT12_081:3 BT12_076:4 BT12_036:4 BT12_037:4 BT12_007:3 BT12_015:3 BT03_002:2 "
        "BT12_085:4 BT12_086:4 BT12_087:4 BT12_088:4")


def write(key, name, about, cards):
    lines = [f"# {about}", f"name: {name}"]
    for item in cards.split():
        code, n = item.split(":")
        lines.append(f"{n} {code.replace('_', '/')}")
    (DECKS / f"top_{key}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    for key, (name, page, who, cards) in TOP.items():
        write(key, name, f"Team League 2014, {who}: https://en.cf-vanguard.com/deckrecipe/detail/{page}", cards)
    write("amon", AMON[0], "Fan deck profile, 2014 (not a tournament list): cardfight.fandom.com, Worldentertainment5", AMON[1])
    print(f"{len(TOP) + 1} lists written")


if __name__ == "__main__":
    main()
