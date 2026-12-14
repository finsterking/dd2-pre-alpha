"""The Zeroth Dragons' hand rows live in tools/mod_pipeline/zeroth_rows.py (the sets' hand_encodings.py import them there);
this shim gives the forced tests (test_g_gaps_zeroth*_20261129.py) the same rows."""
import importlib.util
from pathlib import Path

_here = Path(__file__).resolve()
_p = next(p / "mod_pipeline" / "zeroth_rows.py" for p in (_here.parents[2], _here.parents[3] / "tools")
          if (p / "mod_pipeline" / "zeroth_rows.py").exists())      # main: tools/vgsim/tests; a bench: bench_X/vgsim/tests
_spec = importlib.util.spec_from_file_location("_zeroth_rows_src", _p)
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith("__")})
