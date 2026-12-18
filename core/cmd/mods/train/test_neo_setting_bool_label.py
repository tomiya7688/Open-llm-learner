import unittest

from neo_setting_bool_label import neo_setting_bool_label


class NeoSettingBoolLabelTest(unittest.TestCase):
    # 正常系: True と False の表示語を確認する

    def test_true_is_enabled(self):
        self.assertEqual(neo_setting_bool_label(True), "有効")

    def test_false_is_disabled(self):
        self.assertEqual(neo_setting_bool_label(False), "無効")

    # 拒否系: bool 以外の型を確認する

    def test_rejects_non_bool(self):
        for value in (1, 0, "True", None, 1.0):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_setting_bool_label(value)


if __name__ == "__main__":
    unittest.main()
