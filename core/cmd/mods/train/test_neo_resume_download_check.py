import unittest

from neo_resume_download_check import neo_resume_download_check


class NeoResumeDownloadCheckTest(unittest.TestCase):
    # 正常系: 取得位置が範囲内の場合を確認する

    def test_zero_fetched_is_ok(self):
        self.assertEqual(neo_resume_download_check(0, 1), {"ok": True, "problems": []})

    def test_fetched_equal_total_is_ok(self):
        self.assertTrue(neo_resume_download_check(1, 1)["ok"])

    def test_middle_position_is_ok(self):
        self.assertTrue(neo_resume_download_check(500, 1000)["ok"])

    def test_large_total_is_ok(self):
        self.assertTrue(neo_resume_download_check(0, 10**12)["ok"])

    def test_total_equal_fetched_large_is_ok(self):
        self.assertTrue(neo_resume_download_check(10, 10)["ok"])

    def test_just_below_total_is_ok(self):
        self.assertTrue(neo_resume_download_check(999, 1000)["ok"])

    def test_problems_empty_when_ok(self):
        self.assertEqual(neo_resume_download_check(2, 3)["problems"], [])

    def test_returns_dict(self):
        self.assertIsInstance(neo_resume_download_check(2, 3), dict)

    # 拒否系: 範囲外と型違いを確認する

    def test_negative_fetched_is_not_ok(self):
        result = neo_resume_download_check(-1, 10)
        self.assertEqual(result, {"ok": False, "problems": ["取得位置が範囲外"]})

    def test_fetched_over_total_is_not_ok(self):
        self.assertFalse(neo_resume_download_check(11, 10)["ok"])

    def test_zero_total_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_resume_download_check(0, 0)

    def test_negative_total_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_resume_download_check(0, -5)

    def test_float_fetched_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_download_check(1.0, 10)

    def test_bool_fetched_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_download_check(True, 10)

    def test_bool_total_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_download_check(1, True)

    def test_none_total_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_download_check(1, None)


if __name__ == "__main__":
    unittest.main()
