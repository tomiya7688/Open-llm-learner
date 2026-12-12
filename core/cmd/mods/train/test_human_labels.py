# human_labels の試験（U524）。
import datetime
import json
import os
import tempfile
import unittest

import human_labels as hl

SRC = {"name": "data.tsv", "row": 3}


class HumanLabelsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "labels.json")
        self.meta = hl.build_metadata("abc123", datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=datetime.timezone.utc))

    def test_record_changed(self):
        r = hl.record_correction("pos", "neg", SRC, "rev-01")
        self.assertTrue(r["changed"])
        self.assertEqual((r["original"], r["corrected"], r["reviewer"]), ("pos", "neg", "rev-01"))

    def test_record_same_not_changed(self):
        self.assertFalse(hl.record_correction("pos", "pos", SRC, "r")["changed"])

    def test_source_rejects_absolute_and_bad_row(self):
        for bad in ({"name": "/etc/x", "row": 1}, {"name": "a/b", "row": 1}, {"name": "a", "row": 0},
                    {"name": "a", "row": True}, {"name": "", "row": 1}, "x"):
            with self.assertRaises(ValueError):
                hl.record_correction("a", "b", bad, "r")

    def test_bad_types(self):
        with self.assertRaises(ValueError):
            hl.record_correction(1, "b", SRC, "r")
        with self.assertRaises(ValueError):
            hl.record_correction("a", "b", SRC, "")

    def test_metadata(self):
        self.assertEqual(self.meta["generated_at"], "2026-01-02T03:04:05Z")
        self.assertEqual(self.meta["tool_version"], hl.TOOL_VERSION)
        self.assertTrue(hl.build_metadata("d")["generated_at"].endswith("Z"))
        with self.assertRaises(ValueError):
            hl.build_metadata("")
        with self.assertRaises(ValueError):
            hl.build_metadata("d", datetime.datetime(2026, 1, 1))

    def test_roundtrip_skips_unchanged(self):
        recs = [hl.record_correction("a", "b", SRC, "r1"), hl.record_correction("c", "c", SRC, "r1")]
        self.assertEqual(hl.write_labels(self.path, recs, self.meta), 1)
        doc = hl.read_labels(self.path)
        self.assertEqual(len(doc["labels"]), 1)
        self.assertEqual(doc["metadata"], self.meta)

    def test_read_rejects_missing_and_wrong_type(self):
        hl.write_labels(self.path, [hl.record_correction("a", "b", SRC, "r")], self.meta)
        with open(self.path, encoding="utf-8") as f:
            doc = json.load(f)
        cases = []
        d = json.loads(json.dumps(doc)); del d["labels"][0]["reviewer"]; cases.append(d)
        d = json.loads(json.dumps(doc)); d["labels"][0]["corrected"] = 5; cases.append(d)
        d = json.loads(json.dumps(doc)); d["metadata"].pop("input_digest"); cases.append(d)
        d = json.loads(json.dumps(doc)); d["labels"][0]["changed"] = False; cases.append(d)
        d = json.loads(json.dumps(doc)); d["version"] = 99; cases.append(d)
        for d in cases:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(d, f)
            with self.assertRaises(ValueError):
                hl.read_labels(self.path)

    def test_read_not_json(self):
        with open(self.path, "w") as f:
            f.write("{")
        with self.assertRaises(ValueError):
            hl.read_labels(self.path)

    def test_no_absolute_path_in_file(self):
        hl.write_labels(self.path, [hl.record_correction("a", "b", SRC, "r")], self.meta)
        with open(self.path, encoding="utf-8") as f:
            self.assertNotIn(self.tmp.name, f.read())


if __name__ == "__main__":
    unittest.main()
