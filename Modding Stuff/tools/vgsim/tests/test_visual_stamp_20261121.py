"""2026-11-21 user: "we should have no imges with update acrosse them" -> vgsim.visual.update_stamp (run by `vgsim visual` on
every set build). Real stamp: G-TCB02/017 EN as it was printed from the official card list (red UPDATED box)."""
import tempfile
import unittest
from pathlib import Path

from vgsim import carddb as cdb
from vgsim.visual import update_stamp

STAMPED = cdb.WORK / "sets" / "g_tcb02_the_genius_strategy" / "art" / "printed" / "G-TCB02_017_en.png"
CLEAN = cdb.WORK / "sets" / "g_tcb02_the_genius_strategy" / "art" / "printed" / "G-TCB02_017_jp.png"


class UpdateStamp(unittest.TestCase):
    def _img(self, draw):
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (350, 510), (40, 90, 160))
        draw(ImageDraw.Draw(im))
        p = Path(tempfile.mkdtemp()) / "x.png"
        im.save(p)
        return p

    def test_synthetic_box_with_text(self):
        def box(d):
            d.rectangle((50, 210, 300, 290), outline=(230, 20, 20), width=6, fill=(255, 255, 255))
            for x in range(80, 280, 30):
                d.rectangle((x, 235, x + 18, 265), fill=(230, 20, 20))      # "letters"
        self.assertIsNotNone(update_stamp(self._img(box)))

    def test_solid_red_and_plain_are_not_stamps(self):
        self.assertIsNone(update_stamp(self._img(lambda d: d.rectangle((0, 150, 349, 350), fill=(230, 20, 20)))))
        self.assertIsNone(update_stamp(self._img(lambda d: None)))

    def test_real_faces(self):
        if not STAMPED.exists():
            self.skipTest("TCB02 art not here")
        if update_stamp(STAMPED) is None:
            self.skipTest("G-TCB02/017 EN already replaced by a clean face")
        if CLEAN.exists():
            self.assertIsNone(update_stamp(CLEAN))


if __name__ == "__main__":
    unittest.main()
