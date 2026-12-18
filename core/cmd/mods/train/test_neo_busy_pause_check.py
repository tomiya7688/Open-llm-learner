import unittest

from neo_busy_pause_check import neo_busy_pause_check


class NeoBusyPauseCheckTest(unittest.TestCase):
    # 正常系: 上限を超えた時と超えない時の判定を確認する

    def test_over_limit_reports_pause(self):
        self.assertEqual(
            neo_busy_pause_check(90, 80),
            {"ok": False, "problems": ["混雑中のため一時停止"]},
        )

    def test_at_or_under_limit_is_ok(self):
        self.assertEqual(neo_busy_pause_check(80, 80), {"ok": True, "problems": []})
        self.assertEqual(neo_busy_pause_check(10, 80), {"ok": True, "problems": []})

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_busy_pause_check(101, 80)
        with self.assertRaises(ValueError):
            neo_busy_pause_check(50, -1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_busy_pause_check(True, 80)
        with self.assertRaises(TypeError):
            neo_busy_pause_check(50, 80.0)


if __name__ == "__main__":
    unittest.main()
