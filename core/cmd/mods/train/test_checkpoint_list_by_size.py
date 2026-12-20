"""checkpoint_list_by_size モジュールの単体試験。"""

import unittest

from checkpoint_list_by_size import list_checkpoints_by_size


# CheckpointListBySizeTest
# {
#   "責務": "容量順の並び、同じ大きさの時の名前順、不正な入力の拒否を検査する。",
#   "処理": "各テストが list_checkpoints_by_size を直接呼び、戻り値または例外を照合する。",
#   "引数": "なし（unittest が渡す self のみ）。",
#   "戻り値": "なし。",
#   "副作用": "なし。",
#   "エラー": "期待と異なる結果や例外は unittest の失敗として報告される。",
#   "補足": "正常・同値・不正入力の三つの観点で確かめる。"
# }
class CheckpointListBySizeTest(unittest.TestCase):
    # 大きいものから順に並ぶことを確かめる
    def test_sorted_by_size_descending(self):
        sizes = {"a": 10, "b": 300, "c": 50}
        self.assertEqual(
            list_checkpoints_by_size(sizes),
            [("b", 300), ("c", 50), ("a", 10)],
        )

    # 空の辞書は空の一覧になることを確かめる
    def test_empty_dict_returns_empty_list(self):
        self.assertEqual(list_checkpoints_by_size({}), [])

    # 容量 0 は受け付け、最後に並ぶことを確かめる
    def test_zero_size_is_allowed_and_sorted_last(self):
        sizes = {"zero": 0, "one": 1}
        self.assertEqual(
            list_checkpoints_by_size(sizes),
            [("one", 1), ("zero", 0)],
        )

    # 同じ大きさは名前の昇順になることを確かめる
    def test_equal_sizes_ordered_by_name_ascending(self):
        sizes = {"c": 5, "a": 5, "b": 5, "big": 9}
        self.assertEqual(
            list_checkpoints_by_size(sizes),
            [("big", 9), ("a", 5), ("b", 5), ("c", 5)],
        )

    # 入力の辞書を変更しないことを確かめる
    def test_input_dict_is_not_modified(self):
        sizes = {"x": 1, "y": 2}
        list_checkpoints_by_size(sizes)
        self.assertEqual(sizes, {"x": 1, "y": 2})

    # dict 以外は TypeError になることを確かめる
    def test_non_dict_raises_type_error(self):
        for bad in ([("a", 1)], None, "abc", 3):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    list_checkpoints_by_size(bad)

    # 値が int でなければ ValueError になることを確かめる
    def test_non_int_value_raises_value_error(self):
        for bad in ({"a": 1.5}, {"a": "10"}, {"a": None}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    list_checkpoints_by_size(bad)

    # bool は int の部分型だが、容量として拒否されることを確かめる
    def test_bool_value_raises_value_error(self):
        for bad in ({"a": True}, {"a": False}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    list_checkpoints_by_size(bad)

    # 0 未満の値は ValueError になることを確かめる
    def test_negative_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            list_checkpoints_by_size({"a": 1, "b": -1})

    # 一件でも不正なら全体が拒否され、一部だけの結果を返さないことを確かめる
    def test_one_bad_entry_rejects_whole_input(self):
        with self.assertRaises(ValueError):
            list_checkpoints_by_size({"ok": 100, "bad": -5})

    # 名前が str でなければ TypeError になることを確かめる
    def test_non_str_name_raises_type_error(self):
        with self.assertRaises(TypeError):
            list_checkpoints_by_size({1: 10})


if __name__ == "__main__":
    unittest.main()
