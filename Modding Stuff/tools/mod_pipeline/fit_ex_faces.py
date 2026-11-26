"""EX fighters made to fit Dear Days 2 (user 2026-11-16: "all the ex chars to be like dd2 so it feels like they fit the game"):
expressions picked by eye from the numbered EX heads (source_art's own picker left 3-8 of 8 on the neutral face), and the fight face
zoomed by the retail / EX ratio of head size (retail median 64 % of the picture width, EX 46 %; head_size below measures it).

python -E -X utf8 fit_ex_faces.py KEY ...      (art_src, fighter.json and the pages of each set; build_ex_fighters packs them)
"""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_ex_fighters  # noqa: E402
import slice_art_src  # noqa: E402
import source_art  # noqa: E402

T = source_art.T
# one zoom for every EX set: their faces are drawn alike, and hair (Tetsu's, Rekka's) must not decide the size
ZOOM = round(0.64 / 0.46, 2)          # retail / EX median head width on the fight face
MAX_CUT = 0.005                        # share of the head a box edge may cut
# EX head numbers (source_art preview / the numbered sheet) for each DD2 expression; blink = closed
FIT = {
    "ex_tetsu_shinjou": {"closed": 4, "blink": 4, "smile": 6, "laugh": 2, "angry": 5, "shout": 3, "surprised": 8, "sad": 7},
    "ex_kamui_katsuragi": {"closed": 6, "blink": 6, "smile": 4, "laugh": 2, "angry": 12, "shout": 3, "surprised": 8, "sad": 7},
    "ex_asaka_narumi": {"closed": 6, "blink": 6, "smile": 2, "laugh": 6, "angry": 5, "shout": 8, "surprised": 3, "sad": 4},
    # 2026-11-16 Codex picks (output/codex_tasks/ex_picks.json, checked on the heads sheets; None = the neutral face)
    "ex_berno_fahrenheit": {"closed": 6, "blink": 6, "smile": 2, "laugh": None, "sad": 4, "angry": 7, "shout": 3, "surprised": 8},
    "ex_eru_nakagami": {"closed": 6, "blink": 6, "smile": 2, "laugh": None, "sad": 4, "angry": 5, "shout": 3, "surprised": 8},
    "ex_gouki_daimonji": {"closed": 4, "blink": 4, "smile": None, "laugh": 2, "sad": 4, "angry": 7, "shout": 3, "surprised": 8},
    "ex_itsuki_suwabe": {"closed": 4, "blink": 4, "smile": None, "laugh": 6, "sad": 4, "angry": 5, "shout": 3, "surprised": 8},
    "ex_izuru_shido": {"closed": 9, "blink": 9, "smile": 2, "laugh": 6, "sad": 4, "angry": 7, "shout": 3, "surprised": None},
    "ex_katsumi_morikawa": {"closed": None, "blink": None, "smile": None, "laugh": 2, "sad": 4, "angry": 8, "shout": 3, "surprised": None},
    "ex_kazumi_onimaru": {"closed": None, "blink": None, "smile": 2, "laugh": 6, "sad": 4, "angry": 7, "shout": 3, "surprised": 8},
    "ex_kenji_mitsusada": {"closed": None, "blink": None, "smile": 2, "laugh": 6, "sad": 4, "angry": 7, "shout": 3, "surprised": 8},
    "ex_kouji_ibuki": {"closed": 6, "blink": 6, "smile": 2, "laugh": None, "sad": 4, "angry": 5, "shout": 3, "surprised": None},
    "ex_kourin_tatsunagi": {"closed": None, "blink": None, "smile": None, "laugh": None, "sad": 6, "angry": 5, "shout": 3, "surprised": 8},
    "ex_kyou_yahagi": {"closed": None, "blink": None, "smile": 3, "laugh": 2, "sad": 4, "angry": 7, "shout": 8, "surprised": None},
    "ex_leon_soryu": {"closed": 6, "blink": 6, "smile": 2, "laugh": None, "sad": 4, "angry": 7, "shout": 3, "surprised": 8},
    "ex_maki_nagashiro": {"closed": 6, "blink": 6, "smile": 2, "laugh": None, "sad": 4, "angry": 5, "shout": 3, "surprised": 8},
    "ex_mamoru_anjou": {"closed": 6, "blink": 6, "smile": 2, "laugh": None, "sad": 4, "angry": 7, "shout": 3, "surprised": 8},
    "ex_nagisa_daimonji": {"closed": None, "blink": None, "smile": None, "laugh": 2, "sad": 4, "angry": 7, "shout": 3, "surprised": 8},
    "ex_naoki_ishida": {"closed": 6, "blink": 6, "smile": 2, "laugh": None, "sad": 4, "angry": 5, "shout": 3, "surprised": 8},
    "ex_nayuta_otonashi": {"closed": 6, "blink": 6, "smile": 2, "laugh": None, "sad": 4, "angry": 5, "shout": 8, "surprised": None},
    "ex_rekka_tatsunagi": {"closed": 2, "blink": 2, "smile": 9, "laugh": 6, "sad": 4, "angry": 5, "shout": 11, "surprised": 8},
    "ex_shigi_otonashi": {"closed": 6, "blink": 6, "smile": 2, "laugh": None, "sad": 4, "angry": 5, "shout": 3, "surprised": 8},
    "ex_shingo_komoi": {"closed": None, "blink": None, "smile": 2, "laugh": None, "sad": 4, "angry": 5, "shout": 3, "surprised": 8},
    "ex_shin_nitta": {"closed": None, "blink": None, "smile": 2, "laugh": 6, "sad": 4, "angry": 5, "shout": 3, "surprised": 8},
    "ex_shiyuri_aisen": {"closed": 5, "blink": 5, "smile": 6, "laugh": None, "sad": 4, "angry": 7, "shout": 3, "surprised": 8},
    "ex_souma_aisen": {"closed": None, "blink": None, "smile": 2, "laugh": None, "sad": 4, "angry": 5, "shout": 3, "surprised": 8},
    "ex_suiko_tatsunagi": {"closed": 2, "blink": 2, "smile": 6, "laugh": None, "sad": 4, "angry": 5, "shout": 3, "surprised": 8},
    "ex_taishi_miwa": {"closed": None, "blink": None, "smile": None, "laugh": 6, "sad": 4, "angry": 7, "shout": 3, "surprised": None},
    "ex_tatewaki_naito": {"closed": 6, "blink": 6, "smile": 8, "laugh": 2, "sad": 4, "angry": 7, "shout": 3, "surprised": None},
}


