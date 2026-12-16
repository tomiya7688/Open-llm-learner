#!/usr/bin/env python3
# 記録の一覧の複数列での並べ替えの試験（第十四陣・U4143）: row_sort.sort_rows が、向きの混在・欠損の位置・同じ値の順・不正な指定を設計どおりに扱うことを確かめる。
# {"責務":{"RowSortR14Test":"row_sort の sort_rows が、設計の全項目どおりに動くことを確かめる"},
#  "処理":["昇順と降順が混在する並べ替えを確かめる","欠損（キー無し・None・空文字）が各列の最後に来ることを確かめる","同じ値の行が元の順を保つことを確かめる","不正な向き・空の列指定・形の誤りを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import row_sort  # noqa: E402


class RowSortR14Test(unittest.TestCase):
    # {"責務":{"RowSortR14Test":"記録の複数列での並べ替えの試験"},"処理":["U4143 の各項目を個別に確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    # 第一の列を昇順、第二の列を降順にして、混在した向きで並ぶことを確かめる
    def test_mixed_directions(self):
        rows = [
            {"組": "2", "点": "5"},
            {"組": "1", "点": "3"},
            {"組": "2", "点": "9"},
            {"組": "1", "点": "7"},
        ]
        out = row_sort.sort_rows(rows, [("組", "asc"), ("点", "desc")])
        self.assertEqual(
            out,
            [
                {"組": "1", "点": "7"},
                {"組": "1", "点": "3"},
                {"組": "2", "点": "9"},
                {"組": "2", "点": "5"},
            ],
        )

    # 降順の指定で、数の値が大きい順に並ぶことを確かめる
    def test_desc_single_column(self):
        rows = [{"点": 2}, {"点": 10}, {"点": 7}]
        out = row_sort.sort_rows(rows, [("点", "desc")])
        self.assertEqual([r["点"] for r in out], [10, 7, 2])

    # 欠損（キー無し・None・空文字）が、昇順でも降順でも各列の最後に来ることを確かめる
    def test_missing_values_go_last_in_both_directions(self):
        rows = [
            {"点": ""},
            {"名前": "無し"},
            {"点": "1"},
            {"点": None},
            {"点": "2"},
        ]
        asc = row_sort.sort_rows(rows, [("点", "asc")])
        self.assertEqual([r.get("点") for r in asc[:2]], ["1", "2"])
        self.assertEqual(asc[2:], [rows[0], rows[1], rows[3]])
        desc = row_sort.sort_rows(rows, [("点", "desc")])
        self.assertEqual([r.get("点") for r in desc[:2]], ["2", "1"])
        self.assertEqual(desc[2:], [rows[0], rows[1], rows[3]])

    # 同じ値の行が、元の一覧の順を保つことを確かめる（昇順・降順とも）
    def test_equal_values_keep_original_order(self):
        rows = [
            {"組": "1", "名": "a"},
            {"組": "2", "名": "b"},
            {"組": "1", "名": "c"},
            {"組": "1", "名": "d"},
        ]
        asc = row_sort.sort_rows(rows, [("組", "asc")])
        self.assertEqual([r["名"] for r in asc], ["a", "c", "d", "b"])
        desc = row_sort.sort_rows(rows, [("組", "desc")])
        self.assertEqual([r["名"] for r in desc], ["b", "a", "c", "d"])

    # 元の一覧を変えず、新しい一覧を返すことを確かめる
    def test_does_not_mutate_input(self):
        rows = [{"点": "2"}, {"点": "1"}]
        before = list(rows)
        out = row_sort.sort_rows(rows, [("点", "asc")])
        self.assertEqual(rows, before)
        self.assertIsNot(out, rows)

    # 空の一覧は空の結果になることを確かめる
    def test_empty_records(self):
        self.assertEqual(row_sort.sort_rows([], [("点", "asc")]), [])

    # 向きが asc でも desc でもない時は ValueError になることを確かめる
    def test_invalid_direction_raises(self):
        with self.assertRaises(ValueError):
            row_sort.sort_rows([{"点": "1"}], [("点", "up")])
        with self.assertRaises(ValueError):
            row_sort.sort_rows([{"点": "1"}], [("点", "ASC")])

    # 列の指定が空の時は ValueError になることを確かめる
    def test_empty_keys_raises(self):
        with self.assertRaises(ValueError):
            row_sort.sort_rows([{"点": "1"}], [])

    # 項目が（列名, 向き）の組でない時は ValueError になることを確かめる
    def test_malformed_key_raises(self):
        with self.assertRaises(ValueError):
            row_sort.sort_rows([{"点": "1"}], ["点"])

    # 一覧でない記録や、辞書でない行は ValueError になることを確かめる
    def test_bad_records_raise(self):
        with self.assertRaises(ValueError):
            row_sort.sort_rows("記録", [("点", "asc")])
        with self.assertRaises(ValueError):
            row_sort.sort_rows(["行"], [("点", "asc")])


if __name__ == "__main__":
    unittest.main()
