"""Tester-pack switches (user 2026-11-18): tick which DLCs go into the test game, like Steam DLC: a set or the RP fighters
that is off (or not there) simply is not in the game, the rest stays the author's package as it is.

Acts only on I:\\Dear Days 2 Author, from the install folder (his package + our tester pack extracted into it). The choices are
saved in that folder's data/addon/switches.json (read by addon_install.apply_switches). Install runs install-addon.exe with
the sandbox save unless "real save" is picked. Online: only people with the same ticks match (the fingerprint differs).
"""
import json
import os
import subprocess
import tkinter as tk
from tkinter import messagebox

GAME = r"I:\Dear Days 2 Author"
PACKS = r"I:\Dear Days 2 Author Package\Tester Pack"
# the newest "Install - <author version> + Tester Pack <ours>" folder (user: folder names say the version)
MINE = os.path.join(PACKS, "Tristen's Install")   # 2026-11-22: the -T install lives here (was: newest of any install folder)
INSTALL = max((os.path.join(MINE, d) for d in os.listdir(MINE) if d.startswith("Install - ")), key=os.path.getmtime,
              default=os.path.join(PACKS, "Install"))
SANDBOX = os.path.join(GAME, "_sandbox_profile")
SWITCHES = os.path.join(INSTALL, "data", "addon", "switches.json")
ADDON = os.path.join(INSTALL, "data", "addon", "addon.json")
DLC_RP = os.path.join(INSTALL, "data", "addon", "dlc_rp", "dlc.json")


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def main():
    addon = load(ADDON, None)
    if not addon:
        messagebox.showerror("Tester switches", f"No tester pack in\n{INSTALL}")
        return
    sw = load(SWITCHES, {})
    root = tk.Tk()
    root.title(f"Tester pack {addon['version']} switches")
    tk.Label(root, text=f"Tester pack {addon['version']} for {addon['for_author_version']}  ->  {GAME}",
             font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=(10, 4))
    box = tk.LabelFrame(root, text="Sets (off = not in the game)")
    box.pack(fill="x", padx=12, pady=4)
    counts = {}
    for c in addon["cards"]:
        counts[c.get("set")] = counts.get(c.get("set"), 0) + 1
    ticks = {}
    for i, s in enumerate(addon.get("sets", [])):
        ticks[s] = tk.BooleanVar(value=s not in sw.get("off_sets", []))
        tk.Checkbutton(box, text=f"{s}  ({counts.get(s, 0)} cards)", variable=ticks[s]).grid(row=i // 2, column=i % 2, sticky="w", padx=6)
    fbox = tk.LabelFrame(root, text="Fighters (always after the author's)")
    fbox.pack(fill="x", padx=12, pady=4)
    rp_there = os.path.exists(DLC_RP)
    rp = tk.BooleanVar(value=rp_there and sw.get("rp", True))
    tk.Checkbutton(fbox, text="RP fighters: Matt, Tristen, Hao, Harvey" + ("" if rp_there else "  (DLC not extracted here)"),
                   variable=rp, state="normal" if rp_there else "disabled").pack(anchor="w", padx=6)
    sbox = tk.LabelFrame(root, text="Save")
    sbox.pack(fill="x", padx=12, pady=4)
    real = tk.BooleanVar(value=False)       # never remembered: the real save only when picked this time
    tk.Radiobutton(sbox, text="Sandbox save (test copy)", variable=real, value=False).pack(anchor="w", padx=6)
    tk.Radiobutton(sbox, text="My real save (Saved Games\\VGDD2)", variable=real, value=True).pack(anchor="w", padx=6)

    def save_choices():
        # RP greyed out (DLC not extracted yet): keep the earlier choice, never record an "off" the user did not pick
        data = {"off_sets": [s for s, v in ticks.items() if not v.get()], "rp": bool(rp.get()) if rp_there else sw.get("rp", True)}
        with open(SWITCHES, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
        return data

    def install():
        data = save_choices()
        if real.get() and not messagebox.askyesno("Real save", "Install with your REAL save (Saved Games\\VGDD2)?"):
            return
        env = dict(os.environ)
        args = [os.path.join(INSTALL, "install-addon.exe"), "install", "--game", GAME]
        if not real.get():
            env["USERPROFILE"] = SANDBOX
            args += ["--save-dir", os.path.join(SANDBOX, "Saved Games", "VGDD2", "SAVELOAD")]
        # own console window: the install prints its progress there and waits for a key at the end
        subprocess.Popen(["cmd.exe", "/c", subprocess.list2cmdline(args) + " & pause"], cwd=INSTALL, env=env,
                         creationflags=subprocess.CREATE_NEW_CONSOLE)
        status.set(f"Installing: {len(data['off_sets'])} set(s) off, RP fighters {'on' if data['rp'] else 'off'} (see the console)")

    row = tk.Frame(root)
    row.pack(fill="x", padx=12, pady=8)
    tk.Button(row, text="Save choices", command=lambda: (save_choices(), status.set("Saved."))).pack(side="left")
    tk.Button(row, text="Install", command=install, width=12).pack(side="right")
    status = tk.StringVar(value="A set switched on/off makes the next install a full one (16 min); same ticks = in place.")
    tk.Label(root, textvariable=status, fg="#555").pack(anchor="w", padx=12, pady=(0, 10))
    root.mainloop()


if __name__ == "__main__":
    main()
