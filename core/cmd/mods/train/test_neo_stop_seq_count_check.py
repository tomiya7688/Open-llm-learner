# neo_stop_seq_count_check の試験。件数の適合と範囲外の結果、型違い（bool を含む）の拒否を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_stop_seq_count_check import stop_seq_count_check


# {"責務": {"StopSeqCountCheckTest": "stop_seq_count_check の適合・範囲外の結果と、型違いの拒否を確かめる"}, "処理": ["0 から 8 までの適合する件数を確かめる", "範囲外の件数と problems の内容を確かめる", "型違い（bool を含む）で TypeError になることを確かめる"]}
class StopSeqCountCheckTest(unittest.TestCase):
    # 正常: 件数 0 は適合する
    def test_zero_fits(self):
        self.assertEqual(stop_seq_count_check(0), {"ok": True, "problems": []})

    # 正常: 件数 1 は適合する
    def test_one_fits(self):
        self.assertTrue(stop_seq_count_check(1)["ok"])

    # 正常: 件数 4 は適合する
    def test_four_fits(self):
        self.assertTrue(stop_seq_count_check(4)["ok"])

    # 正常: 件数 7 は適合する
    def test_seven_fits(self):
        self.assertTrue(stop_seq_count_check(7)["ok"])

    # 正常: 上限の 8 は適合する
    def test_eight_fits(self):
        self.assertEqual(stop_seq_count_check(8), {"ok": True, "problems": []})

    # 正常: 適合時の problems は空のリストになる
    def test_ok_problems_is_empty_list(self):
        self.assertEqual(stop_seq_count_check(3)["problems"], [])

    # 正常: 適合時の ok は bool の True になる
    def test_ok_is_bool_true(self):
        self.assertIs(stop_seq_count_check(3)["ok"], True)

    # 正常: 件数 2 は適合する
    def test_two_fits(self):
        self.assertTrue(stop_seq_count_check(2)["ok"])

    # 拒否: 件数 -1 は範囲外で ok が False になる
    def test_negative_is_out_of_range(self):
        self.assertEqual(stop_seq_count_check(-1), {"ok": False, "problems": ["停止列の件数が範囲外"]})

    # 拒否: 件数 9 は範囲外になる
    def test_nine_is_out_of_range(self):
        self.assertEqual(stop_seq_count_check(9), {"ok": False, "problems": ["停止列の件数が範囲外"]})

    # 拒否: 件数 100 は範囲外になる
    def test_hundred_is_out_of_range(self):
        self.assertFalse(stop_seq_count_check(100)["ok"])

    # 拒否: 範囲外の時は problems に問題の文が 1 件入る
    def test_out_of_range_has_one_problem(self):
        self.assertEqual(len(stop_seq_count_check(9)["problems"]), 1)

    # 拒否: bool は TypeError になる
    def test_bool_is_rejected(self):
        with self.assertRaises(TypeError):
            stop_seq_count_check(True)

    # 拒否: float は TypeError になる
    def test_float_is_rejected(self):
        with self.assertRaises(TypeError):
            stop_seq_count_check(2.0)

    # 拒否: str は TypeError になる
    def test_str_is_rejected(self):
        with self.assertRaises(TypeError):
            stop_seq_count_check("3")

    # 拒否: None は TypeError になる
    def test_none_is_rejected(self):
        with self.assertRaises(TypeError):
            stop_seq_count_check(None)


if __name__ == "__main__":
    unittest.main()
