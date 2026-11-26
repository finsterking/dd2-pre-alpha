"""install-addon.exe for testers without Python: addon_install.py frozen by PyInstaller with Python 3.13 (the author's
install.exe is 3.13 too) and Pillow. The author's installer is NOT frozen in: the exe imports it from the package's source/
folder at run time, so it follows the author's version. Their modules' own imports are bundled as hidden imports.

python -E -X utf8 make_addon_exe.py AUTHOR_PACKAGE_DIR      -> output/addon/exe/install-addon.exe
Needs output/addon/exe_venv (Python 3.13 venv with pyinstaller + pillow):
  <Python313>/python.exe -m venv output/addon/exe_venv && output/addon/exe_venv/Scripts/python.exe -m pip install pyinstaller pillow
"""
import ast
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "output" / "addon"
VENV_PY = OUT / "exe_venv" / "Scripts" / "python.exe"
NOT_SHIPPED = {"numpy", "fankit"}      # fanchars.py: numpy only for DD1 conversion, fankit only for kit fighters (not installer paths)


def their_imports(source: Path):
    # ours (addon_install / addon_textures) may sit in a source/ the add-on was extracted into: always bundled (1.8.0's exe
    # left addon_textures out: "No module named 'addon_textures'")
    local = {f.stem for f in source.glob("*.py") if not f.stem.startswith("addon_")}
    mods = set()
    for f in (x for x in source.glob("*.py") if x.stem in local):
        for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Import):
                mods |= {a.name for a in n.names}
            elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
                mods.add(n.module)
    return sorted(m for m in mods if m.split(".")[0] not in local | NOT_SHIPPED), sorted(local)


def main():
    source = Path(sys.argv[1]).resolve() / "source"
    hidden, local = their_imports(source)
    work = OUT / "exe"
    cmd = [str(VENV_PY), "-m", "PyInstaller", "--onefile", "--console", "--noconfirm", "--clean", "--name", "install-addon",
           "--distpath", str(work), "--workpath", str(work / "build"), "--specpath", str(work / "build"),
           "--collect-submodules", "PIL",
           "--collect-all", "soundfile", "--hidden-import", "soundfile"]   # 1.8.9: FLAC voices (libsndfile DLL comes with it)
    for m in hidden:
        cmd += ["--hidden-import", m]
    for m in local:                       # theirs come from source/ on disk at run time, never from the bundle
        cmd += ["--exclude-module", m]
    cmd.append(str(HERE / "addon_install.py"))
    subprocess.run(cmd, check=True)
    exe = work / "install-addon.exe"
    print(f"{exe} ({exe.stat().st_size / 1e6:.1f} MB), hidden imports: {', '.join(hidden)}")


if __name__ == "__main__":
    main()
