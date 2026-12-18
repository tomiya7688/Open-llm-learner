import unittest

from neo_chat_temperature_label import neo_chat_temperature_label


class NeoChatTemperatureLabelTest(unittest.TestCase):
    # 正常系: 代表値が正しい段階に入ることを確認する

    def test_precise_band(self):
        self.assertEqual(neo_chat_temperature_label(0.2), "正確（0.0〜0.4）")

    def test_normal_band(self):
        self.assertEqual(neo_chat_temperature_label(0.7), "ふつう（0.5〜1.0）")

    def test_free_band(self):
        self.assertEqual(neo_chat_temperature_label(1.5), "自由（1.1〜2.0）")

    # 境界値: 両端と隙間の境目を確認する

    def test_range_endpoints(self):
        self.assertEqual(neo_chat_temperature_label(0.0), "正確（0.0〜0.4）")
        self.assertEqual(neo_chat_temperature_label(2.0), "自由（1.1〜2.0）")

    def test_band_edges(self):
        self.assertEqual(neo_chat_temperature_label(0.44), "正確（0.0〜0.4）")
        self.assertEqual(neo_chat_temperature_label(0.45), "ふつう（0.5〜1.0）")
        self.assertEqual(neo_chat_temperature_label(1.0), "ふつう（0.5〜1.0）")
        self.assertEqual(neo_chat_temperature_label(1.05), "自由（1.1〜2.0）")

    def test_int_is_accepted(self):
        self.assertEqual(neo_chat_temperature_label(1), "ふつう（0.5〜1.0）")

    # 範囲外と NaN は ValueError

    def test_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_temperature_label(-0.01)
        with self.assertRaises(ValueError):
            neo_chat_temperature_label(2.01)

    def test_nan_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_temperature_label(float("nan"))

    # 型エラー: str・None・bool は TypeError

    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_temperature_label("0.5")
        with self.assertRaises(TypeError):
            neo_chat_temperature_label(None)
        with self.assertRaises(TypeError):
            neo_chat_temperature_label(True)


if __name__ == "__main__":
    unittest.main()
