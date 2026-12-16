# nameplate_char_width（U5006）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"表札の文字の幅を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from nameplate_char_width import nameplate_char_width


class NameplateCharWidthTest(unittest.TestCase):
    # {"責務":{"NameplateCharWidthTest":"nameplate_char_width の計算結果、単位と表示の形、拒否する入力を試験する"}}

    # 試験名: 板の幅から両端の余白を引いて文字数で割る計算を確かめる
    def test_char_width_formula(self):
        # 板 90 cm、文字 3 文字、片側の余白 0.1（板の幅の 10 %）なら (90 - 18) / 3 = 24.0 cm
        result = nameplate_char_width(3, 90, 0.1)
        self.assertEqual(result["文字の幅"], 24.0)

    # 試験名: 余白が 0 なら板の幅をそのまま文字数で割る
    def test_zero_margin(self):
        self.assertEqual(nameplate_char_width(4, 100, 0)["文字の幅"], 25.0)

    # 試験名: 単位（センチメートル）と表示の形（文字の幅・文字間の余白のキー、小数第二位）を確かめる
    def test_output_shape_and_unit(self):
        result = nameplate_char_width(3, 100, 0.05)
        self.assertEqual(set(result.keys()), {"文字の幅", "文字間の余白"})
        # (100 - 10) / 3 = 30.0 cm、文字間の余白は 0.0 cm
        self.assertEqual(result, {"文字の幅": 30.0, "文字間の余白": 0.0})
        # 割り切れない時は小数第二位に四捨五入する（100 / 3 = 33.33）
        self.assertEqual(nameplate_char_width(3, 100, 0)["文字の幅"], 33.33)

    # 試験名: 文字数が 1 未満や整数でない時は ValueError にする
    def test_rejects_bad_chars(self):
        with self.assertRaises(ValueError):
            nameplate_char_width(0, 90, 0.1)
        with self.assertRaises(ValueError):
            nameplate_char_width(-2, 90, 0.1)
        with self.assertRaises(ValueError):
            nameplate_char_width(2.5, 90, 0.1)

    # 試験名: 板の幅が 0 以下の時は ValueError にする
    def test_rejects_non_positive_width(self):
        with self.assertRaises(ValueError):
            nameplate_char_width(3, 0, 0.1)
        with self.assertRaises(ValueError):
            nameplate_char_width(3, -90, 0.1)

    # 試験名: 余白の割合が範囲外や数値でない時は ValueError にする
    def test_rejects_bad_margin(self):
        with self.assertRaises(ValueError):
            nameplate_char_width(3, 90, -0.1)
        with self.assertRaises(ValueError):
            nameplate_char_width(3, 90, 0.5)
        with self.assertRaises(ValueError):
            nameplate_char_width(3, 90, "0.1")
        with self.assertRaises(ValueError):
            nameplate_char_width(3, float("nan"), 0.1)


if __name__ == "__main__":
    unittest.main()
