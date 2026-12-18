import unittest

from neo_context_len_text_u8984 import neo_context_len_text_u8984


class NeoContextLenTextU8984Test(unittest.TestCase):
    # 正常系: 3 桁区切りと単位の表示を確認する

    def test_small_number_has_no_separator(self):
        self.assertEqual(neo_context_len_text_u8984(512), "512 トークン")

    def test_large_number_has_thousands_separator(self):
        self.assertEqual(neo_context_len_text_u8984(4096), "4,096 トークン")
        self.assertEqual(neo_context_len_text_u8984(1234567), "1,234,567 トークン")

    # 範囲境界: 最小値 1 を受け付け、0 は拒否する

    def test_minimum_value_is_allowed(self):
        self.assertEqual(neo_context_len_text_u8984(1), "1 トークン")
        with self.assertRaises(ValueError):
            neo_context_len_text_u8984(0)

    # 拒否系: 型違いを確認する

    def test_rejects_bool_and_float(self):
        with self.assertRaises(TypeError):
            neo_context_len_text_u8984(True)
        with self.assertRaises(TypeError):
            neo_context_len_text_u8984(4096.0)


if __name__ == "__main__":
    unittest.main()
