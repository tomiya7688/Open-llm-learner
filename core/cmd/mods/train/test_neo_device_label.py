import unittest

from neo_device_label import neo_device_label


class NeoDeviceLabelTest(unittest.TestCase):
    # 正常系: 既知の実行先が表示名になることを確認する

    def test_cpu_label(self):
        self.assertEqual(neo_device_label("cpu"), "CPU")

    def test_gpu_label(self):
        self.assertEqual(neo_device_label("gpu"), "GPU")

    def test_returns_str(self):
        self.assertIsInstance(neo_device_label("gpu"), str)

    def test_cpu_and_gpu_labels_differ(self):
        self.assertNotEqual(neo_device_label("cpu"), neo_device_label("gpu"))

    def test_label_is_uppercase_for_cpu(self):
        self.assertEqual(neo_device_label("cpu"), neo_device_label("cpu").upper())

    def test_label_is_uppercase_for_gpu(self):
        self.assertEqual(neo_device_label("gpu"), neo_device_label("gpu").upper())

    def test_label_length_is_three_for_cpu(self):
        self.assertEqual(len(neo_device_label("cpu")), 3)

    def test_same_input_gives_same_output(self):
        self.assertEqual(neo_device_label("gpu"), neo_device_label("gpu"))

    # 異常系: 未知の名前と型違いを確認する

    def test_tpu_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_device_label("tpu")

    def test_uppercase_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_device_label("GPU")

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_device_label("")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_device_label(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_device_label(0)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_device_label(False)

    def test_tuple_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_device_label(("cpu",))

    def test_whitespace_padded_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_device_label("cpu ")


if __name__ == "__main__":
    unittest.main()
