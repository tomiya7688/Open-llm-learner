#!/usr/bin/env python3
# 郵便物の料金区分（postal_weight）の試験: 区分の境目・料金の有無・不正な重さと区分表の拒否。
# {"責務":{"PostalWeightTest":"postal_weight の区分判定が設計どおりで、不正な入力を ValueError にすることを確かめる"},
#  "処理":["区分の境目と料金の有無を確かめる","重さの不正と最大超過を確かめる","区分表の不正を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import postal_weight  # noqa: E402

# 試験で使う区分表。料金は一部の区分だけ持つ。
TABLE = [
    {"name": "small", "max_g": 50, "fee": 84},
    {"name": "medium", "max_g": 100, "fee": 120},
    {"name": "large", "max_g": 500},
]


class PostalWeightTest(unittest.TestCase):
    # {"責務":{"PostalWeightTest":"郵便物の料金区分の試験"},"処理":["区分判定と拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_class_boundaries(self):
        # {"責務":{"test_class_boundaries":"区分の境目（max_g を含む）が正しいことを確かめる"},"処理":["0・50・51・100・101 グラムの区分を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(postal_weight.weight_class(0, TABLE), {"class": "small", "fee": 84})
        self.assertEqual(postal_weight.weight_class(50, TABLE), {"class": "small", "fee": 84})
        self.assertEqual(postal_weight.weight_class(51, TABLE), {"class": "medium", "fee": 120})
        self.assertEqual(postal_weight.weight_class(100, TABLE), {"class": "medium", "fee": 120})
        self.assertEqual(postal_weight.weight_class(101, TABLE)["class"], "large")

    def test_missing_fee_is_none(self):
        # {"責務":{"test_missing_fee_is_none":"fee を持たない区分は fee が None になることを確かめる"},"処理":["large の区分を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(postal_weight.weight_class(500, TABLE), {"class": "large", "fee": None})

    def test_invalid_grams_raise(self):
        # {"責務":{"test_invalid_grams_raise":"負の重さ・小数・bool・文字列が ValueError になることを確かめる"},"処理":["不正な重さを拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        for bad in (-1, 1.5, True, "10", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    postal_weight.weight_class(bad, TABLE)

    def test_over_largest_class_raises(self):
        # {"責務":{"test_over_largest_class_raises":"最大の max_g を超える重さが ValueError になることを確かめる"},"処理":["501 グラムを拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            postal_weight.weight_class(501, TABLE)

    def test_invalid_table_raises(self):
        # {"責務":{"test_invalid_table_raises":"重複・非昇順・空の表・不正な項目が ValueError になることを確かめる"},"処理":["不正な区分表を順に拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        bad_tables = [
            [],
            [{"name": "a", "max_g": 50}, {"name": "b", "max_g": 50}],
            [{"name": "a", "max_g": 100}, {"name": "b", "max_g": 50}],
            [{"name": "", "max_g": 50}],
            [{"name": "a"}],
            [{"name": "a", "max_g": 50, "fee": -1}],
        ]
        for table in bad_tables:
            with self.subTest(table=table):
                with self.assertRaises(ValueError):
                    postal_weight.weight_class(10, table)


if __name__ == "__main__":
    unittest.main()
