# 判断: 純粋関数。副作用なし。
# neo_summary_ratio_text（U9071）の試験。正常系・境界・型エラーを確かめる。
import unittest

from neo_summary_ratio_text import neo_summary_ratio_text


class TestNeoSummaryRatioText(unittest.TestCase):
    # 正常系: 比を百分率の整数にして「NN% に要約」の形にする
    def test_normal(self):
        self.assertEqual(neo_summary_ratio_text(0.2), "20% に要約")
        self.assertEqual(neo_summary_ratio_text(0.5), "50% に要約")

    # 境界: 0 と 1 は許し、0.125 は 12.5 から切り上げて 13 にする
    def test_boundary(self):
        self.assertEqual(neo_summary_ratio_text(0), "0% に要約")
        self.assertEqual(neo_summary_ratio_text(1), "100% に要約")
        self.assertEqual(neo_summary_ratio_text(0.125), "13% に要約")

    # 範囲外と NaN は ValueError
    def test_out_of_range(self):
        for bad in (-0.01, 1.01, float("nan")):
            with self.assertRaises(ValueError):
                neo_summary_ratio_text(bad)

    # 型エラー: 文字列と bool は TypeError（bool を 1 や 0 として扱わない）
    def test_type_error(self):
        for bad in ("0.5", None, True, False):
            with self.assertRaises(TypeError):
                neo_summary_ratio_text(bad)


if __name__ == "__main__":
    unittest.main()
