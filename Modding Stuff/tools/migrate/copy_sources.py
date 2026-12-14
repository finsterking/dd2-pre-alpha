"""Copy our sources out of mods/ + modloader/ into Modding Stuff (migration 2026-12-01; the originals stay).

  python -E -X utf8 copy_sources.py copy    copy new/changed files, then write the manifest
  python -E -X utf8 copy_sources.py check   compare originals with the copies (no writes); exit 1 on any difference,
                                            including files in a copy that the original no longer has
  add --engine (at the freeze only): also mods/shared/native/donor_bt10_111 -> engine/src (no .lib / .exp)

Layout: Modding Stuff/source/mods/<id> has the same shape as mods/<id>, so a tool repoints by changing only its root.
The engine (mods/shared/native) is copied only with --engine, at the freeze (commander's call).
Manifest: notes/tools_ports/migration_manifest_20261201.tsv (rel path, size, sha256; sha256 '-' for files > 64 MB).
"""
import hashlib
import shutil
import sys
from pathlib import Path

GAME = Path(r"I:\Dear Days 2 Modded")
WORK = GAME / "Modding Stuff"
MODS = GAME / "mods"
OUT = WORK / "source" / "mods"
MANIFEST = WORK / "notes" / "tools_ports" / "migration_manifest_20261201.tsv"
BIG = 64 << 20
FULL = ["shared", "fighters", "ex_fighters", "dd2_rp_fighters", "updated_fighters", "own_cpu_ai", "skins"]
# author copies + the pr / dzbt12 / G TD builds: only what tools read (mod.json, data, compiled); art stays in mods/
SMALL = ["collabs", "customs", "dzbt09", "dzbt10", "dzbt11", "dzlbt02", "vintage_bt10", "vintage_bt11", "vintage_bt12",
         "vintage_bt13", "vintage_bt14", "vintage_td10_td11", "vintage_eb06_eb09", "vintage_eb07_eb08_td12",
         "vintage_eb10", "vintage_mt01", "vintage_bt15", "vintage_bt16", "vintage_fc02", "pr", "dzbt12",
         "vintage_g_td01_td03", "vintage_g_td04", "vintage_g_td05",
         # older builds of sets now in test_mods: kept so mods/ scanners (make_mod_part_jp, check_name_parts ...) see
         # the same mod.json / cards as today
         "vintage_bt17", "vintage_eb11", "vintage_eb12", "vintage_g_bt01", "vintage_g_eb01"]
# shipped builds with no other copy: copied AS IS into output/test_mods (commander decision 2, 2026-12-01)
TEST_MODS = WORK / "output" / "test_mods"
TO_TEST_MODS = ["vintage_g_td01_td03", "vintage_g_td04", "vintage_g_td05", "pr", "dzbt12"]
SKIP_DIRS = {"shared/native", "fighters/native", "skins/active"}  # engine (at the freeze), loader logs, loader copy


def skip_file(rel):
    name = rel.rsplit("/", 1)[-1]
    return name == "desktop.ini" or rel.startswith("shared/assets.lpkg") or rel.startswith("shared/.assets")


ENGINE_SRC = MODS / "shared" / "native" / "donor_bt10_111"
ENGINE_OUT = WORK / "engine" / "src"


def pairs(engine=False):
    """(source file, copy) for everything this migration keeps."""
    if engine:
        for f in sorted(ENGINE_SRC.iterdir()):
            if f.is_file() and f.suffix.lower() not in (".lib", ".exp"):
                yield f, ENGINE_OUT / f.name
    for mid in FULL:
        for f in sorted((MODS / mid).rglob("*")):
            rel = f.relative_to(MODS).as_posix()
            if f.is_file() and not skip_file(rel) and not any(rel.startswith(d + "/") for d in SKIP_DIRS):
                yield f, OUT / rel
    for mid in SMALL:
        root = MODS / mid
        if not root.is_dir():
            print("MISSING", root)
            continue
        if (root / "mod.json").exists():
            yield root / "mod.json", OUT / mid / "mod.json"
        for sub in ("data", "compiled"):
            for f in sorted((root / sub).rglob("*")) if (root / sub).is_dir() else []:
                if f.is_file():
                    yield f, OUT / f.relative_to(MODS)
    for mid in TO_TEST_MODS:
        for f in sorted((MODS / mid).rglob("*")):
            if f.is_file() and f.name != "desktop.ini":
                yield f, TEST_MODS / f.relative_to(MODS)
    cache = GAME / "modloader" / "cache"
    for f in sorted(cache.rglob("*")):
        rel = f.relative_to(cache)
        if f.is_file() and rel.parts[0] in ("overrides", "runtime", "runtime.bin", "runtime.json"):
            yield f, WORK / "source" / "loader_cache_frozen" / rel
    for name in ("dd2_modloader.cpp", "retail_fragment_english_all.h", "card_text_markup.h"):
        yield GAME / "modloader" / "native" / name, WORK / "engine" / "loader_ref" / name


def sha(p):
    if p.stat().st_size > BIG:
        return "-"
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def same(a, b):
    if not b.exists() or a.stat().st_size != b.stat().st_size:
        return False
    return sha(a) == sha(b) if a.stat().st_size <= BIG else int(a.stat().st_mtime) == int(b.stat().st_mtime)


def main(mode, engine):
    bad = rows = copied = 0
    lines = []
    copies = set()
    for src, dst in pairs(engine):
        copies.add(dst)
        rows += 1
        if same(src, dst):
            pass
        elif mode == "copy":
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1
            assert same(src, dst), dst
        else:
            bad += 1
            print("DIFF", src)
        if mode == "copy":
            lines.append(f"{src.relative_to(GAME).as_posix()}\t{src.stat().st_size}\t{sha(src)}")
    roots = [OUT, WORK / "source" / "loader_cache_frozen", WORK / "engine" / "loader_ref"] + [TEST_MODS / m for m in TO_TEST_MODS] + ([ENGINE_OUT] if engine else [])
    for extra in sorted(f for r in roots for f in r.rglob("*") if f.is_file() and f not in copies):
        bad += 1
        print("EXTRA (gone from the original)", extra)  # never deleted here: look first
    if mode == "copy":
        MANIFEST.write_text("path\tsize\tsha256\n" + "\n".join(lines) + "\n", encoding="utf-8")
    print(f"{mode}: {rows} files, {copied} copied, {bad} different")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ("copy", "check") else "check", "--engine" in sys.argv))
