"""layer_shard_names モジュールの単体試験。

標準ライブラリの unittest だけを使う。
実行: cd core/cmd/mods/train && python3 -m unittest test_layer_shard_names -q
"""

import unittest

from layer_shard_names import check_shard_order, layer_shard_name


# LayerShardNameTest
# {
#   "責務": "層シャード名の生成関数の値・境界・型エラーを検査する。",
#   "処理": "代表値、桁の境界、負数・bool・非整数の例外を個別のテストで確かめる。",
#   "引数": "unittest が与える（なし）。",
#   "戻り値": "なし（unittest の結果として判定する）。",
#   "副作用": "なし。",
#   "エラー": "期待と異なる場合は unittest の失敗になる。",
#   "補足": "10000 以上で 5 桁以上に伸びることも確かめる。"
# }
class LayerShardNameTest(unittest.TestCase):
    # 0 が layer_0001 になる代表値を確かめる
    def test_first_value(self):
        self.assertEqual(layer_shard_name(0), "layer_0001")

    # 途中の値が 1 始まりの 4 桁ゼロ埋めになることを確かめる
    def test_middle_values(self):
        self.assertEqual(layer_shard_name(1), "layer_0002")
        self.assertEqual(layer_shard_name(41), "layer_0042")
        self.assertEqual(layer_shard_name(998), "layer_0999")

    # 4 桁の境界（9998 → 9999、9999 → 10000）で桁数が正しく伸びることを確かめる
    def test_digit_boundary(self):
        self.assertEqual(layer_shard_name(9998), "layer_9999")
        self.assertEqual(layer_shard_name(9999), "layer_10000")
        self.assertEqual(layer_shard_name(10000), "layer_10001")

    # 負数は ValueError になることを確かめる
    def test_negative_index_raises(self):
        with self.assertRaises(ValueError):
            layer_shard_name(-1)

    # bool と非整数は ValueError になることを確かめる
    def test_non_int_index_raises(self):
        for bad in (True, False, 1.0, "0", None):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    layer_shard_name(bad)


# CheckShardOrderTest
# {
#   "責務": "層シャード名の列の連番検査（正常・欠番・重複・形式違い・型エラー）を確かめる。",
#   "処理": "正しい列は ok、問題のある列は ok=False と errors の内容を確かめる。names が list でない場合は ValueError を確かめる。",
#   "引数": "unittest が与える（なし）。",
#   "戻り値": "なし（unittest の結果として判定する）。",
#   "副作用": "なし。",
#   "エラー": "期待と異なる場合は unittest の失敗になる。",
#   "補足": "errors は日本語の文なので、内容の判定は部分一致で行う。"
# }
class CheckShardOrderTest(unittest.TestCase):
    # 正常な連番の列は ok=True で errors が空であることを確かめる
    def test_valid_sequence(self):
        result = check_shard_order([layer_shard_name(i) for i in range(3)])
        self.assertEqual(result, {"ok": True, "errors": []})

    # 10000 をまたぐ正常な列も ok=True になることを確かめる
    def test_valid_sequence_across_digit_boundary(self):
        names = [layer_shard_name(i) for i in range(10001)]
        self.assertEqual(names[-1], "layer_10001")
        self.assertTrue(check_shard_order(names)["ok"])

    # 欠番（layer_0002 が無い）を errors で報告することを確かめる
    def test_gap_is_reported(self):
        result = check_shard_order(["layer_0001", "layer_0003"])
        self.assertFalse(result["ok"])
        self.assertTrue(any("欠番" in e and "layer_0002" in e for e in result["errors"]))

    # 同じ名前の重複を errors で報告することを確かめる
    def test_duplicate_is_reported(self):
        result = check_shard_order(["layer_0001", "layer_0001", "layer_0002"])
        self.assertFalse(result["ok"])
        self.assertTrue(any("重複" in e and "layer_0001" in e for e in result["errors"]))

    # 形式違い（桁不足・接頭辞違い・非正規のゼロ埋め・文字列でない要素）を報告することを確かめる
    def test_format_errors_are_reported(self):
        for bad in ("layer_1", "shard_0001", "layer_00001", 1):
            with self.subTest(name=bad):
                result = check_shard_order(["layer_0001", bad])
                self.assertFalse(result["ok"])
                self.assertTrue(result["errors"])

    # 1 から始まらない列（layer_0002 から）を errors で報告することを確かめる
    def test_not_starting_at_one_is_reported(self):
        result = check_shard_order(["layer_0002", "layer_0003"])
        self.assertFalse(result["ok"])
        self.assertTrue(any("layer_0001" in e for e in result["errors"]))

    # 逆順の列は並びの問題として報告されることを確かめる
    def test_reversed_order_is_reported(self):
        result = check_shard_order(["layer_0002", "layer_0001"])
        self.assertFalse(result["ok"])
        self.assertTrue(result["errors"])

    # 空の列は問題として報告されることを確かめる
    def test_empty_list_is_reported(self):
        result = check_shard_order([])
        self.assertFalse(result["ok"])
        self.assertTrue(result["errors"])

    # list でない引数は ValueError になることを確かめる
    def test_non_list_raises(self):
        for bad in ("layer_0001", ("layer_0001",), None):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    check_shard_order(bad)


if __name__ == "__main__":
    unittest.main()
