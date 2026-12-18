import unittest

from neo_resume_gap_check import neo_resume_gap_check


class NeoResumeGapCheckTest(unittest.TestCase):
    # 正常系: 上限以下と上限ちょうどは ok になることを確認する

    def test_within_limit_is_ok(self):
        self.assertEqual(neo_resume_gap_check(0, 10), {"ok": True, "problems": []})
        self.assertEqual(neo_resume_gap_check(10, 10), {"ok": True, "problems": []})

    # 異常系: 上限を超えると問題が入ることを確認する

    def test_over_limit_reports_problem(self):
        self.assertEqual(
            neo_resume_gap_check(11, 10),
            {"ok": False, "problems": ["再開の猶予切れ"]},
        )

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_resume_gap_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_resume_gap_check(0, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_resume_gap_check(True, 10)
        with self.assertRaises(TypeError):
            neo_resume_gap_check(5, 10.0)


if __name__ == "__main__":
    unittest.main()
