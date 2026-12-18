import unittest

from neo_error_retry_check import neo_error_retry_check


class NeoErrorRetryCheckTest(unittest.TestCase):
    # 正常系: 上限未満なら ok、問題なし

    def test_under_limit_is_ok(self):
        self.assertEqual(neo_error_retry_check(1, 3), {"ok": True, "problems": []})

    # 範囲境界: 0 回目は ok、上限ちょうどは上限に達した扱い

    def test_boundaries(self):
        self.assertEqual(neo_error_retry_check(0, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_error_retry_check(2, 3), {"ok": True, "problems": []})
        self.assertEqual(
            neo_error_retry_check(3, 3),
            {"ok": False, "problems": ["再試行の上限に達した"]},
        )

    def test_over_limit_is_not_ok(self):
        result = neo_error_retry_check(5, 3)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["再試行の上限に達した"])

    # 拒否系: 範囲外は ValueError、型違い（bool を含む）は TypeError

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_error_retry_check(-1, 3)
        with self.assertRaises(ValueError):
            neo_error_retry_check(0, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_error_retry_check(True, 3)
        with self.assertRaises(TypeError):
            neo_error_retry_check(1, False)
        with self.assertRaises(TypeError):
            neo_error_retry_check(1.0, 3)


if __name__ == "__main__":
    unittest.main()
