import unittest

from neo_train_precision_label import neo_train_precision_label


class TestNeoTrainPrecisionLabel(unittest.TestCase):
    def test_known_precisions_get_labels(self):
        self.assertEqual(neo_train_precision_label("fp32"), "FP32")
        self.assertEqual(neo_train_precision_label("fp16"), "FP16")
        self.assertEqual(neo_train_precision_label("bf16"), "BF16")

    def test_unknown_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_train_precision_label("int8")
        with self.assertRaises(ValueError):
            neo_train_precision_label("FP32")

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_train_precision_label(32)
        with self.assertRaises(TypeError):
            neo_train_precision_label(None)


if __name__ == "__main__":
    unittest.main()
