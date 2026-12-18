# 判断: 純粋関数。副作用なし。
import unittest

from neo_font_scale_check import neo_font_scale_check


class TestNeoFontScaleCheck(unittest.TestCase):
    # 正常系: 範囲の中の値は ok
    def test_normal(self):
        self.assertEqual(neo_font_scale_check(1.0), {"ok": True, "problems": []})

    # 境界: 下限 0.8 と上限 2.0 は両端を含むので ok
    def test_boundaries_ok(self):
        self.assertTrue(neo_font_scale_check(0.8)["ok"])
        self.assertTrue(neo_font_scale_check(2.0)["ok"])

    # 境界: 範囲の外側はすぐ外の値でも problems に入る
    def test_just_outside(self):
        for bad in (0.79, 2.01, 0.0, -1.0, 10.0):
            result = neo_font_scale_check(bad)
            self.assertFalse(result["ok"], bad)
            self.assertEqual(result["problems"], ["文字の大きさが範囲外"])

    # 境界: int の 1 と 2 は数として範囲内、bool は TypeError
    def test_int_accepted(self):
        self.assertTrue(neo_font_scale_check(1)["ok"])
        self.assertTrue(neo_font_scale_check(2)["ok"])

    # 型エラー: 数以外と bool は TypeError
    def test_type_error(self):
        for bad in ("1.0", None, [1.0], True):
            with self.assertRaises(TypeError):
                neo_font_scale_check(bad)


if __name__ == "__main__":
    unittest.main()