def head_size(folder):
    """The head's width / the picture's width on the main fight face, composed as the game does (widest row, top 40 %)."""
    spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
    T.modtool.set_home(tempfile.mkdtemp(prefix="fit_"), str(T.GAME))
    gtx = T.page_gtx(T.modtool.Archive(T.modtool.APP_DIR), "ui/character/status_face/{0:02d}/ch_{0:02d}_pk.cmp",
                     spec.get("layout_from", 1), wide=bool(spec.get("status_wide")), slots=spec.get("status_slots"))
    rects, parts = T.fanchars.gfuv_rects(gtx), T.fanchars.gtsh_parts(gtx)[2]
    boxes = {q[1]: q for p in parts for q in p if q[0] == 0}
    eyes, mouths = slice_art_src.status_roles()
    base = [q for b, q in boxes.items() if b not in set(eyes) | set(mouths) and b not in slice_art_src.BODY]
    e, m = min(b for b in eyes if eyes[b] == "main"), min(b for b in mouths if mouths[b] == "main")
    size = (max(q[2] + q[4] for q in boxes.values()), max(q[3] + q[5] for q in boxes.values()))
    im = T.fanchars.compose(base + [boxes[e], boxes[m]], rects[:1], [Image.open(folder / "status_face_CHR57_8888.png").convert("RGBA")], size)
    a = np.asarray(im.getchannel("A")) > 40
    ys = np.nonzero(a.any(1))[0]
    return a[ys.min(): ys.min() + int((ys.max() - ys.min()) * 0.4)].sum(1).max() / im.width


