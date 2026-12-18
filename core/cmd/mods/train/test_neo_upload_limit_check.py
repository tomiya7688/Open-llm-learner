import unittest

from neo_upload_limit_check import neo_upload_limit_check


class NeoUploadLimitCheckTest(unittest.TestCase):
    # 正常系: 上限以下（上限ちょうどを含む）は ok になることを確認する

    def test_within_limit_is_ok(self):
        self.assertEqual(neo_upload_limit_check(0, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_upload_limit_check(1024 * 1024, 1), {"ok": True, "problems": []})

    # 拒否系: 上限超過と範囲外・型違いを確認する

    def test_over_limit_is_problem(self):
        result = neo_upload_limit_check(1024 * 1024 + 1, 1)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["サイズ上限を超えた"])

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_upload_limit_check(-1, 1)
        with self.assertRaises(ValueError):
            neo_upload_limit_check(0, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_upload_limit_check(True, 1)
        with self.assertRaises(TypeError):
            neo_upload_limit_check(10, 1.0)


if __name__ == "__main__":
    unittest.main()
