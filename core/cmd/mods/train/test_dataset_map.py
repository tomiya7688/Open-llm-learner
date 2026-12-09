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


class TestDatasetMapTypes(unittest.TestCase):
    # 明示の型変換（as）の試験。変換できない値は bad_types に行番号で報告し、変換しないで通す場合は元の値のまま

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.src = os.path.join(self.dir.name, "src.jsonl")
        self.out = os.path.join(self.dir.name, "out.jsonl")
        rows = [{"score": "3.5", "flag": "true", "text": "ok"},
                {"score": "abc", "flag": "true", "text": "ok"},
                {"score": True, "flag": "no", "text": "ok"},
                {"score": 2, "flag": False, "text": 7}]
        with open(self.src, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        self.contract = {"inputs": {"score": {"type": "number"}, "text": {"type": "string"}},
                         "targets": {"flag": {"type": "boolean"}}}

    def tearDown(self):
        self.dir.cleanup()

    def test_cast_converts_and_reports_bad_lines(self):
        mapping = {"score": {"to": "inputs.score", "as": "number"},
                   "flag": {"to": "targets.flag", "as": "boolean"},
                   "text": "inputs.text"}
        res = dataset_map.dataset_map({"dataset": self.src, "out_path": self.out,
                                       "contract": self.contract, "mapping": mapping})
        self.assertEqual(res["bad_types"], [2, 3])
        self.assertEqual(res["mapped"], 2)
        # 4 行目は text が数のため、Contract の検査で一行だけ誤りになる（変換しない列の型は検査に任せる）
        self.assertEqual(res["check"]["valid"], 1)
        with open(self.out, encoding="utf-8") as f:
            row = json.loads(f.readline())
        self.assertEqual(row, {"score": 3.5, "flag": True, "text": "ok"})

    def test_unknown_cast_and_extra_keys_are_refused(self):
        bad = [{"to": "inputs.score", "as": "int"}, {"to": "inputs.score", "as": "number", "x": 1}, {"as": "number"}]
        for spec in bad:
            with self.subTest(spec=spec):
                with self.assertRaises(ValueError):
                    dataset_map.dataset_map({"dataset": self.src, "out_path": self.out,
                                             "contract": self.contract, "mapping": {"score": spec}})

    def test_number_cast_rejects_nan_and_inf(self):
        for v in ["nan", "inf", "-inf", True, None]:
            with self.subTest(v=v):
                with self.assertRaises(ValueError):
                    dataset_map._cast(v, "number")


if __name__ == "__main__":
    unittest.main()
