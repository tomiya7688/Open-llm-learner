# dataset_manifest の試験（U523）。
import json
import os
import tempfile
import unittest

import dataset_manifest as dm


class DatasetManifestTest(unittest.TestCase):
    # 一時フォルダへ 2 つの入力ファイルを作る
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.a = os.path.join(self.tmp.name, "a.txt")
        self.b = os.path.join(self.tmp.name, "b.txt")
        for p, t in ((self.a, "alpha\n"), (self.b, "beta\n")):
            with open(p, "w", encoding="utf-8") as f:
                f.write(t)

    def build(self, paths):
        return dm.build_manifest(paths, {"text": "body"}, 7, {"method": "group"})

    def test_same_input_same_digest(self):
        m1, m2 = self.build([self.a, self.b]), self.build([self.a, self.b])
        self.assertEqual(m1, m2)
        self.assertEqual(m1["split"]["seed"], 7)

    def test_order_independent(self):
        self.assertEqual(self.build([self.a, self.b]), self.build([self.b, self.a]))
        self.assertTrue(dm.verify_manifest(self.build([self.a, self.b]), [self.b, self.a])["ok"])

    def test_verify_ok(self):
        self.assertEqual(dm.verify_manifest(self.build([self.a, self.b]), [self.a, self.b]),
                         {"ok": True, "mismatches": []})

    def test_changed_content_detected(self):
        m = self.build([self.a, self.b])
        with open(self.a, "w", encoding="utf-8") as f:
            f.write("changed\n")
        r = dm.verify_manifest(m, [self.a, self.b])
        self.assertFalse(r["ok"])
        self.assertTrue(r["mismatches"])
        self.assertIn("missing", [x["kind"] for x in r["mismatches"]])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            dm.build_manifest([], {}, 1, None)
        with self.assertRaises(ValueError):
            dm.build_manifest([os.path.join(self.tmp.name, "none.txt")], {}, 1, None)
        with self.assertRaises(ValueError):
            dm.build_manifest([self.a], {}, "1", None)
        with self.assertRaises(ValueError):
            dm.build_manifest([self.a], {}, 1.5, None)
        with self.assertRaises(ValueError):
            dm.verify_manifest(self.build([self.a]), [])

    def test_write_roundtrip(self):
        m = self.build([self.a, self.b])
        out = os.path.join(self.tmp.name, "manifest.json")
        dm.write_manifest(out, m)
        with open(out, encoding="utf-8") as f:
            self.assertEqual(json.load(f), m)
            f.seek(0)
            self.assertTrue(dm.verify_manifest(json.load(f), [self.a, self.b])["ok"])


if __name__ == "__main__":
    unittest.main()
