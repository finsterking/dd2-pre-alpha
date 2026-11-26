"""Modules the author's source/ imports but does not ship (DZ-BT12.1.3: combos, deckread), taken from THEIR install.exe
(PyInstaller, Python 3.13) as sourceless .pyc files. Their install.exe has them built in, but install-addon.exe imports the
author's installer from source/ on disk and stopped at "import combos" (cpus.script_bytes, {{COMBOS}} in brain.lua).
make_tester_addon.py copies the .pyc files into the add-on's source/ (only for modules missing there); our exe is 3.13 too.
Run with the exe venv's Python 3.13 (it has PyInstaller):

output/addon/exe_venv/Scripts/python.exe -E -X utf8 author_missing_modules.py AUTHOR_PACKAGE_DIR   -> output/addon/author_pyc/
"""
import ast
import dis
import glob
import importlib._bootstrap_external as be
import os
import shutil
import sys
from pathlib import Path

from PyInstaller.archive.readers import CArchiveReader

OUT = Path(__file__).resolve().parents[2] / "output" / "addon" / "author_pyc"


def missing(source: Path, bundled):
    local = {Path(f).stem for f in glob.glob(str(source / "*.py"))}
    imps = set()
    for f in glob.glob(str(source / "*.py")):
        for n in ast.walk(ast.parse(Path(f).read_text(encoding="utf-8"))):
            if isinstance(n, ast.Import):
                imps |= {a.name.split(".")[0] for a in n.names}
            elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
                imps.add(n.module.split(".")[0])
    # their own top-level modules only (one .py each in the exe, a "Combos from fights"-style module, not a package)
    return sorted(m for m in imps - local - set(sys.stdlib_module_names) if m in bundled and not bundled[m][0])


def main():
    assert sys.version_info[:2] == (3, 13), "run with output/addon/exe_venv (Python 3.13, as install-addon.exe and theirs)"
    author = Path(sys.argv[1]).resolve()
    pyz = CArchiveReader(str(author / "install.exe")).open_embedded_archive("PYZ.pyz")
    bundled = {k: (v[0] in (2, 3), v) for k, v in pyz.toc.items()}     # typecode 2/3 = package / namespace
    third_party = {"PIL", "etcpak", "fankit", "numpy", "openpyxl"}       # libraries / dev tools, not installer modules
    #                                                                      (openpyxl: rankmeta's xlsx export, not used by deckbook.lua_table)
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    local = {Path(f).stem for f in glob.glob(str(author / "source" / "*.py"))}
    todo, done = [m for m in missing(author / "source", bundled) if m not in third_party], set()
    while todo:                                   # and what those import (combos -> study)
        name = todo.pop()
        if name in done:
            continue
        done.add(name)
        code = pyz.extract(name)
        code = code[1] if isinstance(code, tuple) else code
        (OUT / f"{name}.pyc").write_bytes(be._code_to_timestamp_pyc(code, 0, 0))
        print(f"{name}.pyc <- their install.exe ({code.co_filename})")
        for c in [code] + [k for k in code.co_consts if hasattr(k, "co_code")]:
            for ins in dis.get_instructions(c):
                m = str(ins.argval).split(".")[0] if ins.opname == "IMPORT_NAME" else None
                if m and m in bundled and not bundled[m][0] and m not in local | done | third_party | set(sys.stdlib_module_names):
                    todo.append(m)


if __name__ == "__main__":
    main()
