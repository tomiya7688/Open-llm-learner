import unittest

from neo_import_limit_check import neo_import_limit_check


class NeoImportLimitCheckTest(unittest.TestCase):
    # 正常系: 上限以下（上限と同数を含む）は ok になることを確認する

    def test_within_limit_is_ok(self):
        self.assertEqual(neo_import_limit_check(0, 10), {"ok": True, "problems": []})
        self.assertEqual(neo_import_limit_check(10, 10), {"ok": True, "problems": []})

    # 異常系: 上限超過は problems に記録されることを確認する

    def test_over_limit_reports_problem(self):
        self.assertEqual(
            neo_import_limit_check(11, 10),
            {"ok": False, "problems": ["取り込み上限超過"]},
        )

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range_values(self):
        with self.assertRaises(ValueError):
            neo_import_limit_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_import_limit_check(1, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_import_limit_check(True, 10)
        with self.assertRaises(TypeError):
            neo_import_limit_check(1, 10.0)


if __name__ == "__main__":
    unittest.main()
