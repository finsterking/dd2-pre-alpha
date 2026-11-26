"""vgsim.super_ai: the printf subset, and the emulated DLL writer agreeing with super_tags' static tables.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_super_ai
"""
import unittest

from vgsim import super_ai as S
from vgsim import super_tags as T


class Printf(unittest.TestCase):
    def test_subset(self):
        mem = {0x10: "abc"}
        args = iter([3, 0x10, 0xFFFFFFFF, 7, 2, 0x10])
        out = S._vsprintf(lambda p, n: mem[p][:n] if n is not None else mem[p], "%u,\"%s\",%d,%02x,%.*s%%", args)
        self.assertEqual(out, '3,"abc",-1,07,ab%')


@unittest.skipUnless(T.DLL.exists(), "no Super DLL copy")
class Writer(unittest.TestCase):
    def test_card_rows_carry_the_static_tags(self):
        try:
            inp = S.super_inputs()
        except Exception as e:                      # noqa: BLE001 - no Super install / cache on this machine
            self.skipTest(f"no Super card inputs: {e}")
        cards, _bad, _names = T.extract()
        emu = S.DllEmu()
        ids = [1, 5, 11191]
        for i in ids:
            emu.put_card(i, *inp[i])
        text, rows = emu.chunk(ids)
        self.assertEqual(rows, 3)
        self.assertIn("AG_On = true", text)
        self.assertTrue(text.rstrip().endswith("AF_DeckFix()"))
        for i in ids:
            line = next(x for x in text.splitlines() if x.startswith("{%d," % i))
            pos = 0
            for piece in filter(None, cards[i]["text"]):       # each static piece, in the DLL's order
                k = line.find(piece, pos)
                self.assertGreaterEqual(k, 0, (i, piece, line))
                pos = k + len(piece)
            self.assertIn(f"cpid={cards[i]['cpid']}", line)


if __name__ == "__main__":
    unittest.main()
