"""The G-era promo pack "PR Card Pack: Vintage Vol.6" (VINTAGE-PR06), for INSTALL TIME ONLY (vintage_pr06 is a test build in
output/test_mods; add_pack.py writes into mods/shared/resources, which every install ships). Same layout as VINTAGE-PR04
(sets/pr_vintage_promos/_data/pack_step.py): DD2 Original tab 11, 300 VP, supply row + rates from VINTAGE-PR03, sort 1206.
Art: make_pack_art.py -> ../pack/pr06_pack.png + pr06_logo.png (Vol.3 recoloured violet, "6"; Vol.4 crimson, Vol.5 emerald).

Cards = this mod's 143 codes (ids.json, ids 27301-27443) by exact code, never a "PR" prefix:
  PR/0265 PR/0660 PR/0661 MB/028 PR/0354 MB/035 MB/037 MB/039 MB/040 MB/041
  MB/044 MB/045 MB/046 MB/047 MB/048 MB/049 MB/050 MB/051 MB/052 MB/054
  MB/055 MB/057 MB/058 MB/059 MB/060 MB/061 MB/063 MB/064 MB/065 MB/068
  MB/069 MB/070 MB/071 MB/072 MB/073 MB/074 MB/075 MB/076 MB/077 MB/078
  MB/079 MB/080 MB/081 MB/082 MB/084 PR/0270 PR/0272 PR/0274 PR/0278 PR/0280
  PR/0296 PR/0297 PR/0298 PR/0311 PR/0314 PR/0315 PR/0322 PR/0323 PR/0324 PR/0325
  PR/0335 PR/0338 PR/0343 PR/0344 PR/0345 PR/0369 PR/0372 PR/0373 PR/0374 PR/0375
  PR/0376 PR/0378 PR/0379 PR/0388 PR/0392 PR/0393 PR/0394 PR/0395 PR/0396 PR/0397
  PR/0404 PR/0433 PR/0434 PR/0438 PR/0439 PR/0432 PR/0441 PR/0443 PR/0444 PR/0445
  PR/0446 PR/0447 PR/0448 PR/0477 PR/0478 PR/0479 PR/0480 PR/0481 PR/0482 PR/0486
  PR/0489 PR/0525 PR/0526 PR/0575 PR/0576 PR/0577 PR/0578 PR/0579 PR/0581 PR/0582
  PR/0583 PR/0584 PR/0610 PR/0642 PR/0649 PR/0650 PR/0651 PR/0653 PR/0662 PR/0663
  PR/0668 PR/0672 PR/0673 PR/0688 PR/0685 PR/0691 PR/0692 PR/0694 PR/0699 PR/0702
  PR/0706 PR/0713 PR/0740 PR/0739 PR/0750 PR/0749 MB/062 MB/083 PR/0588 PR/0686
  PR/0703 PR/0704 PR/0751
Featured: PR/0354 Interdimensional Dragon, Lost Age Dragon / PR/0660 Messianic Lord Blaster / PR/0378 Golden Dragon, Rising
Shine Dragon. Also belonging to the user's G list but NOT in this mod (already built / retail): PR/0269 0299 0300 0301 0302
0312 0316 0318 0319 0321 0326 0337 (vintage_pr), G-TCB02/048 (vintage_g_tcb02), PR/0021 (retail) - the coordinator decides
whether VINTAGE-PR06's list names them too (add them to CODES and the mod list). PR/0320 Mikazuki is parked (no clan).

Engine: rows use G test-engine pieces (tleap.c 914 / filter 905, gc1.c events / actions 918 / 919, conditions 1077,
filters 908 / 912, event 946): ship with the G test engine (Tristen's pack has DD2_G_TEST), see the notes file.

Tile: the coordinator's call (the author's 3.0 package takes tiles 72-76, so ours shift; see the promo group notes).

python -E pack_step.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[3]
PIPE = HERE.parents[2] / "tools" / "mod_pipeline"
PY = [sys.executable, "-E", "-X", "utf8"]
MOD_ID = "vintage_pr06"
CODES = list(json.loads((HERE / "ids.json").read_text(encoding="utf-8")))
PACK = {"code": "VINTAGE-PR06", "sort": "1206", "template": "VINTAGE-PR03", "rates_from": "VINTAGE-PR03",
        "featured": ["PR/0354", "PR/0660", "PR/0378"],
        "name_en": "PR Card Pack: Vintage Vol.6", "name_jp": "VintagePRカードパック Vol.6",
        "desc_en": 'VGDD2 original booster pack which includes PR cards for the Vintage Fight such as "Interdimensional Dragon, Lost Age Dragon" or so.',
        "desc_jp": "「時空竜 ロストエイジ・ドラゴン」等、VintageルールのPRカードのみ収録されているゲームオリジナルパックです"}


def run(*cmd, cwd=PIPE):
    r = subprocess.run([*PY, *cmd], cwd=cwd)
    if r.returncode:
        raise SystemExit(r.returncode)


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    pack = HERE.parent / "pack"
    cards = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
    with tempfile.TemporaryDirectory(prefix="pr06_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                    if c["card_number"] in CODES]), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", PACK["code"], "--sort", PACK["sort"], "--template", PACK["template"],
            "--cards", str(only), "--rates-from", PACK["rates_from"], "--logo", str(pack / "pr06_logo.png"),
            "--art", str(pack / "pr06_pack.png"), "--featured", *PACK["featured"], "--name-en", PACK["name_en"],
            "--name-jp", PACK["name_jp"], "--desc-en", PACK["desc_en"], "--desc-jp", PACK["desc_jp"], "--assets-out", assets)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", PACK["code"], "--logo", str(pack / "pr06_logo.png"),
        "--art", str(pack / "pr06_pack.png"), "--rates-from", PACK["rates_from"])
    print("VINTAGE-PR06 pack added to mods/shared + the mod's assets; engine shop row / SHARED_ORDER / registration still to do")


if __name__ == "__main__":
    main()
