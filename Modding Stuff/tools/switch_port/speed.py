"""Switch speed add-on: the PC Refresh Rate 90 option as data. scene_setting.json (loose in the Switch romfs,
MessagePack) holds updateTargetFps (logic ticks per second; the game counts frames, so 90 = 1.5x as fast) and
drawTargetFps (Switch retail: 60 / 30). Writes <out>/romfs/app/scene_setting.json for an Eden load folder.
usage: python -X utf8 speed.py <switch scene_setting.json> <out dir> [update] [draw]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'donor_modtool'))
from modtool import fps_values, fps_patch  # noqa: E402


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    update = int(sys.argv[3]) if len(sys.argv) > 3 else 90
    draw = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    data = fps_patch(src.read_bytes(), update, draw)
    got = {k: v[0][0] for k, v in fps_values(data).items()}
    assert got == {'updateTargetFps': update, 'drawTargetFps': draw}, got
    dst = out / 'romfs/app/scene_setting.json'
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    print(f'{dst}: updateTargetFps {update}, drawTargetFps {draw}')


if __name__ == '__main__':
    main()
