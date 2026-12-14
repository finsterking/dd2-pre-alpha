"""Build donor-style card specs IN MEMORY with the donor's modtool and return what it would write.

Nothing is written to the game: the archive is opened read-only, modtool's home (backups, manifest,
previews) points at a scratch folder, previews are off, and no commit / save change is made.

    from donor_build import build_specs
    result = build_specs(spec_paths, game_dir, scratch_dir)
    result.files   -> {archive path or '#h1' : bytes as the game would read them (decompressed)}
    result.built   -> [(spec_path, spec dict, card id)]
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "donor_modtool"))
import modtool  # noqa: E402
from lpkg import lcd1_unpack  # noqa: E402


@dataclass
class BuildResult:
    arc: object
    entries: list = field(default_factory=list)    # (Entry, stored payload bytes)
    built: list = field(default_factory=list)      # (spec path, spec, card id)

    def payload(self, entry) -> bytes:
        for e, data in self.entries:
            if e is entry:
                return lcd1_unpack(data)
        raise KeyError(entry)


def overlay_files(arc, files: dict) -> None:
    """Serve these archive files from bytes instead of the game's packs ({path: plain bytes}), e.g. the
    shared mod's choice tables, so the build sees (and extends) what the mods already hold."""
    from lpkg import lcd1_pack
    entries = {id(arc.by_path(p)): data for p, data in files.items() if arc.by_path(p) is not None}
    read, head = arc.read, arc.read_head

    def overlay_read(e, decompress=True):
        if id(e) in entries:
            return entries[id(e)] if decompress else lcd1_pack(entries[id(e)])
        return read(e, decompress)

    def overlay_head(e, n):
        return lcd1_pack(entries[id(e)])[:n] if id(e) in entries else head(e, n)
    arc.read, arc.read_head = overlay_read, overlay_head


sys.path.insert(0, str(HERE))
from g_grants import eot_target_rows, legion_heart_row  # noqa: E402  (2026-11-19: Stride onto Legion, the heart choice)


def build_specs(spec_paths, game_dir, scratch_dir, art=True, log=print, overlay=None, helpers=()):
    """helpers: specs of cards another mod holds that these specs copy rows from ("from": "DZ-BT11/107#0"): built
    first so their rows can be read, their textures dropped, and not in `built` (DZ-BT12.0.0 Fredure, 2026-11-14)."""
    os.makedirs(scratch_dir, exist_ok=True)
    modtool.set_home(str(scratch_dir), str(game_dir))
    modtool.SAVE_PREVIEWS = False
    arc = modtool.Archive(modtool.APP_DIR)        # read-only: only open(..., 'rb') on the packs
    if overlay:
        overlay_files(arc, overlay)
    pending, add = modtool.stage(arc)
    helper_faces = set()
    for path in helpers:
        spec, ns = modtool.load_spec(str(path))
        tex = getattr(ns, "texture_donor", None) or ns.donor
        if any(arc.read(e)[:4] != modtool.NBF_MAGIC for _, e, _ in modtool.card_textures(arc, tex)):
            ns.texture_donor = "DZ-BT01/054"       # a DD1 LTXF base: any 2NBF layout will do, the faces are not output
        out, _, new_id = modtool.build_card(arc, ns, modtool.Image.open(ns.image).convert("RGBA"))
        add(out)                                   # faces stay readable: a spec may take its art layout from a helper
        helper_faces.update(id(e) for e, p in out if not isinstance(p, modtool.Deferred) and lcd1_unpack(p)[:4] == modtool.NBF_MAGIC)
        log(f"helper {spec['code']} -> id {new_id}")
    built = []
    for path in spec_paths:
        spec, ns = modtool.load_spec(str(path))
        if legion_heart_row(ns):                   # 2026-11-19: the hidden "choose the heart" row of a Legion leader (g_grants.py)
            log(f"{spec['code']}: + Legion heart row (action 1948)")
        if eot_target_rows(ns, spec["code"]):       # 2026-12-05: delayed end-of-turn rows on 0x86 -> retail 0x7b / 0x6b (g_grants.py)
            log(f"{spec['code']}: end-of-turn row target 0x86 -> retail (EOT_TARGETS)")
        ns.keep_art = not art
        image = modtool.Image.open(ns.image).convert("RGBA")
        out, lines, new_id = modtool.build_card(arc, ns, image)
        add(out)
        built.append((str(path), spec, new_id))
        log(f"built {spec['code']} -> id {new_id}")
    entries = modtool.resolve(arc, [v for k, v in pending.items() if k not in helper_faces])
    return BuildResult(arc, entries, built)
