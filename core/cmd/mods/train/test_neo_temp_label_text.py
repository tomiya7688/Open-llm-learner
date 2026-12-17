# neo_temp_label_text の試験。温度の区分ごとの呼び名、小数の表示、型違いと範囲外の拒否を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_temp_label_text import temp_label_text


# {"責務": {"TempLabelTextTest": "temp_label_text の区分ごとの表示と、型違い・範囲外の拒否を確かめる"}, "処理": ["0 が「決定的」になることを確かめる", "各区分の境界の呼び名を確かめる", "型違い（bool を含む）と範囲外で例外になることを確かめる"]}
class TempLabelTextTest(unittest.TestCase):
    # 正常: 温度 0 は「決定的」になる
    def test_zero_is_deterministic(self):
        self.assertEqual(temp_label_text(0.0), "温度 0.00（決定的）")

    # 正常: 0 より大きく 0.7 未満は「慎重」になる
    def test_low_is_careful(self):
        self.assertEqual(temp_label_text(0.5), "温度 0.50（慎重）")

    # 正常: 0.69 は 0.7 未満なので「慎重」になる
    def test_just_below_seven_is_careful(self):
        self.assertEqual(temp_label_text(0.69), "温度 0.69（慎重）")

    # 正常: 0.7 は「標準」になる
    def test_seven_is_standard(self):
        self.assertEqual(temp_label_text(0.7), "温度 0.70（標準）")

    # 正常: 1 の整数は「標準」になる
    def test_int_one_is_standard(self):
        self.assertEqual(temp_label_text(1), "温度 1.00（標準）")

    # 正常: 1.19 は 1.2 未満なので「標準」になる
    def test_just_below_twelve_is_standard(self):
        self.assertEqual(temp_label_text(1.19), "温度 1.19（標準）")

    # 正常: 1.2 は「自由」になる
    def test_twelve_is_free(self):
        self.assertEqual(temp_label_text(1.2), "温度 1.20（自由）")

    # 正常: 上限 2 は「自由」になる
    def test_two_is_free(self):
        self.assertEqual(temp_label_text(2.0), "温度 2.00（自由）")

    # 拒否: 負の温度は ValueError になる
    def test_negative_is_rejected(self):
        with self.assertRaises(ValueError):
            temp_label_text(-0.1)

    # 拒否: 2 を超える温度は ValueError になる
    def test_over_two_is_rejected(self):
        with self.assertRaises(ValueError):
            temp_label_text(2.1)

    # 拒否: NaN は ValueError になる
    def test_nan_is_rejected(self):
        with self.assertRaises(ValueError):
            temp_label_text(float("nan"))

    # 拒否: 無限大は ValueError になる
    def test_inf_is_rejected(self):
        with self.assertRaises(ValueError):
            temp_label_text(float("inf"))

    # 拒否: bool は TypeError になる
    def test_bool_is_rejected(self):
        with self.assertRaises(TypeError):
            temp_label_text(True)

    # 拒否: 文字列は TypeError になる
    def test_str_is_rejected(self):
        with self.assertRaises(TypeError):
            temp_label_text("0.5")

    # 拒否: None は TypeError になる
    def test_none_is_rejected(self):
        with self.assertRaises(TypeError):
            temp_label_text(None)

    # 拒否: リストは TypeError になる
    def test_list_is_rejected(self):
        with self.assertRaises(TypeError):
            temp_label_text([0.5])


if __name__ == "__main__":
    unittest.main()
