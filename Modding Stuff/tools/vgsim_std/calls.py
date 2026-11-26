"""calls.py ADDR ... : a function reduced to its calls, compares, immediates and branches (reads the f_*.txt of ctx.py)."""
import sys, re, os, subprocess
S = os.path.dirname(os.path.abspath(__file__))
for a in sys.argv[1:]:
    addr = int(a, 16); p = os.path.join(S, "f_%x.txt" % addr)
    if not os.path.exists(p): subprocess.run([sys.executable, "-E", "-X", "utf8", os.path.join(S, "ctx.py"), a + ":0:0"], capture_output=True)
    print("==", a)
    for l in open(p, encoding="utf-8", errors="replace"):
        l = l.strip()
        if re.search(r"game_alloc|bad alloc|std::exception|sub_140602800|__security|memcpy|memset|card_ref_init|query_init|sub_1403a4", l): continue
        if re.search(r"call |cmp |test \w+, (?!r)|, 0x[0-9a-f]+$|, \d+$|^loc_|^; case|\bj[a-z]+ |ret$|\+ 0x[0-9a-f]{2,}\]", l) and not re.search(r"\[r(sp|bp) [+-]|g_game|lea r\w+, \[r\w+ \+ 0x(6b0|d80|260)\]", l):
            l = re.sub(r"\s{2,};", " ;", l); print(" ", l[3:] if l.startswith("140") else l)
