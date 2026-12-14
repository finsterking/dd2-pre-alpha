"""2026-12-02 (user: "u dint do the new npcs like the auther did": RP fighters' Stride cut-ins / VS pictures): a page set's art
files exactly as the author's installer builds his own Vanguard ZERO fan fighters (120 / 153 ...): his fanpages.set_art from
the author package's source/ (DZ-BT13.2.4+), so the RP DLC gets his cut-in body (hair boxes kept still, no eye / mouth
copies: cutin_body), story_fit / wide fight face / cface_head layouts, close_status_gap and the seam bleed, which our
make_custom_fighter.art_files never had.

Run as its own process (addon_fighters.author_art_files): his fanchars / modtool / atlas / comp have the same module names as
tools/donor_modtool's older copies.

    python -E -X utf8 author_set_art.py AUTHOR_SOURCE GAME_DIR SET_FOLDER NUMBER OUT_DIR

writes OUT_DIR/index.json {in-game path: file name} + the files.
"""
import json
import os
import sys
import tempfile


def main():
    author_source, game_dir, folder, number, out_dir = sys.argv[1:6]
    here = os.path.normcase(os.path.dirname(os.path.abspath(__file__)))
    sys.path[:] = [author_source] + [p for p in sys.path if os.path.normcase(os.path.abspath(p or '.')) != here]
    import modtool
    import fanchars
    import fanpages
    for m in (modtool, fanchars, fanpages):
        if os.path.normcase(os.path.dirname(os.path.abspath(m.__file__))) != os.path.normcase(os.path.abspath(author_source)):
            sys.exit(f'{m.__name__} came from {m.__file__}, not the author source {author_source}')
    for need in ('cutin_body', 'story_fit_gtx', 'close_status_gap', 'cface_head_gtx'):
        if not hasattr(fanpages, need):
            sys.exit(f'the author source has no fanpages.{need} (DZ-BT13.2.4+ needed)')
    modtool.set_home(tempfile.mkdtemp(prefix='author_set_art_'), game_dir)
    pristine = modtool.pristine_archive()
    files = fanpages.set_art(pristine, folder, fanpages.set_json(folder), int(number))
    os.makedirs(out_dir, exist_ok=True)
    index = {}
    for i, (path, data) in enumerate(sorted(files.items())):
        name = f'{i:03d}.bin'
        with open(os.path.join(out_dir, name), 'wb') as f:
            f.write(data)
        index[path] = name
    with open(os.path.join(out_dir, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump(index, f, indent=1)
    print(f'author set_art: {os.path.basename(folder)} as {number}: {len(files)} files', flush=True)


if __name__ == '__main__':
    main()
