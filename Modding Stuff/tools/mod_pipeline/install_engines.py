"""Install engines built by build_engines.ps1 into the mods and pin them in the loader's header (the loader itself is
rebuilt by quick_install.py / install_presets.ps1). The game must be closed.

python -E install_engines.py ENGINE_DIR "what changed, for the header comment"
"""
import hashlib
import shutil
import sys
from pathlib import Path

GAME = Path(__file__).resolve().parents[3]


def main():
    source, why = Path(sys.argv[1]), sys.argv[2]
    shas = {}
    for variant, mod in (("core", "shared"), ("fighters", "fighters")):
        target = GAME / "mods" / mod / "native" / "dinput8_test.dll"
        shutil.copyfile(source / variant / "dinput8.dll", target)
        shas[variant] = hashlib.sha256(target.read_bytes()).hexdigest()
    (GAME / "modloader" / "native" / "donor_bt10_111_engines.h").write_text(
        "#pragma once\n#include <string_view>\n// Generated from the staged, approved engine variants: built from "
        f"mods/shared/native/donor_bt10_111\n// with /Brepro (core with DD2_DISABLE_FIGHTERS). {why}\n"
        f'constexpr std::string_view kDonorBT1011CoreEngineSha = "{shas["core"]}";\n'
        f'constexpr std::string_view kDonorBT1011FightersEngineSha = "{shas["fighters"]}";\n', encoding="utf-8")
    print(f"engines core {shas['core'][:16]} fighters {shas['fighters'][:16]}")


if __name__ == "__main__":
    main()
