"""vgsim.super_tags: blob decoder grammar + table bases checked against the DLL's own binary-search constants.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_super_tags
"""
import unittest

from vgsim import super_tags as S

NAMES = [None, "ax", "ay", "pa", "pb", "bn", "at", "st", "zs", "vr", "bk", "sw", "cv", "sp", "vg", "vx", "vb", "oq",
         "og", "bw", "vh", "vv", "sa", "an", "bp"]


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


if __name__ == "__main__":
    unittest.main()
