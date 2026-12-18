import unittest

from neo_notify_quota_check import neo_notify_quota_check


class NeoNotifyQuotaCheckTest(unittest.TestCase):
    # 正常系: 上限未満なら ok、上限に達したら問題を返すことを確認する

    def test_ok_below_limit(self):
        self.assertEqual(neo_notify_quota_check(0, 5), {"ok": True, "problems": []})
        self.assertEqual(neo_notify_quota_check(4, 5), {"ok": True, "problems": []})

    def test_warns_at_or_above_limit(self):
        self.assertEqual(
            neo_notify_quota_check(5, 5),
            {"ok": False, "problems": ["通知の上限"]},
        )
        self.assertEqual(
            neo_notify_quota_check(9, 5),
            {"ok": False, "problems": ["通知の上限"]},
        )

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_count_or_small_limit(self):
        with self.assertRaises(ValueError):
            neo_notify_quota_check(-1, 5)
        with self.assertRaises(ValueError):
            neo_notify_quota_check(0, 0)

    def test_rejects_bool_float_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_notify_quota_check(True, 5)
        with self.assertRaises(TypeError):
            neo_notify_quota_check(1.0, 5)
        with self.assertRaises(TypeError):
            neo_notify_quota_check(1, "5")


if __name__ == "__main__":
    unittest.main()
