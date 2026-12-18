import unittest

from neo_oov_rate_check import neo_oov_rate_check


class NeoOovRateCheckTest(unittest.TestCase):
    # 正常系: 許容内と超過の判定を確認する

    def test_ok_when_rate_is_small(self):
        self.assertEqual(neo_oov_rate_check(0.01), {"ok": True, "problems": []})

    def test_problem_when_rate_is_large(self):
        self.assertEqual(
            neo_oov_rate_check(0.2),
            {"ok": False, "problems": ["未知語が多い"]},
        )

    # 範囲境界: 0.05 ちょうどは ok、わずかに超えると問題とする

    def test_boundary_at_0_05(self):
        self.assertTrue(neo_oov_rate_check(0.05)["ok"])
        self.assertFalse(neo_oov_rate_check(0.0501)["ok"])
        self.assertTrue(neo_oov_rate_check(0)["ok"])
        self.assertFalse(neo_oov_rate_check(1)["ok"])

    # 拒否系: 範囲外・非有限値と型違いを確認する

    def test_rejects_out_of_range_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_oov_rate_check(-0.01)
        with self.assertRaises(ValueError):
            neo_oov_rate_check(1.5)
        with self.assertRaises(ValueError):
            neo_oov_rate_check(float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_oov_rate_check(False)
        with self.assertRaises(TypeError):
            neo_oov_rate_check(None)


if __name__ == "__main__":
    unittest.main()
