"""Push a source + notes snapshot of the workbench to the private GitHub repo dd2-pre-alpha.

    python push_pre_alpha.py --dry     list what would go up (counts, size, held-back files)
    python push_pre_alpha.py           commit the snapshot and push it
    python push_pre_alpha.py --art     the same plus art / voices / textures as Git LFS (needs an LFS budget on GitHub)

Own git dir (GIT_DIR below) on the same work tree: the main repo's .git, index and branches are never touched.
Allowlist only: chosen folders, text/source file types, <= MAX_BYTES each. Never: the author's files (DZ standard
sets, mods/shared, donor / author folders), game data, builds, caches. Engine source IS in (user 2026-12-14), and so
are our art / voices / textures with --art (LFS_EXTS, as Git LFS objects, <= MAX_LFS_BYTES each).
Any file with a token / key pattern or the owner's e-mail is held back and listed.
"""
import os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
GIT_DIR = r"H:\dd2-pre-alpha.git\.git"
GIT = r"C:\Program Files\Git\cmd\git.exe"   # bare `git` in PowerShell = devkitPro msys2, which has no git-lfs
REMOTE = "https://github.com/finsterking/dd2-pre-alpha.git"
MAX_BYTES = 2_000_000
# user 2026-12-14 "Yes, add them": art / voices / textures go up as Git LFS objects. Opt-in (--art): GitHub refused
# 8.8 GB on 2026-12-14 ("exceeded its LFS budget"), and a refused LFS push must not stop the code backups.
LFS_EXTS = {".png", ".wav", ".ora", ".jpg", ".webp", ".tpc", ".bin", ".bla", ".tbb", ".mbb", ".gtx"} if "--art" in sys.argv else set()
MAX_LFS_BYTES = 100_000_000
LFS_RULES = "".join("*." + "".join(f"[{c}{c.upper()}]" for c in e[1:]) + " filter=lfs diff=lfs merge=lfs -text\n"
                    for e in sorted(LFS_EXTS))

INCLUDE_DIRS = ("Modding Stuff/tools/", "Modding Stuff/notes/", "Modding Stuff/sets/", "Modding Stuff/decks/",
                "Modding Stuff/source/", "modloader/", "mods/",   # source/ = our mods/ copy since the 2026-12-02 cut-over
                # user 2026-12-14 "just want the project backed up": engine source too (private repo)
                "Modding Stuff/engine/", "Modding Stuff/switch_codemod/", "Modding Stuff/packs/",
                "Modding Stuff/agent_mail/", "Modding Stuff/vgsim_reports/")
INCLUDE_FILES = {".gitignore", ".gitattributes", "Start-Set-Mods.cmd", ".claude/launch.json"}
EXTS = {".py", ".pyw", ".ps1", ".psm1", ".cmd", ".bat", ".sh", ".c", ".h", ".def", ".lua", ".md", ".txt", ".json",
        ".toml", ".yml", ".yaml", ".tsv", ".csv", ".patch", ".ini", ".cpp", ".hpp", ".mk", ".ld", ".asm", ".html"}
# author's work + bulky / private stuff, matched per path segment
EXCLUDE_PREFIXES = ("mods/dz", "mods/shared/", "mods/skins/", "Modding Stuff/sets/dz", "Modding Stuff/sets/author",
                    "modloader/presets/", "modloader/backups/", "modloader/cache/", "Modding Stuff/tools/runs",
                    # the same rules for the cut-over copy
                    "Modding Stuff/source/mods/dz", "Modding Stuff/source/mods/shared/", "Modding Stuff/source/mods/skins/",
                    "Modding Stuff/source/loader_cache_frozen/", "Modding Stuff/switch_codemod/exlaunch/")
EXCLUDE_SEGMENTS = re.compile(r"^(author.*|donor(?!_modtool$).*|__pycache__|graphify-out|bench_.*|_old|native)$", re.I)
SECRET = re.compile(rb"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}"
                    rb"|-----BEGIN [A-Z ]*PRIVATE KEY|finsterking[@](?!users[.]noreply)", re.I)  # [@] / [.]: so this file doesn't match itself


def git(*args, **kw):
    return subprocess.run([GIT, "--literal-pathspecs", "--git-dir", GIT_DIR, "--work-tree", ROOT, *args],
                          cwd=ROOT, check=True, **kw)


def limit(f):
    return MAX_LFS_BYTES if os.path.splitext(f)[1].lower() in LFS_EXTS else MAX_BYTES


