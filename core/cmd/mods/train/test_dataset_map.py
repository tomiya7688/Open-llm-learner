# Dataset Mapping の試験。宛先の形、欠けた列、重複、移したあとの Contract の検査を確かめる。
# {"責務":{"test_dataset_map":"dataset_map が元の列を inputs・targets へ移し、誤りを拒否することを確かめる"},
#  "処理":["元の JSONL を一時フォルダに書く","正常な mapping・欠けた列・宛先の誤り・重複を dataset_map に渡す","結果と拒否を確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに JSONL を書く"}
import json
import os
import tempfile
import unittest

import dataset_map

CONTRACT = {"inputs": {"text": {"type": "string"}}, "targets": {"label": {"type": "string"}}}


class TestDatasetMap(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.src = os.path.join(self.dir.name, "src.jsonl")
        self.out = os.path.join(self.dir.name, "out.jsonl")
        rows = [{"sentence": "good", "category": "pos"},
                {"sentence": "bad", "category": "neg"}]
        with open(self.src, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")

    def tearDown(self):
        self.dir.cleanup()

    def req(self, **over):
        base = {"dataset": self.src, "out_path": self.out, "contract": CONTRACT,
                "mapping": {"sentence": "inputs.text", "category": "targets.label"}}
        base.update(over)
        return base

    def test_maps_columns_and_checks_contract(self):
        res = dataset_map.dataset_map(self.req())
        self.assertEqual(res["mapped"], 2)
        self.assertEqual(res["missing"], [])
        self.assertTrue(res["check"]["valid"])
        with open(self.out, encoding="utf-8") as f:
            first = json.loads(f.readline())
        self.assertEqual(first, {"text": "good", "label": "pos"})

    def test_missing_column_is_reported_by_line(self):
        with open(self.src, "a", encoding="utf-8") as f:
            f.write(json.dumps({"sentence": "only"}) + "\n")
        res = dataset_map.dataset_map(self.req())
        self.assertEqual(res["mapped"], 2)
        self.assertEqual(res["missing"], [3])

    def test_bad_destination_is_refused(self):
        for bad in ["text", "features.text", "inputs.", "inputs.a.b"]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    dataset_map.dataset_map(self.req(mapping={"sentence": bad}))

    def test_duplicate_destination_is_refused(self):
        with self.assertRaises(ValueError):
            dataset_map.dataset_map(self.req(mapping={"sentence": "inputs.text", "category": "inputs.text"}))
        # 区分が違っても同じ名前は、検査の列が一つになるため拒否する
        with self.assertRaises(ValueError):
            dataset_map.dataset_map(self.req(mapping={"sentence": "inputs.text", "category": "targets.text"}))

    def test_empty_mapping_and_bad_contract_are_refused(self):
        with self.assertRaises(ValueError):
            dataset_map.dataset_map(self.req(mapping={}))
        with self.assertRaises(ValueError):
            dataset_map.dataset_map(self.req(contract="x"))
        self.assertFalse(os.path.exists(self.out))

    def test_no_mappable_row_is_refused(self):
        with self.assertRaises(ValueError):
            dataset_map.dataset_map(self.req(mapping={"nothing": "inputs.text"}))


if __name__ == "__main__":
    unittest.main()
