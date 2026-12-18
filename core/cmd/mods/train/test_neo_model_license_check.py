import unittest

from neo_model_license_check import neo_model_license_check


class TestNeoModelLicenseCheck(unittest.TestCase):
    # 正常系: 一覧にある 4 つのライセンスは ok になる
    def test_listed_licenses_are_ok(self):
        for name in ("apache-2.0", "mit", "cc-by-4.0", "other"):
            with self.subTest(name=name):
                self.assertEqual(neo_model_license_check(name), {"ok": True, "problems": []})

    # 境界: 空文字・空白だけ・一覧にない名前・大文字は不明になる
    def test_unknown_or_empty_is_problem(self):
        expected = {"ok": False, "problems": ["ライセンスが不明"]}
        self.assertEqual(neo_model_license_check(""), expected)
        self.assertEqual(neo_model_license_check(" "), expected)
        self.assertEqual(neo_model_license_check("gpl-3.0"), expected)
        self.assertEqual(neo_model_license_check("MIT"), expected)

    # 型エラー: str 以外は TypeError になる
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_license_check(None)
        with self.assertRaises(TypeError):
            neo_model_license_check(["mit"])


if __name__ == "__main__":
    unittest.main()
