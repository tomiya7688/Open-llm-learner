# paper_ream_count（U5413）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"束数の切り上げ、範囲外の拒否、表示文を試験する"}}
import unittest

from paper_ream_count import paper_ream_count, paper_ream_count_display


class PaperReamCountTest(unittest.TestCase):
    # {"責務":{"PaperReamCountTest":"束数の計算と拒否する入力、表示文を試験する"}}

    # 試験名: 代表的な値を切り上げで求める
    def test_representative_values_round_up(self):
        # 500 枚ちょうど → 1 束
        self.assertEqual(paper_ream_count(100, 5), 1)
        # 1 ページ × 1 部 → 1 枚でも 1 束
        self.assertEqual(paper_ream_count(1, 1), 1)
        # 120 ページ × 10 部 = 1200 枚 → 2.4 → 3 束
        self.assertEqual(paper_ream_count(120, 10), 3)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range_and_negative(self):
        with self.assertRaises(ValueError):
            paper_ream_count(-1, 1)
        with self.assertRaises(ValueError):
            paper_ream_count(0, 1)
        with self.assertRaises(ValueError):
            paper_ream_count(2001, 1)
        with self.assertRaises(ValueError):
            paper_ream_count(10, 0)
        with self.assertRaises(ValueError):
            paper_ream_count(10, 501)
        with self.assertRaises(ValueError):
            paper_ream_count(10.5, 1)
        with self.assertRaises(ValueError):
            paper_ream_count(10, True)

    # 試験名: 結果は整数の束数で、表示文は単位「束」を付ける
    def test_result_is_int_reams_and_display(self):
        reams = paper_ream_count(120, 10)
        self.assertIsInstance(reams, int)
        self.assertEqual(paper_ream_count_display(reams), "3 束")
        self.assertEqual(paper_ream_count_display(0), "0 束")

    # 試験名: 表示文は負の値や整数でない値を拒否する
    def test_display_rejects_bad_reams(self):
        with self.assertRaises(ValueError):
            paper_ream_count_display(-1)
        with self.assertRaises(ValueError):
            paper_ream_count_display(1.0)


if __name__ == "__main__":
    unittest.main()
