import unittest

from neo_checkpoint_name_text_u9112 import neo_checkpoint_name_text_u9112


class NeoCheckpointNameTextU9112Test(unittest.TestCase):
    # 正常系: 名前と step から 8 桁ゼロ埋めの名前を作る
    def test_formats_name_with_zero_padded_step(self):
        self.assertEqual(neo_checkpoint_name_text_u9112("run", 1200), "run-step00001200")

    # 境界: step 0 は 0 が 8 桁並ぶ
    def test_zero_step(self):
        self.assertEqual(neo_checkpoint_name_text_u9112("ckpt", 0), "ckpt-step00000000")

    # 境界: 8 桁を超える step は桁を削らずそのまま出す
    def test_step_wider_than_width(self):
        self.assertEqual(neo_checkpoint_name_text_u9112("a", 123456789), "a-step123456789")

    # 型エラー: name が str でないと TypeError
    def test_non_str_name_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_checkpoint_name_text_u9112(None, 1)

    # 型エラー: bool の step は TypeError
    def test_bool_step_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_checkpoint_name_text_u9112("run", True)

    # 範囲外: 空の名前は ValueError
    def test_empty_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_checkpoint_name_text_u9112("", 1)

    # 範囲外: 負の step は ValueError
    def test_negative_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_checkpoint_name_text_u9112("run", -1)


if __name__ == "__main__":
    unittest.main()
