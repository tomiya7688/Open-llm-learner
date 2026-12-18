# 判断: 純粋関数。副作用なし。
import unittest

from neo_style_guide_check import neo_style_guide_check


class NeoStyleGuideCheckTest(unittest.TestCase):
    # 正常系: 上限以下なら ok になる
    def test_within_limit_is_ok(self):
        self.assertEqual(neo_style_guide_check(10, 20), {"ok": True, "problems": []})

    # 境界: 上限ちょうどは ok、1 字超えは「文が長い」
    def test_boundary(self):
        self.assertTrue(neo_style_guide_check(20, 20)["ok"])
        result = neo_style_guide_check(21, 20)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["文が長い"])

    # 境界: 字数 0 と上限 1 は有効
    def test_minimum_values(self):
        self.assertTrue(neo_style_guide_check(0, 1)["ok"])

    # 型エラー: 文字列、浮動小数、bool は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_style_guide_check("10", 20)
        with self.assertRaises(TypeError):
            neo_style_guide_check(10.0, 20)
        with self.assertRaises(TypeError):
            neo_style_guide_check(True, 20)
        with self.assertRaises(TypeError):
            neo_style_guide_check(10, False)

    # 値エラー: 字数 -1、上限 0 は ValueError
    def test_value_error(self):
        with self.assertRaises(ValueError):
            neo_style_guide_check(-1, 20)
        with self.assertRaises(ValueError):
            neo_style_guide_check(10, 0)


if __name__ == "__main__":
    unittest.main()
