import unittest

from neo_pii_warn_check import neo_pii_warn_check


class NeoPiiWarnCheckTest(unittest.TestCase):
    # 正常系: 件数 0 と 1 以上の結果を確認する

    def test_zero_count_is_ok(self):
        self.assertEqual(neo_pii_warn_check(0), {"ok": True, "problems": []})

    def test_positive_count_adds_problem(self):
        self.assertEqual(
            neo_pii_warn_check(1),
            {"ok": False, "problems": ["個人情報の疑い 1 件"]},
        )
        self.assertEqual(
            neo_pii_warn_check(12),
            {"ok": False, "problems": ["個人情報の疑い 12 件"]},
        )

    # 拒否系: 負の件数と型違いを確認する

    def test_rejects_negative_count(self):
        with self.assertRaises(ValueError):
            neo_pii_warn_check(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_pii_warn_check(True)
        with self.assertRaises(TypeError):
            neo_pii_warn_check(1.0)
        with self.assertRaises(TypeError):
            neo_pii_warn_check("1")


if __name__ == "__main__":
    unittest.main()
