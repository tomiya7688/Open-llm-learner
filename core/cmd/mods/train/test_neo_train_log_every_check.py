import unittest

from neo_train_log_every_check import neo_train_log_every_check


class NeoTrainLogEveryCheckTest(unittest.TestCase):
    # 1 以上 100000 以下なら ok になることを確かめる
    def test_accepts_inclusive_range(self):
        self.assertEqual(neo_train_log_every_check(1), {"ok": True, "problems": []})
        self.assertEqual(neo_train_log_every_check(100000), {"ok": True, "problems": []})
        self.assertTrue(neo_train_log_every_check(100)["ok"])

    # 範囲外は ok にならず problems に記録されることを確かめる
    def test_reports_out_of_range_in_problems(self):
        for bad in (0, -1, 100001):
            with self.subTest(value=bad):
                result = neo_train_log_every_check(bad)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # float や文字列などの型違いは TypeError になることを確かめる
    def test_rejects_wrong_type_with_type_error(self):
        for bad in (10.0, "10", None):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_train_log_every_check(bad)

    # bool を int として扱わず拒否することを確かめる
    def test_rejects_bool_as_int(self):
        with self.assertRaises(TypeError):
            neo_train_log_every_check(True)


if __name__ == "__main__":
    unittest.main()
