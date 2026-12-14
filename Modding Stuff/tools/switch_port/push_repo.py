"""Snapshot the Switch port into the private GitHub repo finsterking/dd2-mod-switch-port.
Own git dir (H:/dd2-mod-switch-port.git) on the Modding Stuff tree, so the main repo is untouched.
Source only: switch_codemod (no .bak / deploy builds / exlaunch's own .git), tools/switch_port (no .exe), the Switch notes.
No game data, keys, dumps or built files.  python -X utf8 push_repo.py [--dry] [-m MESSAGE]"""
import argparse, subprocess, sys
from pathlib import Path

MS = Path(__file__).resolve().parents[2]
GIT_DIR = Path(r'H:/dd2-mod-switch-port.git')
GIT = r'C:/Program Files/Git/cmd/git.exe'
REMOTE = 'https://github.com/finsterking/dd2-mod-switch-port.git'
ROOTS = ['switch_codemod', 'tools/switch_port']
EXTRA = ['notes/tools_ports/switch_port_check_20261110.md', 'notes/tools_ports/SWITCH_REPO_README.md']
SKIP_DIRS = {'.git', 'deploy', '__pycache__'}
SKIP_EXT = {'.bak', '.exe', '.elf', '.nso', '.pyc'}


def files():
    out = []
    for r in ROOTS:
        for p in (MS / r).rglob('*'):
            rel = p.relative_to(MS)
            if p.is_file() and not SKIP_DIRS & set(rel.parts) and p.suffix.lower() not in SKIP_EXT and p.name != 'subsdk9':
                assert p.stat().st_size <= 2_000_000, f'too big for a source repo: {rel}'
                out.append(rel.as_posix())
    return sorted(out + [e for e in EXTRA if (MS / e).is_file()])


def git(*a, inp=None):
    return subprocess.run([GIT, f'--git-dir={GIT_DIR}', f'--work-tree={MS}', *a], input=inp, text=True,
                          check=True, capture_output=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('-m', default='snapshot')
    a = ap.parse_args()
    fs = files()
    if a.dry:
        print('\n'.join(fs), f'\n{len(fs)} files')
        return
    if not GIT_DIR.exists():
        subprocess.run([GIT, 'init', '--bare', '-b', 'main', str(GIT_DIR)], check=True)
        git('config', 'core.bare', 'false')
        git('config', 'user.name', 'Finster')
        git('config', 'user.email', 'finsterking@users.noreply.github.com')
        git('remote', 'add', 'origin', REMOTE)
    git('read-tree', '--empty')
    # -z: Windows text mode turns \n into \r\n and update-index then skips every path without an error
    git('update-index', '--add', '-z', '--stdin', inp='\0'.join(fs) + '\0')
    # the repo's front page: the notes README, stored at the root without a file in the Modding Stuff root
    blob = git('hash-object', '-w', str(MS / EXTRA[1])).strip()
    git('update-index', '--add', '--cacheinfo', f'100644,{blob},README.md')
    try:
        print(git('commit', '-m', a.m + '\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'))
    except subprocess.CalledProcessError as e:   # "nothing to commit": still push
        print(e.stdout or e.stderr)
    print(git('push', '-u', 'origin', 'main'))
    print(f'{len(fs)} files pushed to {REMOTE}')


if __name__ == '__main__':
    sys.exit(main())
