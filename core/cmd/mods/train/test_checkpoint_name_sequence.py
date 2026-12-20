"""next_checkpoint_name の unittest。

正常系、境界、TypeError、ValueError を確かめる。
実行: cd core/cmd/mods/train && python3 -m unittest test_checkpoint_name_sequence -q
"""

import unittest

from checkpoint_name_sequence import next_checkpoint_name


# {"責務": "next_checkpoint_name の正常系・境界・例外を確かめる", "処理": "各ケースで戻り値または例外を比べる", "引数": "なし（unittest が呼び出す）", "戻り値": "なし", "エラー": "期待と違えば unittest の失敗として報告する", "補足": "外部資源を使わない純粋な試験"}
class NextCheckpointNameTest(unittest.TestCase):
    # 空の入力では最初の名前を返すことを確かめる。
    def test_empty_list_returns_first(self):
        self.assertEqual(next_checkpoint_name([]), "ckpt-0001")

    # 連続した番号の次を返すことを確かめる。
    def test_consecutive_numbers_return_next(self):
        self.assertEqual(
            next_checkpoint_name(["ckpt-0001", "ckpt-0002"]), "ckpt-0003"
        )

    # 順不同や欠番があっても、最大の番号 + 1 を返すことを確かめる。
    def test_unordered_gaps_use_max_plus_one(self):
        self.assertEqual(
            next_checkpoint_name(["ckpt-0005", "ckpt-0002"]), "ckpt-0006"
        )

    # 連番の形に合わない名前は数えないことを確かめる。
    def test_non_matching_names_are_ignored(self):
        names = ["readme.txt", "ckpt-abc", "ckpt-12", "x-ckpt-0009", "ckpt-00012"]
        self.assertEqual(next_checkpoint_name(names), "ckpt-0001")

    # 接頭辞と 4 桁の後に続く拡張子などは、先頭の番号として数えることを確かめる。
    def test_suffix_after_four_digits_counts(self):
        self.assertEqual(next_checkpoint_name(["ckpt-0003.pt"]), "ckpt-0004")

    # 全角数字は数えないことを確かめる。
    def test_fullwidth_digits_are_ignored(self):
        self.assertEqual(next_checkpoint_name(["ckpt-００１２"]), "ckpt-0001")

    # 0 の番号も最大値として扱い、次は 0001 になることを確かめる。
    def test_zero_number_gives_next_one(self):
        self.assertEqual(next_checkpoint_name(["ckpt-0000"]), "ckpt-0001")

    # 9998 の次は 9999 になる境界を確かめる。
    def test_boundary_9998_gives_9999(self):
        self.assertEqual(next_checkpoint_name(["ckpt-9998"]), "ckpt-9999")

    # 入力のリストを変更しないことを確かめる。
    def test_input_is_not_mutated(self):
        names = ["ckpt-0002", "other.txt"]
        snapshot = list(names)
        next_checkpoint_name(names)
        self.assertEqual(names, snapshot)

    # tuple も受け付けることを確かめる。
    def test_tuple_input_is_accepted(self):
        self.assertEqual(next_checkpoint_name(("ckpt-0001",)), "ckpt-0002")

    # 文字列を渡された時は TypeError になることを確かめる。
    def test_string_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            next_checkpoint_name("ckpt-0001")

    # 要素が str でない時は TypeError になることを確かめる。
    def test_non_str_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            next_checkpoint_name(["ckpt-0001", 2])

    # 9999 がある時は次の番号が 4 桁に収まらず ValueError になることを確かめる。
    def test_overflow_at_9999_raises_value_error(self):
        with self.assertRaises(ValueError):
            next_checkpoint_name(["ckpt-9999"])


if __name__ == "__main__":
    unittest.main()
