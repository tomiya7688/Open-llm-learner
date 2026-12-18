import unittest

from neo_concurrency_check import concurrency_check


class ConcurrencyCheckTest(unittest.TestCase):
    # 正常系: 実行数が上限以下なら問題なしになることを確認する

    def test_ok_when_under_limit(self):
        self.assertEqual(concurrency_check(2, 4), {"ok": True, "problems": []})

    # 範囲境界: 実行数と上限が同じ場合は ok、1 件超えると NG になることを確認する

    def test_boundary_equal_is_ok(self):
        self.assertEqual(concurrency_check(4, 4), {"ok": True, "problems": []})
        self.assertEqual(concurrency_check(1, 1), {"ok": True, "problems": []})

    def test_boundary_one_over_is_ng(self):
        self.assertEqual(
            concurrency_check(5, 4),
            {"ok": False, "problems": ["同時実行数の上限超過"]},
        )

    # 拒否系: 1 未満の値と型違い（bool を含む）を確認する

    def test_rejects_values_below_one(self):
        with self.assertRaises(ValueError):
            concurrency_check(0, 4)
        with self.assertRaises(ValueError):
            concurrency_check(1, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            concurrency_check(True, 4)
        with self.assertRaises(TypeError):
            concurrency_check(1, False)
        with self.assertRaises(TypeError):
            concurrency_check(1.0, 4)
        with self.assertRaises(TypeError):
            concurrency_check(1, "4")


if __name__ == "__main__":
    unittest.main()
