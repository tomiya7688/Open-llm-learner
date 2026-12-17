# tah_finetune_diff の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"層の違いの一覧、同じ層の番号、層の数が違う時の扱い、不正な入力を試験する"}}
import unittest

from tah_finetune_diff import diff_layers


class DiffLayersTest(unittest.TestCase):
    # {"責務":{"DiffLayersTest":"diff_layers の正常・境界・不正な入力を試験する"}}

    # 正常な例: 違う位置と同じ位置を正しく分ける
    def test_changed_and_keep_positions(self):
        result = diff_layers(["M", "M", "W", "G"], ["M", "W", "W", "G"])
        self.assertTrue(result["same_length"])
        self.assertEqual(result["changed"], [{"index": 1, "from": "M", "to": "W"}])
        self.assertEqual(result["keep"], [0, 2, 3])

    # 境界の例: 完全に同じ配置なら changed は空で、keep は全位置
    def test_identical_patterns_have_no_changes(self):
        result = diff_layers(["M", "W", "G"], ("M", "W", "G"))
        self.assertEqual(result["changed"], [])
        self.assertEqual(result["keep"], [0, 1, 2])

    # 境界の例: 層の数が違う時は same_length が False、比べるのは短い方の範囲だけ
    def test_different_lengths_compare_shorter_range(self):
        result = diff_layers(["M", "W", "G"], ["M", "G"])
        self.assertFalse(result["same_length"])
        self.assertEqual(result["changed"], [{"index": 1, "from": "W", "to": "G"}])
        self.assertEqual(result["keep"], [0])

    # 境界の例: 空の一覧同士は違いが無い
    def test_empty_lists_have_no_differences(self):
        result = diff_layers([], [])
        self.assertTrue(result["same_length"])
        self.assertEqual(result, {"same_length": True, "changed": [], "keep": []})

    # 不正な例: 文字列の配置は ValueError、M・W・G 以外の文字も ValueError
    def test_string_and_unknown_layers_raise_value_error(self):
        with self.assertRaises(ValueError):
            diff_layers("MMMW", ["M"])
        with self.assertRaises(ValueError):
            diff_layers(["M", "X"], ["M", "W"])

    # 不正な例: 一覧でも文字列でもない型は TypeError
    def test_non_sequence_raises_type_error(self):
        with self.assertRaises(TypeError):
            diff_layers(3, ["M"])
