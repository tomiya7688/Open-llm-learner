import unittest

from neo_license_label_text_u8831 import neo_license_label_text_u8831


class NeoLicenseLabelTextU8831Test(unittest.TestCase):
    # 正常系: 名称をラベルの形にする

    def test_builds_label_with_name(self):
        self.assertEqual(neo_license_label_text_u8831("MIT"), "利用条件: MIT")

    # 拒否系: 空と型違いを確認する

    def test_rejects_empty_or_blank_name(self):
        with self.assertRaises(ValueError):
            neo_license_label_text_u8831("")
        with self.assertRaises(ValueError):
            neo_license_label_text_u8831("   ")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_license_label_text_u8831(None)
        with self.assertRaises(TypeError):
            neo_license_label_text_u8831(1)


if __name__ == "__main__":
    unittest.main()
