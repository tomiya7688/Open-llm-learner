# ストレージの空きの読取りと退避先の既定の判定（U505）の試験。
# {"責務":{"module":"read_free_bytes が読めない時に None を返し、spill_default が読めない時・少ない時に提案しないことを確かめる"},
#  "処理":["実在・不在のパスで読取りを確かめる","spill_default の境界を確かめる","profile_defaults の spill キーを確かめる"],"引数":[],"戻り値":[],"副作用":"なし"}
import tempfile
import unittest

import user_profile as up

HW = {"ram_bytes": 32 * up.GB, "cores": 8, "vram_bytes": 24 * up.GB}


class StorageFree(unittest.TestCase):
    def test_read_free_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            v = up.read_free_bytes(d)
            self.assertIsInstance(v, int)
            self.assertGreaterEqual(v, 0)
        self.assertIsNone(up.read_free_bytes("/no/such/dir/xyz"))
        self.assertIsNone(up.read_free_bytes(""))
        self.assertIsNone(up.read_free_bytes(None))

    def test_spill_default_unreadable_not_used(self):
        for v in (None, "1", True, 1.5):
            s = up.spill_default(v)
            self.assertFalse(s["suggest"])
            self.assertEqual(s["limit_bytes"], 0)

    def test_spill_default_thresholds(self):
        self.assertFalse(up.spill_default(49 * up.GB)["suggest"])
        s = up.spill_default(100 * up.GB)
        self.assertTrue(s["suggest"])
        self.assertEqual(s["limit_bytes"], 50 * up.GB)

    def test_profile_defaults_spill(self):
        r = up.profile_defaults({"intent": "none", "storage_path": "/no/such/dir/xyz"}, hw=HW)
        self.assertFalse(r["spill"]["suggest"])
        r = up.profile_defaults({"intent": "none"}, hw=HW, storage_free_bytes=200 * up.GB)
        self.assertTrue(r["spill"]["suggest"])
        with tempfile.TemporaryDirectory() as d:
            r = up.profile_defaults({"intent": "none", "storage_path": d}, hw=HW)
            self.assertIn("suggest", r["spill"])


if __name__ == "__main__":
    unittest.main()
