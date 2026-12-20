"""wire_width_normalize の配信 op の試験です。"""

import unittest

from wire_width_normalize import OP_NAME, run


class WireWidthNormalizeTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_width_normalize_op")

    def test_fullwidth_alnum_to_halfwidth(self):
        # 全角英数字が半角に変換されるか確かめる
        self.assertEqual(run({"text": "ＡＢＣ０１２ａｂｃ"}), {"text": "ABC012abc"})

    def test_fullwidth_space_and_symbols(self):
        # 全角空白と全角記号が半角になるか確かめる
        self.assertEqual(run({"text": "A\u3000B！？"}), {"text": "A B!?"})

    def test_katakana_unchanged(self):
        # 全角カタカナは変換されない（対象外）ことを確かめる
        self.assertEqual(run({"text": "カタカナ"}), {"text": "カタカナ"})

    def test_missing_text_raises_value_error(self):
        # text が無い params で ValueError になるか確かめる
        with self.assertRaises(ValueError):
            run({})

    def test_non_str_text_raises_type_error(self):
        # text が str でない場合に TypeError が伝わるか確かめる
        with self.assertRaises(TypeError):
            run({"text": 123})

    def test_non_dict_params_raises_type_error(self):
        # params が dict でない場合に TypeError になるか確かめる
        for bad in (None, "text", ["text"], 1):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    run(bad)


if __name__ == "__main__":
    unittest.main()
