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

    # {"責務":{"test_detect_storage_free":"detect は場所を指定した時だけ空きを返し、取れない・未指定の時は None（未測定）"}}
    def test_detect_storage_free(self):
        import hardware
        self.assertIsNone(hardware.detect()["storage_free_bytes"])
        self.assertIsNone(hardware.detect("")["storage_free_bytes"])
        self.assertIsNone(hardware.detect("/no/such/dir/xyz")["storage_free_bytes"])
        with tempfile.TemporaryDirectory() as d:
            v = hardware.detect(d)["storage_free_bytes"]
            self.assertIsInstance(v, int)
            self.assertGreaterEqual(v, 0)

    # {"責務":{"test_default_pause_file_not_empty":"停止の印の既定の置き場所が空文字でなく、XDG_STATE_HOME があればその下に置く"}}
    def test_default_pause_file_not_empty(self):
        import os
        import resources
        self.assertTrue(resources.default_pause_file())
        old = os.environ.get("XDG_STATE_HOME")
        try:
            with tempfile.TemporaryDirectory() as d:
                os.environ["XDG_STATE_HOME"] = d
                p = resources.default_pause_file()
                self.assertTrue(p.startswith(d))
                self.assertFalse(os.path.exists(p))  # パスを返すだけで印は作らない
        finally:
            if old is None:
                os.environ.pop("XDG_STATE_HOME", None)
            else:
                os.environ["XDG_STATE_HOME"] = old

    # {"責務":{"test_profile_assigns_pause_file":"pause が有効な類型には既定の印を割り当て、無効な類型は空文字にする"}}
    def test_profile_assigns_pause_file(self):
        import resources
        r = up.profile_defaults({"intent": "D"}, hw=HW, storage_free_bytes=200 * up.GB)
        self.assertTrue(r["effective"]["pause"])
        self.assertEqual(r["pause_file"], resources.default_pause_file())
        self.assertNotEqual(r["pause_file"], "")
        r = up.profile_defaults({"intent": "none"}, hw=HW, storage_free_bytes=200 * up.GB)
        self.assertEqual(r["pause_file"] == "", not r["effective"]["pause"])


if __name__ == "__main__":
    unittest.main()
