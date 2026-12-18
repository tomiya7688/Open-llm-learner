import unittest

from neo_checkpoint_frequency_label import neo_checkpoint_frequency_label


class NeoCheckpointFrequencyLabelTest(unittest.TestCase):
    # 正常系: 頻度を「N ステップごとに保存」にする

    def test_typical_frequency(self):
        self.assertEqual(neo_checkpoint_frequency_label(500), "500 ステップごとに保存")

    # 範囲境界: 1 は受け付け、0 は ValueError

    def test_lower_bound_is_ok(self):
        self.assertEqual(neo_checkpoint_frequency_label(1), "1 ステップごとに保存")

    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_checkpoint_frequency_label(0)

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_checkpoint_frequency_label(-5)

    # 型エラー

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_checkpoint_frequency_label(10.0)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_checkpoint_frequency_label(True)


if __name__ == "__main__":
    unittest.main()
