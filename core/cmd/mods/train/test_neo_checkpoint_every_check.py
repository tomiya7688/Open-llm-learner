import unittest

from neo_checkpoint_every_check import neo_checkpoint_every_check


class NeoCheckpointEveryCheckTest(unittest.TestCase):
    # 正常系: 間隔が総ステップ以下なら ok になることを確認する

    def test_every_within_total_is_ok(self):
        self.assertEqual(neo_checkpoint_every_check(1, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_checkpoint_every_check(100, 1000), {"ok": True, "problems": []})

    # 異常系: 間隔が総ステップを超えると問題が入ることを確認する

    def test_every_over_total_reports_problem(self):
        self.assertEqual(
            neo_checkpoint_every_check(1001, 1000),
            {"ok": False, "problems": ["保存間隔が長すぎる"]},
        )

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_checkpoint_every_check(0, 10)
        with self.assertRaises(ValueError):
            neo_checkpoint_every_check(1, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_checkpoint_every_check(True, 10)
        with self.assertRaises(TypeError):
            neo_checkpoint_every_check(1, 10.0)


if __name__ == "__main__":
    unittest.main()
