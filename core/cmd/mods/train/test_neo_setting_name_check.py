import unittest

from neo_setting_name_check import neo_setting_name_check


class NeoSettingNameCheckTest(unittest.TestCase):
    # 正常系: 規則に合う名前を確認する

    def test_valid_names_are_ok(self):
        for name in ("a", "theme_mode", "a" * 48):
            with self.subTest(name=name):
                self.assertEqual(
                    neo_setting_name_check(name),
                    {"ok": True, "problems": []},
                )

    # 拒否系: 規則に合わない名前と型違いを確認する

    def test_invalid_names_report_problem(self):
        for name in ("", "1abc", "Theme", "a-b", "a" * 49, "abc\n", "設定"):
            with self.subTest(name=name):
                self.assertEqual(
                    neo_setting_name_check(name),
                    {"ok": False, "problems": ["設定名の形式が不正です"]},
                )

    def test_rejects_non_str(self):
        for value in (None, 1, b"abc"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_setting_name_check(value)


if __name__ == "__main__":
    unittest.main()
