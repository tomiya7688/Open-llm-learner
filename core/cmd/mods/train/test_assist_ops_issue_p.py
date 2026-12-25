"""assist_ops_issue_p の unittest。OPS の登録、各操作の結果、異常入力を確認します。"""

import unittest

from assist_ops_issue_p import OPS, run_char_class, run_segment


class OpsRegistryTest(unittest.TestCase):
    # 操作名が想定どおりに登録されていることを確認する。
    def test_registered_names(self):
        self.assertEqual(set(OPS), {"utility_segment", "utility_char_class"})

    # 登録された関数が想定の関数であることを確認する。
    def test_registered_functions(self):
        self.assertIs(OPS["utility_segment"], run_segment)
        self.assertIs(OPS["utility_char_class"], run_char_class)


class RunSegmentTest(unittest.TestCase):
    # threshold が無い時は階層分割の結果を返すことを確認する。
    def test_without_threshold_uses_hierarchy(self):
        result = run_segment({"text": "あいうえおアイ"})
        self.assertEqual(result, {"pieces": [["あいうえ", "お"], ["アイ"]]})

    # threshold がある時は境界スコアによる分割の結果を返すことを確認する。
    def test_with_threshold_uses_boundaries(self):
        result = run_segment({"text": "あいアa", "threshold": 0.5})
        self.assertEqual(result, {"pieces": ["あい", "ア", "a"]})

    # threshold が 0 の時は全ての境界で区切られることを確認する。
    def test_threshold_zero_cuts_everywhere(self):
        result = run_segment({"text": "ab", "threshold": 0.0})
        self.assertEqual(result, {"pieces": ["a", "b"]})

    # text が無い時は ValueError になることを確認する。
    def test_missing_text_raises(self):
        with self.assertRaises(ValueError):
            run_segment({"threshold": 0.5})

    # params が辞書でない時は TypeError になることを確認する。
    def test_non_dict_params_raises(self):
        with self.assertRaises(TypeError):
            run_segment("あい")


class RunCharClassTest(unittest.TestCase):
    # 1 文字の文字クラスが結果の辞書に入ることを確認する。
    def test_returns_class(self):
        self.assertEqual(run_char_class({"char": "漢"}), {"class": "kanji"})

    # char が無い時は ValueError になることを確認する。
    def test_missing_char_raises(self):
        with self.assertRaises(ValueError):
            run_char_class({})

    # char が 2 文字以上の時は ValueError になることを確認する。
    def test_multi_char_raises(self):
        with self.assertRaises(ValueError):
            run_char_class({"char": "ab"})

    # params が辞書でない時は TypeError になることを確認する。
    def test_non_dict_params_raises(self):
        with self.assertRaises(TypeError):
            run_char_class(["a"])


if __name__ == "__main__":
    unittest.main()
