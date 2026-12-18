import unittest

from neo_license_text_u9017 import neo_license_text_u9017


class LicenseTextU9017Test(unittest.TestCase):
    # 正常系: 「許諾: 名前」の形になることを確かめる

    def test_formats_license_name(self):
        self.assertEqual(neo_license_text_u9017("MIT"), "許諾: MIT")

    # 範囲境界: 1 文字の名前は受け付ける

    def test_single_character_name_is_accepted(self):
        self.assertEqual(neo_license_text_u9017("a"), "許諾: a")

    # 拒否系: 空文字と型違いを確かめる

    def test_rejects_empty_name(self):
        with self.assertRaises(ValueError):
            neo_license_text_u9017("")

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_license_text_u9017(None)
        with self.assertRaises(TypeError):
            neo_license_text_u9017(1)


if __name__ == "__main__":
    unittest.main()
