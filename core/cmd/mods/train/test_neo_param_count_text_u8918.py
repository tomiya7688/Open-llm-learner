import unittest

from neo_param_count_text_u8918 import neo_param_count_text_u8918


class NeoParamCountTextU8918Test(unittest.TestCase):
    # 正常系: 個・万・億の各単位で表示されることを確認する

    def test_units(self):
        self.assertEqual(neo_param_count_text_u8918(0), "0個")
        self.assertEqual(neo_param_count_text_u8918(9999), "9999個")
        self.assertEqual(neo_param_count_text_u8918(12345), "1.2万個")
        self.assertEqual(neo_param_count_text_u8918(150000000), "1.5億個")

    # 範囲境界: 単位の切り替わりと小数 1 桁の切捨てを確認する

    def test_boundaries_and_truncation(self):
        self.assertEqual(neo_param_count_text_u8918(10000), "1.0万個")
        self.assertEqual(neo_param_count_text_u8918(19999), "1.9万個")
        self.assertEqual(neo_param_count_text_u8918(99999999), "9999.9万個")
        self.assertEqual(neo_param_count_text_u8918(100000000), "1.0億個")

    # 型エラー: bool・float・str を拒否し、負の値は ValueError にすることを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_param_count_text_u8918(True)
        with self.assertRaises(TypeError):
            neo_param_count_text_u8918(1.5)
        with self.assertRaises(ValueError):
            neo_param_count_text_u8918(-1)


if __name__ == "__main__":
    unittest.main()
