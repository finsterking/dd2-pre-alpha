"""carddb cache staleness (gfix-engine-5, 2026-11-22; gfix-checker-4 found the plain cache from 11-18 being read on 11-22):
a plain / overlay cache is rebuilt when any of its sources (loader runtime rows, installed mods' cards.json, overlay mods'
compiled rows + texts) is newer than the cache file.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_carddb_stale_20261122
"""
import os
import pickle
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from vgsim import carddb


class CacheStale(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.cache = self.tmp / "carddb.pkl"
        self.src = self.tmp / "ability_rows.bin"
        self.src.write_bytes(b"x")
        with open(self.cache, "wb") as f:
            pickle.dump({"version": carddb.CACHE_VERSION, "tag": "cached"}, f)
        old = time.time() - 100
        os.utime(self.src, (old, old))                    # source older than the cache

    def _load(self):
        with mock.patch.object(carddb, "CACHE", self.cache), mock.patch.object(carddb, "POOL", ""), \
                mock.patch.object(carddb, "_DB", None), \
                mock.patch.object(carddb, "cache_sources", return_value=[self.src]), \
                mock.patch.object(carddb, "build_db", return_value={"tag": "rebuilt"}):
            return carddb.load_db()["tag"]

    def test_fresh_cache_is_used(self):
        self.assertEqual(self._load(), "cached")

    def test_newer_source_rebuilds(self):
        new = time.time() + 100
        os.utime(self.src, (new, new))
        self.assertEqual(self._load(), "rebuilt")

    def test_sources_cover_runtime_and_installed_mods(self):
        srcs = [str(p) for p in carddb.cache_sources()]
        self.assertTrue(any(s.endswith(str(Path("runtime") / "ability_rows.bin")) for s in srcs))
        self.assertTrue(any(s.endswith(str(Path("data") / "cards.json")) for s in srcs))


if __name__ == "__main__":
    unittest.main()
