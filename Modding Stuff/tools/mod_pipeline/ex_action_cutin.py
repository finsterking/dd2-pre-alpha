"""Fit original Vanguard EX art to Dear Days 2's cut-in sprite area.

Uses existing CardLink pose pixels, or the fighter's own bust/standing art
where no pose exists. No generated art and no game install. Rebuilds only the
fighter set's atlas pages; packaging remains a separate step.

    python -E -X utf8 -B tools/mod_pipeline/ex_action_cutin.py [KEY ...]
"""

import json
import shutil
import sys
from pathlib import Path

from PIL import Image

import ex_action_pose
import slice_art_src


WORK = Path(__file__).resolve().parents[2]
FIGHTERS = WORK / "sets" / "fighters"
# Retail Yuki's visible action body occupies x=205..1840, y=~155..1580.
BODY_LEFT, BODY_RIGHT = 205, 1840
BODY_TOP, BODY_BOTTOM = 155, 1517
HEAD_X = 1260
ANCHOR_X, ANCHOR_Y = 1407, 409


def fit(source: Image.Image, head: tuple[int, int, int, int] | None):
    """Return cut-in scale and source anchor while keeping all original art visible."""
    box = source.getbbox()
    if not box:
        raise ValueError("cut-in source has no visible pixels")
    left, top, right, bottom = box
    # never above 1: original pixels are not enlarged (user 2026-11-16 "cap at 1:1"; EX pose heads are already as big as retail's)
    scale = min(1.0, (BODY_RIGHT - BODY_LEFT) / (right - left),
                (BODY_BOTTOM - BODY_TOP) / (bottom - top))
    head_x = head[0] + head[2] / 2 if head else (left + right) / 2
    low = BODY_LEFT - (left - head_x) * scale
    high = BODY_RIGHT - (right - head_x) * scale
    target_head_x = max(low, min(HEAD_X, high))
    anchor_x = head_x + (ANCHOR_X - target_head_x) / scale
    anchor_y = top + (ANCHOR_Y - BODY_TOP) / scale
    return round(scale, 4), [round(anchor_x, 2), round(anchor_y, 2)]


def build(key: str):
    folder = FIGHTERS / key
    spec_file = folder / "fighter.json"
    spec = json.loads(spec_file.read_text(encoding="utf-8"))
    src = folder / "art_src"
    pose = src / "pose.png"
    bust = src / "vs.png"
    source_number = int(spec["source"]["from"])
    if source_number in ex_action_pose.OPEN_HEAD_NUMBERS and pose.exists():
        original, head_box = ex_action_pose.pose(source_number)
        original.save(pose)
        original.save(src / "portrait.png")
        spec["pose_head"] = list(head_box)
    if pose.exists():
        chosen, head, label = pose, spec.get("pose_head"), "EX CardLink pose"
    elif key == "ex_shin_nitta" and bust.exists():
        chosen, head, label = bust, None, "EX bust"
    else:
        chosen, head, label = src / "main.png", None, "EX standing figure"
    image = Image.open(chosen).convert("RGBA")
    scale, anchor = fit(image, head)
    if chosen != src / "cutin.png":
        shutil.copyfile(chosen, src / "cutin.png")
    spec["art"]["cutin_scale"] = scale
    spec["art"]["cutin_eyes"] = anchor
    if key in ("ex_shigi_otonashi", "ex_shin_nitta"):
        # Their raw CardLink sheet contains Izuru's parts, not their own art.
        shutil.copyfile(chosen, src / "portrait.png")
    spec_file.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    slice_art_src.build(key, folder)
    if spec.get("head_art", {}).get("builder") == "parts_head.py":   # Emi: the generic slicer cannot make her head pages
        import parts_head
        parts_head.main(key)
    print(key, label, "scale", scale, "anchor", anchor, flush=True)


if __name__ == "__main__":
    keys = sys.argv[1:] or [p.name for p in sorted(FIGHTERS.glob("ex_*"))]
    for key in keys:
        build(key)
