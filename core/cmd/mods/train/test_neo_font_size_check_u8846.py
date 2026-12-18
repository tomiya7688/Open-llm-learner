import unittest

from neo_font_size_check_u8846 import neo_font_size_check_u8846


class NeoFontSizeCheckU8846Test(unittest.TestCase):
    # 正常系: 範囲の両端と中間を確認する

    def test_accepts_range_edges_and_middle(self):
        for size in (10, 16, 28):
            self.assertEqual(neo_font_size_check_u8846(size), {"ok": True, "problems": []})

    # 範囲外: problems に理由が入ることを確認する

    def test_reports_out_of_range(self):
        for size in (9, 29, 0, -1):
            result = neo_font_size_check_u8846(size)
            self.assertFalse(result["ok"])
            self.assertEqual(result["problems"], ["文字の大きさが範囲外"])

    # 拒否系: 型違いを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_font_size_check_u8846(True)
        with self.assertRaises(TypeError):
            neo_font_size_check_u8846(16.0)
        with self.assertRaises(TypeError):
            neo_font_size_check_u8846("16")


if __name__ == "__main__":
    unittest.main()
