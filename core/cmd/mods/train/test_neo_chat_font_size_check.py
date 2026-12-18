# 判断: 純粋関数の試験。副作用なし。
import unittest

from neo_chat_font_size_check import neo_chat_font_size_check


class NeoChatFontSizeCheckTest(unittest.TestCase):
    # 試験: 境界値を含む範囲内は ok
    def test_valid(self):
        for good in (10, 16, 28):
            self.assertEqual(neo_chat_font_size_check(good), {"ok": True, "problems": []})

    # 試験: 範囲外は problems に入る
    def test_out_of_range_goes_to_problems(self):
        for bad in (9, 29):
            result = neo_chat_font_size_check(bad)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 試験: bool と非 int は TypeError
    def test_type_error(self):
        for bad in (True, False, 16.0, "16", None):
            with self.assertRaises(TypeError):
                neo_chat_font_size_check(bad)


if __name__ == "__main__":
    unittest.main()
