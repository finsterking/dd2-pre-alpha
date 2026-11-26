"""Give every fighter set of build_ex_fighters.FIGHTERS the wide story sheet (slice_fighter_pages.wide_story_gtx: nothing of the
figure is cut off; user 2026-11-13 after the Link Joker Aichi trial: "way better"): fighter.json "story_wide": true and the story
page cut again. Sets with pose pictures are left alone (the wide sheet has one body). Only writes into sets/fighters; the mod
changes with the next build_ex_fighters.py.

python -E -X utf8 widen_story_sets.py [KEY ...]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_ex_fighters as bex  # noqa: E402
import slice_art_src  # noqa: E402


def main():
    sets = HERE.parents[1] / "sets" / "fighters"
    done = skipped = 0
    for key in sys.argv[1:] or [k for k, *_ in bex.FIGHTERS]:
        folder = sets / key
        path = folder / "fighter.json"
        spec = json.loads(path.read_text(encoding="utf-8"))
        if list((folder / "art_src").glob("pose_*.png")) or not (folder / "art_src" / "main.png").exists():
            print(key, "left alone (pose pictures, or no art_src)", flush=True)
            skipped += 1
            continue
        if not spec.get("story_wide"):
            spec["story_wide"] = True
            path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        slice_art_src.build(key, only_story=True)
        done += 1
        print(key, "wide", done, flush=True)
    print("wide story sheet:", done, "sets,", skipped, "left alone")


if __name__ == "__main__":
    main()
