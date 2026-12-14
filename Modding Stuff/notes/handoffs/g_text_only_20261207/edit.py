import sys
def edit(p, old, new):
    raw = open(p, "rb").read()
    crlf = b"\r\n" in raw
    s = raw.decode("utf8").replace("\r\n", "\n")
    assert s.count(old) == 1, (p, old[:70], s.count(old))
    s = s.replace(old, new)
    if crlf: s = s.replace("\n", "\r\n")
    open(p, "wb").write(s.encode("utf8"))
