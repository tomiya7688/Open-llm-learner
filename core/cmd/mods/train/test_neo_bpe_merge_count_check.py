import unittest

from neo_bpe_merge_count_check import neo_bpe_merge_count_check


class NeoBpeMergeCountCheckTest(unittest.TestCase):
    # 正常系: 上限以下なら ok、超えたら問題を返すことを確認する

    def test_ok_when_under_limit(self):
        self.assertEqual(
            neo_bpe_merge_count_check(100, 32000),
            {"ok": True, "problems": []},
        )

    def test_problem_when_over_limit(self):
        self.assertEqual(
            neo_bpe_merge_count_check(40000, 32000),
            {"ok": False, "problems": ["統合の回数が多すぎる"]},
        )

    # 範囲境界: 上限ちょうどは ok、1 つ超えると問題とする

    def test_boundary_at_limit(self):
        self.assertTrue(neo_bpe_merge_count_check(10, 10)["ok"])
        self.assertFalse(neo_bpe_merge_count_check(11, 10)["ok"])
        self.assertTrue(neo_bpe_merge_count_check(0, 1)["ok"])

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_bpe_merge_count_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_bpe_merge_count_check(5, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_bpe_merge_count_check(True, 10)
        with self.assertRaises(TypeError):
            neo_bpe_merge_count_check(5, 10.0)


if __name__ == "__main__":
    unittest.main()
