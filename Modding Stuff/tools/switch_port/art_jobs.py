"""Worker side of bake.py's parallel card-art conversion (PC DDS -> Switch XTX, one file per job).
Kept apart from bake.py so a spawned worker imports only xtx (not the whole baker)."""
from pathlib import Path
import xtx

_sw = None
_templates = {}


def init(sw_root):
    global _sw
    _sw = Path(sw_root)


def template(size, illust):
    """retail file of the same size the converted pixels are laid out in (as bake.py's template())"""
    key = (size, illust)
    if key not in _templates:
        pat = 'ui/cardillust/D-BT01/1024' if illust else f'ui/card/D-BT01/{size}'
        _templates[key] = next((_sw / pat).glob('*.tpc')).read_bytes()
    return _templates[key]


def convert(job):
    blob, size, illust, name = job
    return xtx.to_switch(blob, template(size, illust), name)
