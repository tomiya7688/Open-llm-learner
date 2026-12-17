# neo_context_fit_check の試験。適合と範囲外の結果、型違い（bool を含む）の拒否を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_context_fit_check import context_fit_check


# {"責務": {"ContextFitCheckTest": "context_fit_check の適合・範囲外の結果と、型違いの拒否を確かめる"}, "処理": ["適合する境界値の結果を確かめる", "範囲外の結果と problems の内容を確かめる", "型違い（bool を含む）で TypeError になることを確かめる"]}
class ContextFitCheckTest(unittest.TestCase):
    # 正常: 文脈長 1 は最大長 1 で適合する
    def test_minimum_fits(self):
        self.assertEqual(context_fit_check(1, 1), {"ok": True, "problems": []})

    # 正常: 文脈長が最大長と同じなら適合する
    def test_equal_to_max_fits(self):
        self.assertEqual(context_fit_check(4096, 4096), {"ok": True, "problems": []})

    # 正常: 文脈長が最大長より小さければ適合する
    def test_below_max_fits(self):
        self.assertTrue(context_fit_check(2048, 4096)["ok"])

    # 正常: 文脈長 1 で最大長が大きくても適合する
    def test_one_with_large_max_fits(self):
        self.assertTrue(context_fit_check(1, 8192)["ok"])

    # 正常: 適合時は problems が空のリストになる
    def test_ok_problems_is_empty_list(self):
        self.assertEqual(context_fit_check(10, 100)["problems"], [])

    # 正常: 適合時は ok が True の bool になる
    def test_ok_is_bool_true(self):
        self.assertIs(context_fit_check(10, 100)["ok"], True)

    # 正常: 文脈長が 100 で最大長が 100 の時も適合する
    def test_hundred_fits_hundred(self):
        self.assertTrue(context_fit_check(100, 100)["ok"])

    # 正常: 文脈長 2 で最大長 3 は適合する
    def test_two_in_three_fits(self):
        self.assertTrue(context_fit_check(2, 3)["ok"])

    # 拒否: 文脈長 0 は範囲外で ok が False になる
    def test_zero_context_is_out_of_range(self):
        self.assertEqual(context_fit_check(0, 4096), {"ok": False, "problems": ["文脈長が範囲外"]})

    # 拒否: 文脈長が最大長を超えると範囲外になる
    def test_over_max_is_out_of_range(self):
        self.assertEqual(context_fit_check(4097, 4096), {"ok": False, "problems": ["文脈長が範囲外"]})

    # 拒否: 負の文脈長は範囲外になる
    def test_negative_context_is_out_of_range(self):
        self.assertFalse(context_fit_check(-1, 4096)["ok"])

    # 拒否: 範囲外の時は problems に問題の文が 1 件入る
    def test_out_of_range_has_one_problem(self):
        self.assertEqual(len(context_fit_check(0, 10)["problems"]), 1)

    # 拒否: context_len が bool の時は TypeError になる
    def test_bool_context_is_rejected(self):
        with self.assertRaises(TypeError):
            context_fit_check(True, 10)

    # 拒否: max_len が bool の時は TypeError になる
    def test_bool_max_is_rejected(self):
        with self.assertRaises(TypeError):
            context_fit_check(1, False)

    # 拒否: context_len が float の時は TypeError になる
    def test_float_context_is_rejected(self):
        with self.assertRaises(TypeError):
            context_fit_check(10.0, 100)

    # 拒否: max_len が str の時は TypeError になる
    def test_str_max_is_rejected(self):
        with self.assertRaises(TypeError):
            context_fit_check(10, "100")


if __name__ == "__main__":
    unittest.main()
