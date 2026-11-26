"""Small always-on-top window with a % bar for a preset build + install (user 2026-10-29: "a % gauge would be great").

Reads only folder counts, never writes anything:
  1. building   = preset folders in the staging folder / 2^(card mods)
  2. installing = preset folders in modloader\\presets.new / total (install_presets.ps1 copies them there first)
  3. ready      = presets.new gone, modloader\\presets complete and dinput8.dll newer than the staged manifest
pythonw preset_progress.pyw STAGING_FOLDER        (Preset Progress.cmd starts it for the current build)
"""
import sys
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk

GAME = Path(__file__).resolve().parents[2]
ML = GAME / "modloader"


def total_presets() -> int:
    mods = [p for p in (GAME / "mods").iterdir() if p.name != "shared" and (p / "mod.json").exists()]
    return 2 ** len(mods)


def count(folder: Path) -> int:
    try:
        return sum(1 for p in folder.iterdir() if p.is_dir())
    except OSError:
        return 0


def main():
    staging = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    total = total_presets()
    root = tk.Tk()
    root.title("Preset progress")
    root.attributes("-topmost", True)
    root.resizable(False, False)
    phase = tk.StringVar(value="starting")
    detail = tk.StringVar(value="")
    tk.Label(root, textvariable=phase, font=("Segoe UI", 12, "bold")).pack(padx=14, pady=(12, 4), anchor="w")
    bar = ttk.Progressbar(root, length=360, maximum=100)
    bar.pack(padx=14, pady=4)
    tk.Label(root, textvariable=detail, font=("Segoe UI", 10)).pack(padx=14, pady=(2, 12), anchor="w")
    history = []

    def tick():
        now = time.time()
        built = count(staging) if staging else 0
        new = ML / "presets.new"
        manifest = staging / "preset_manifest.json" if staging else None
        installed = manifest and manifest.exists() and count(ML / "presets") == total and \
            (ML / "preset_manifest.json").exists() and \
            (ML / "preset_manifest.json").stat().st_mtime >= manifest.stat().st_mtime
        old = ML / "presets.old_tmp"
        if new.exists():
            n = count(new)
            name, done, pct = "2/2  Installing into the game", n, 50 + 40 * n / total
        elif old.exists():                  # the swapped-out old presets are being deleted
            left = count(old)
            phase.set("2/2  Removing the old presets")
            bar["value"] = 90 + min(5, 5 * (1 - left / max(left, 128)))
            detail.set(f"{left} old presets left to delete")
            root.after(5000, tick)
            return
        elif installed and (GAME / "dinput8.dll").stat().st_mtime >= manifest.stat().st_mtime:
            phase.set("Ready - you can start the game")
            bar["value"] = 100
            detail.set(f"{total} presets installed")
            root.after(5000, tick)
            return
        elif installed:                     # presets swapped in; live preset + loader rebuild still running
            phase.set("2/2  Finishing: live preset + loader")
            bar["value"] = 97
            detail.set("about 1-3 min left")
            root.after(5000, tick)
            return
        else:
            name, done, pct = "1/2  Building presets", built, 50 * built / total
        history.append((now, pct))
        while len(history) > 40:
            history.pop(0)
        eta = ""
        if len(history) > 3 and history[-1][1] > history[0][1]:
            rate = (history[-1][1] - history[0][1]) / (history[-1][0] - history[0][0])
            eta = f"   about {max(1, round((100 - pct) / rate / 60))} min left"
        phase.set(name)
        bar["value"] = pct
        detail.set(f"{pct:.0f}%   ({done} of {total} presets){eta}")
        root.after(5000, tick)

    tick()
    root.mainloop()


if __name__ == "__main__":
    main()
