# 判断: 純粋関数。副作用なし。
# neo_summary_ratio_check（U9070）の試験。正常系・境界・型エラーを確かめる。

import unittest

from neo_summary_ratio_check import neo_summary_ratio_check

_OUT = {"ok": False, "problems": ["要約の長さが範囲外"]}
_OK = {"ok": True, "problems": []}


class TestNeoSummaryRatioCheck(unittest.TestCase):
    # 正常系: 比が範囲の中央（0.2）なら ok
    def test_middle_is_ok(self):
        self.assertEqual(neo_summary_ratio_check(20, 100), _OK)

    # 境界: 下限 0.05 ちょうどは ok、一つ下（0.049…）は範囲外
    def test_lower_boundary(self):
        self.assertEqual(neo_summary_ratio_check(5, 100), _OK)
        self.assertEqual(neo_summary_ratio_check(4, 100), _OUT)

    # 境界: 上限 0.5 ちょうどは ok、一つ上は範囲外
    def test_upper_boundary(self):
        self.assertEqual(neo_summary_ratio_check(50, 100), _OK)
        self.assertEqual(neo_summary_ratio_check(51, 100), _OUT)

    # 境界: 要約が 0 字なら範囲外、元の長さ 1 字でも比の判定が働く
    def test_zero_summary_and_min_source(self):
        self.assertEqual(neo_summary_ratio_check(0, 1), _OUT)
        self.assertEqual(neo_summary_ratio_check(1, 2), _OK)

    # 範囲外: 負の要約の長さ、0 以下の元の長さは ValueError
    def test_value_error(self):
        with self.assertRaises(ValueError):
            neo_summary_ratio_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_summary_ratio_check(5, 0)

    # 型エラー: int 以外、bool は TypeError
    def test_type_error(self):
        for bad in [True, False, 1.0, "5", None]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    neo_summary_ratio_check(bad, 100)
                with self.assertRaises(TypeError):
                    neo_summary_ratio_check(5, bad)


if __name__ == "__main__":
    unittest.main()
