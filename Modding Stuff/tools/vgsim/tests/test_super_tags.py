"""vgsim.super_tags: blob decoder grammar + table bases checked against the DLL's own binary-search constants.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_super_tags
"""
import unittest
from pathlib import Path

from vgsim import super_tags as S

NAMES = [None, "ax", "ay", "pa", "pb", "bn", "at", "st", "zs", "vr", "bk", "sw", "cv", "sp", "vg", "vx", "vb", "oq",
         "og", "bw", "vh", "vv", "sa", "an", "bp"]


FIX54 = Path(r"F:\DD2 Super Mod Data\changelog\FIX54_patch_20261202\dinput8_FIX54.dll")  # 12-02 DLL, tables moved


class SuperTags(unittest.TestCase):
    def test_decode_blob_grammar(self):
        blob = bytes([
            1, 1, 3, 2, 7, 0x81, 0x01,  # ax={[3]={7,129}}
            3, 5,  # pa=5
            5, 2, 1, 4, 0,  # bn={{4},{}}
            0xf, 3, 2, 3, 0,  # vx={1,-2,0}
            0xe, 1, 9, 1, 1, 6, 2, 3, 4,  # vg={[9]={{{6,2,-2,2}}}}
            0x19, 3, ord("R"), ord("P"), ord("="),  # pm="RP="
        ])
        text, vals, ok = S.decode_blob(blob, NAMES)
        self.assertTrue(ok)
        self.assertEqual(text, ',ax={[3]={7,129}},pa=5,bn={{4},{}},vx={1,-2,0},vg={[9]={{{6,2,-2,2}}}},pm="RP="')
        self.assertEqual(vals["vx"], [1, -2, 0])

    def test_bad_opcode_stops(self):
        self.assertFalse(S.decode_blob(bytes([0x1a, 1]), NAMES)[2])

    @unittest.skipUnless(S.DLL.exists(), "no Super DLL copy")
    def test_table_bases_match_dll(self):
        img = S.Image(S.DLL)
        self.assertEqual(img.u("<I", S.T1 + (0x178b // 2) * 0x50)[0], 0x2bb7)  # first probe of the DLL's T1 search
        self.assertEqual(img.u("<I", S.D_IDS + (0x1da6 // 2) * 4)[0], 0x37ca)  # first probe of its blob D search
        names = [img.cstr(img.u("<Q", S.TAG_NAMES + 8 * k)[0]) for k in range(1, 0x1a)]
        self.assertEqual(names, NAMES[1:] + ["pm"])


    @unittest.skipUnless(S.DLL.exists(), "no Super DLL copy")
    def test_locate_finds_the_11_15_layout(self):
        img = S.Image(S.DLL)
        loc = S.locate(img)
        self.assertEqual((loc["T1"], loc["T2"], loc["T3"], loc["CPID"]),
                         ((S.T1, S.T1_N), (S.T2, S.T2_N), (S.T3, S.T3_N), (S.CPID, S.CPID_N)))
        self.assertEqual(loc["BLOBS"], S.BLOBS)
        self.assertEqual(loc["D"], (S.D_IDS, S.D_OFF, S.D_DATA, S.D_N))
        self.assertEqual(loc["TAG_NAMES"], S.TAG_NAMES)
        self.assertEqual(loc["ALIAS_SPAN"], 0x779e)
        a, n = loc["ALIAS"]  # any copy of the alias table will do, they are identical
        self.assertEqual((n, img.rd(a, 8 * n)), (S.ALIAS_N, img.rd(S.ALIAS, 8 * S.ALIAS_N)))

    @unittest.skipUnless(FIX54.exists(), "no FIX54 DLL")
    def test_fix54_decodes(self):
        cards, bad, names = S.extract(FIX54)
        self.assertEqual(bad, [])
        self.assertEqual(names[1:], NAMES[1:])
        self.assertGreater(len(cards), 28000)


if __name__ == "__main__":
    unittest.main()
