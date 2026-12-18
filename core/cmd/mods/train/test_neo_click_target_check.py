import unittest

from neo_click_target_check import neo_click_target_check


class NeoClickTargetCheckTest(unittest.TestCase):
    # 正常系: 24px 以上が ok になることを確認する

    def test_at_or_above_24_is_ok(self):
        self.assertEqual(neo_click_target_check(24), {"ok": True, "problems": []})
        self.assertTrue(neo_click_target_check(48)["ok"])

    # 異常系: 24px 未満は problems で返す

    def test_below_24_reports_problem(self):
        self.assertEqual(
            neo_click_target_check(23),
            {"ok": False, "problems": ["押しにくい（24px 未満）"]},
        )

    # 拒否系: 型違いを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_click_target_check(True)
        with self.assertRaises(TypeError):
            neo_click_target_check(24.0)


if __name__ == "__main__":
    unittest.main()