def cut_by_boxes(folder, zoom):
    """Share of the head (top 45 % of the figure) the fight face would lose at zoom: inside its frame but outside every box the
    layout draws (a straight edge through the hair; the frame's own edge cuts retail hair too, so that is not counted)."""
    spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
    name = "status_face_CHR57_8888"
    kind, pattern, size, anchor, width = T.LAYOUTS[name]
    T.modtool.set_home(tempfile.mkdtemp(prefix="fit_"), str(T.GAME))
    gtx = T.page_gtx(T.modtool.Archive(T.modtool.APP_DIR), pattern, spec.get("layout_from", 1), wide=bool(spec.get("status_wide")), slots=spec.get("status_slots"))
    boxes = [q for p in T.fanchars.gtsh_parts(gtx)[2] for q in p if q[0] == 0]
    w, h = max(q[2] + q[4] for q in boxes), max(q[3] + q[5] for q in boxes)
    drawn = np.zeros((h, w), bool)
    for _, _, x, y, bw, bh in boxes:
        drawn[max(0, y):y + bh, max(0, x):x + bw] = True
    main = Image.open(folder / "art_src" / "main.png").getchannel("A")
    scale = float(spec.get("story_scale", 0.92)) * width / 180 * zoom
    eyes = spec["art"]["status_eyes"]
    ox, oy = anchor[0] - eyes[0] * scale, anchor[1] - eyes[1] * scale
    a = np.asarray(main.resize((round(main.width * scale), round(main.height * scale)))) > 40
    view = np.zeros((h, w), bool)
    x0, y0 = round(ox), round(oy)
    sx0, sy0 = max(0, -x0), max(0, -y0)
    sx1, sy1 = min(a.shape[1], w - x0), min(a.shape[0], h - y0)
    view[y0 + sy0:y0 + sy1, x0 + sx0:x0 + sx1] = a[sy0:sy1, sx0:sx1]
    ys = np.nonzero(view.any(1))[0]
    head = view[:ys.min() + int((ys.max() - ys.min()) * 0.45)]
    return float((head & ~drawn[:head.shape[0]]).sum() / max(1, head.sum()))


def fit(key):
    _, game, source, number, voices, _ = next(f for f in build_ex_fighters.FIGHTERS if f[0] == key)
    folder = T.WORK / "sets" / "fighters" / key
    path = folder / "fighter.json"
    spec = json.loads(path.read_text(encoding="utf-8"))
    spec["source_faces"] = FIT[key]
    spec.get("art", {}).pop("zoom", None)
    path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    voice_dir = None if voices and voices.startswith("zero:") else voices
    source_art.build(game, source, key, number=number, mod="ex_fighters", voice_dir=voice_dir)    # unzoomed pages
    spec = json.loads(path.read_text(encoding="utf-8"))
    if voices and voices.startswith("zero:"):        # source_art only knows folder voices; keep the ZERO ones build_ex_fighters set
        spec["voice_dir"], spec["voice_source"] = "voices/DD2", "Vanguard ZERO"
    spec["status_wide"] = True              # the fight face's head boxes reach the frame (slice_fighter_pages.WIDE_STATUS)
    path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # the biggest zoom up to ZOOM that keeps the hair whole inside the frame
    zoom = next((z for z in np.arange(ZOOM, 0.99, -0.03) if cut_by_boxes(folder, z) < MAX_CUT), 1.0)
    zoom = round(float(zoom), 2)
    spec["art"]["zoom"] = {"status_face_CHR57_8888": zoom}
    path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    slice_art_src.build(key, folder)
    print(key, "fight face zoom", zoom, "head now", round(head_size(folder), 3))


if __name__ == "__main__":
    for k in sys.argv[1:] or FIT:
        fit(k)
