import unittest

from neo_setting_reset_label import neo_setting_reset_label


class NeoSettingResetLabelTest(unittest.TestCase):
    # 正常系: True と False の表示語を確認する

    def test_true_is_reset(self):
        self.assertEqual(neo_setting_reset_label(True), "初期値に戻しました")

    def test_false_is_unchanged(self):
        self.assertEqual(neo_setting_reset_label(False), "変更はそのまま")

    # 拒否系: bool 以外の型を確認する

    def test_rejects_non_bool(self):
        for value in (1, 0, "True", None, 1.0):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_setting_reset_label(value)


if __name__ == "__main__":
    unittest.main()
