import unittest

from neo_offload_mode_label_u9099 import neo_offload_mode_label_u9099


class NeoOffloadModeLabelU9099Test(unittest.TestCase):
    # 正常系: 3 つの方式がそれぞれの表示名になることを確認する

    def test_labels(self):
        self.assertEqual(neo_offload_mode_label_u9099("none"), "なし")
        self.assertEqual(neo_offload_mode_label_u9099("cpu"), "CPU へ退避")
        self.assertEqual(neo_offload_mode_label_u9099("disk"), "ストレージへ退避")

    # 境界: 大文字・空白・空文字は対応表に無いので ValueError

    def test_case_and_space_are_rejected(self):
        for value in ("NONE", "cpu ", " disk"):
            with self.assertRaises(ValueError):
                neo_offload_mode_label_u9099(value)

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_offload_mode_label_u9099("")

    # 拒否系: 型違いは TypeError、未知の方式は ValueError

    def test_non_str_raises_type_error(self):
        for value in (None, 0, 1.5, ["cpu"]):
            with self.assertRaises(TypeError):
                neo_offload_mode_label_u9099(value)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_offload_mode_label_u9099(False)

    def test_unknown_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_offload_mode_label_u9099("gpu")


if __name__ == "__main__":
    unittest.main()
