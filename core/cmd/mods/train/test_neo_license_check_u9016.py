import unittest

from neo_license_check_u9016 import neo_license_check_u9016


class LicenseCheckU9016Test(unittest.TestCase):
    # 正常系: 許可の集まりに入っていれば ok、入っていなければ問題を返す

    def test_allowed_license_is_ok(self):
        self.assertEqual(
            neo_license_check_u9016("apache-2.0", ["mit", "apache-2.0"]),
            {"ok": True, "problems": []},
        )

    def test_unknown_license_reports_problem(self):
        self.assertEqual(
            neo_license_check_u9016("gpl-3.0", ["mit"]),
            {"ok": False, "problems": ["許諾が未確認"]},
        )

    # 範囲境界: 空の許可の集まりと空文字を確かめる

    def test_empty_allowed_list_reports_problem(self):
        self.assertEqual(
            neo_license_check_u9016("mit", []),
            {"ok": False, "problems": ["許諾が未確認"]},
        )

    def test_empty_license_name_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_license_check_u9016("", ["mit"])

    # 拒否系: 型違いを確かめる

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_license_check_u9016(None, ["mit"])
        with self.assertRaises(TypeError):
            neo_license_check_u9016("mit", "mit")
        with self.assertRaises(TypeError):
            neo_license_check_u9016("mit", ["mit", 1])


if __name__ == "__main__":
    unittest.main()