def pick():
    out = subprocess.run([GIT, "-C", ROOT, "ls-files", "-co", "--exclude-standard", "-z"],
                         capture_output=True, check=True).stdout.decode("utf-8", "replace")
    keep, held = [], []
    for f in filter(None, out.split("\0")):
        if not (f in INCLUDE_FILES or f.startswith(INCLUDE_DIRS) or (f.startswith("Modding Stuff/") and f.count("/") == 1)):
            continue
        if f.startswith(EXCLUDE_PREFIXES) or any(EXCLUDE_SEGMENTS.match(s) for s in f.split("/")[:-1]):
            continue
        if f not in INCLUDE_FILES and os.path.splitext(f)[1].lower() not in EXTS | LFS_EXTS:
            continue
        p = os.path.join(ROOT, f)
        try:
            if os.path.getsize(p) > limit(f):
                continue
            with open(p, "rb") as fh:
                if SECRET.search(fh.read()):
                    held.append(f)
                    continue
        except OSError:
            continue
        keep.append(f)
    # self-check: nothing the rules forbid slipped through
    assert all(not f.startswith(EXCLUDE_PREFIXES) and os.path.getsize(os.path.join(ROOT, f)) <= limit(f) for f in keep)
    return keep, held


def main():
    keep, held = pick()
    size = sum(os.path.getsize(os.path.join(ROOT, f)) for f in keep)
    tops = {}
    for f in keep:
        t = "/".join(f.split("/")[:3 if f.startswith("Modding Stuff/") else 2])
        tops[t] = tops.get(t, 0) + 1
    lfs = sum(os.path.getsize(os.path.join(ROOT, f)) for f in keep if limit(f) == MAX_LFS_BYTES)
    print(f"{len(keep)} files, {size / 1e6:.1f} MB ({lfs / 1e6:.1f} MB of it Git LFS); "
          f"held back (secret / e-mail pattern): {len(held)}")
    for f in held:
        print("  HELD", f)
    if "--dry" in sys.argv:
        for t, n in sorted(tops.items(), key=lambda x: -x[1])[:40]:
            print(f"{n:6d} {t}")
        return
    if not os.path.isdir(GIT_DIR):
        subprocess.run([GIT, "--git-dir", GIT_DIR, "init", "-q", "-b", "main"], check=True)
    if "origin" not in git("remote", capture_output=True, text=True).stdout.split():
        git("remote", "add", "origin", REMOTE)
    # LFS rules live in this git dir only (the main repo's .gitattributes stays `* -text`)
    os.makedirs(os.path.join(GIT_DIR, "info"), exist_ok=True)
    with open(os.path.join(GIT_DIR, "info", "attributes"), "w", newline="\n") as fh:
        fh.write(LFS_RULES)
    # fresh index + exact paths: `git add` with 12k pathspecs walks the whole 160 GB tree and never finishes
    # shortcut: every run re-hashes all LFS files (~9 GB read), keep the index between runs if that gets slow
    git("read-tree", "--empty")
    git("update-index", "--add", "-z", "--stdin", input="\0".join(keep).encode("utf-8"))
    # the committed .gitattributes carries the LFS rules too, so a clone of the backup restores real files
    if LFS_RULES:
        with open(os.path.join(ROOT, ".gitattributes"), "rb") as fh:
            attrs = fh.read().rstrip(b"\n") + b"\n" + LFS_RULES.encode()
        sha = git("hash-object", "-w", "--no-filters", "--stdin", input=attrs, capture_output=True).stdout.decode().strip()
        git("update-index", "--add", "--cacheinfo", f"100644,{sha},.gitattributes")
    # self-check: art went in as LFS pointers, never as raw blobs in the git history
    first_lfs = next((f for f in keep if limit(f) == MAX_LFS_BYTES), None)
    if first_lfs:
        blob = git("cat-file", "-p", ":" + first_lfs, capture_output=True).stdout
        assert blob.startswith(b"version https://git-lfs"), f"{first_lfs} is not an LFS pointer: nothing committed"
    if subprocess.run([GIT, "--git-dir", GIT_DIR, "--work-tree", ROOT, "diff", "--cached", "--quiet"],
                      cwd=ROOT).returncode == 0:
        print("no changes since the last snapshot")
    else:
        git("-c", "user.name=Finster", "-c", "user.email=finsterking@users.noreply.github.com",
            "commit", "-q", "-m", "snapshot: tools, notes, set data" + (", art" if LFS_EXTS else ""))
    # always push, so a rerun finishes an upload that died partway (both are no-ops when up to date)
    if LFS_EXTS:
        git("lfs", "push", "origin", "main")   # upload the LFS objects first: GitHub refuses pointers it has no object for
    git("push", "-u", "origin", "main")


if __name__ == "__main__":
    main()
