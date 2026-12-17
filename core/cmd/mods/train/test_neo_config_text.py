# neo_config_text の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"設定の行の作成、キー順、値の文字列化、空の辞書、型と空キーの拒否を試験する"}}
import unittest

from neo_config_text import config_lines


class ConfigLinesTest(unittest.TestCase):
    # {"責務":{"ConfigLinesTest":"config_lines の正常系と拒否系を試験する"}}

    # 試験名: キーの文字列順に「キー: 値」の行になる
    def test_sorted_by_key(self):
        config = {"lr": 0.1, "batch": 8, "name": "run1"}
        self.assertEqual(config_lines(config), ["batch: 8", "lr: 0.1", "name: run1"])

    # 試験名: 値は str() で文字列にされ、None や bool もそのまま表示される
    def test_values_converted_with_str(self):
        self.assertEqual(config_lines({"flag": True, "none": None}), ["flag: True", "none: None"])

    # 試験名: 空の辞書からは空の一覧になる
    def test_empty_dict_gives_empty_list(self):
        self.assertEqual(config_lines({}), [])

    # 試験名: 辞書でないと TypeError になる
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            config_lines(["a", 1])

    # 試験名: キーが文字列でないと TypeError になる
    def test_non_str_key_raises_type_error(self):
        with self.assertRaises(TypeError):
            config_lines({1: "x"})

    # 試験名: キーが空、または空白のみだと ValueError になる
    def test_empty_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            config_lines({"": 1})
        with self.assertRaises(ValueError):
            config_lines({"  ": 1})


if __name__ == "__main__":
    unittest.main()
