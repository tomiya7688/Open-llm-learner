import unittest

from neo_determinism_label import neo_determinism_label


class NeoDeterminismLabelTest(unittest.TestCase):
    # 正常系: True と False の表示を確認する

    def test_true_is_reproducible(self):
        self.assertEqual(neo_determinism_label(True), "再現可能（遅くなる場合あり）")

    def test_false_is_speed_first(self):
        self.assertEqual(neo_determinism_label(False), "速さ優先")

    # 型エラー: bool 以外は受け付けない

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_determinism_label(1)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_determinism_label("True")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_determinism_label(None)


if __name__ == "__main__":
    unittest.main()
