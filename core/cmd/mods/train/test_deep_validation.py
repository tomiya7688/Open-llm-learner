"""deep_validation.build_validation_report の単体試験。"""

import unittest

from deep_validation import build_validation_report, length_bucket_label


def _rec(text: str, pred: str, gold: str) -> dict:
    # テスト用のレコードを作る短い補助関数。
    return {"input": text, "pred": pred, "gold": gold}


class BuildValidationReportTest(unittest.TestCase):
    # 空の列では件数 0、正解率と平均は None になる。
    def test_empty_records_gives_zero_total_and_none_rates(self):
        report = build_validation_report([], ["abc"])
        self.assertEqual(report["total"], 0)
        self.assertEqual(report["correct"], 0)
        self.assertIsNone(report["accuracy"])
        self.assertEqual(report["top_error_pairs"], [])
        self.assertIsNone(report["drift"]["mean_length"])
        self.assertIsNone(report["drift"]["outside_ratio"])

    # 全件正解なら正解率 1.0 で、誤り組は空になる。
    def test_all_correct_gives_accuracy_one_and_no_errors(self):
        records = [_rec("hello", "a", "a"), _rec("world", "b", "b")]
        report = build_validation_report(records, ["hello"])
        self.assertEqual(report["total"], 2)
        self.assertEqual(report["correct"], 2)
        self.assertEqual(report["accuracy"], 1.0)
        self.assertEqual(report["top_error_pairs"], [])

    # 長さ区分の境界値（10, 11, 50, 51, 200, 201）が正しい区分に入る。
    def test_length_bucket_boundaries(self):
        self.assertEqual(length_bucket_label(0), "0-10")
        self.assertEqual(length_bucket_label(10), "0-10")
        self.assertEqual(length_bucket_label(11), "11-50")
        self.assertEqual(length_bucket_label(50), "11-50")
        self.assertEqual(length_bucket_label(51), "51-200")
        self.assertEqual(length_bucket_label(200), "51-200")
        self.assertEqual(length_bucket_label(201), "201+")

    # 区分別の件数・正解数・正解率が正しく集計され、空の区分は count 0 で残る。
    def test_bucket_accuracy_counts_per_bucket(self):
        records = [
            _rec("x" * 5, "a", "a"),   # 0-10 正解
            _rec("x" * 10, "a", "b"),  # 0-10 不正解
            _rec("x" * 30, "c", "c"),  # 11-50 正解
        ]
        report = build_validation_report(records, ["x" * 20])
        buckets = report["bucket_accuracy"]
        self.assertEqual(buckets["0-10"], {"count": 2, "correct": 1, "accuracy": 0.5})
        self.assertEqual(buckets["11-50"], {"count": 1, "correct": 1, "accuracy": 1.0})
        self.assertEqual(buckets["51-200"], {"count": 0, "correct": 0, "accuracy": None})
        self.assertEqual(buckets["201+"], {"count": 0, "correct": 0, "accuracy": None})

    # 誤り組は件数の多い順に並び、同数なら gold、pred の昇順になる。
    def test_top_error_pairs_ordering(self):
        records = [
            _rec("a", "y", "x"),  # (x, y) 2 回
            _rec("a", "y", "x"),
            _rec("a", "z", "w"),  # (w, z) 1 回
            _rec("a", "q", "p"),  # (p, q) 1 回
            _rec("a", "k", "k"),  # 正解なので集計されない
        ]
        report = build_validation_report(records, ["a"])
        pairs = report["top_error_pairs"]
        self.assertEqual(
            pairs,
            [
                {"gold": "x", "pred": "y", "count": 2},
                {"gold": "p", "pred": "q", "count": 1},
                {"gold": "w", "pred": "z", "count": 1},
            ],
        )

    # 誤り組の出力は上位 10 件に制限される。
    def test_top_error_pairs_limited_to_ten(self):
        records = [_rec("a", f"p{i}", f"g{i}") for i in range(12)]
        report = build_validation_report(records, ["a"])
        self.assertEqual(len(report["top_error_pairs"]), 10)

    # 入力長の分布が参照の min..max の内側なら範囲外の割合は 0.0 になる。
    def test_drift_inside_reference_range(self):
        records = [_rec("aaaa", "a", "a"), _rec("aaaaaa", "a", "a")]
        report = build_validation_report(records, ["a" * 2, "a" * 10])
        drift = report["drift"]
        self.assertEqual(drift["reference_min"], 2)
        self.assertEqual(drift["reference_max"], 10)
        self.assertEqual(drift["mean_length"], 5.0)
        self.assertEqual(drift["outside_ratio"], 0.0)

    # 参照の範囲を外れるレコードの割合が正しく出る（短すぎ・長すぎの両方）。
    def test_drift_outside_reference_range(self):
        records = [
            _rec("a", "a", "a"),          # 1 文字: 参照 min 2 未満
            _rec("a" * 5, "a", "a"),      # 範囲内
            _rec("a" * 20, "a", "a"),     # 参照 max 10 超
            _rec("a" * 30, "a", "a"),     # 参照 max 10 超
        ]
        report = build_validation_report(records, ["a" * 2, "a" * 10])
        drift = report["drift"]
        self.assertEqual(drift["outside_ratio"], 0.75)
        self.assertEqual(drift["mean_length"], (1 + 5 + 20 + 30) / 4)
        self.assertEqual(drift["reference_mean_length"], 6.0)

    # records が list でない場合は日本語の ValueError になる。
    def test_non_list_records_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            build_validation_report("not a list", ["a"])
        self.assertIn("list", str(ctx.exception))

    # 要素が dict でない、または必須キーが欠けている場合は ValueError になる。
    def test_missing_key_or_non_dict_record_raises_value_error(self):
        with self.assertRaises(ValueError):
            build_validation_report(["text"], ["a"])
        with self.assertRaises(ValueError) as ctx:
            build_validation_report([{"input": "a", "pred": "b"}], ["a"])
        self.assertIn("gold", str(ctx.exception))

    # 値が str でない、または参照が空・不正な型の場合は ValueError になる。
    def test_bad_value_types_and_reference_raise_value_error(self):
        with self.assertRaises(ValueError):
            build_validation_report([{"input": 1, "pred": "a", "gold": "a"}], ["a"])
        with self.assertRaises(ValueError):
            build_validation_report([_rec("a", "a", "a")], [])
        with self.assertRaises(ValueError):
            build_validation_report([_rec("a", "a", "a")], "abc")
        with self.assertRaises(ValueError):
            length_bucket_label(-1)


if __name__ == "__main__":
    unittest.main()
