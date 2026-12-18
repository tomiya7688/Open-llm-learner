import unittest

from neo_device_choice_label import device_choice_label


# 試験: 実行先の表示名を確かめる
class TestDeviceChoiceLabel(unittest.TestCase):
    # 正常系: cpu・cuda・auto の表示名
    def test_known_devices(self):
        self.assertEqual(device_choice_label("cpu"), "CPU")
        self.assertEqual(device_choice_label("cuda"), "GPU")
        self.assertEqual(device_choice_label("auto"), "自動選択")

    # 範囲境界: 大文字・空白付き・空文字は範囲外で ValueError
    def test_out_of_range_is_value_error(self):
        for value in ("CPU", " cpu", "", "mps"):
            with self.assertRaises(ValueError):
                device_choice_label(value)

    # 型エラー: str 以外は TypeError（bool を含む）
    def test_type_error(self):
        for value in (None, 1, True, ["cpu"]):
            with self.assertRaises(TypeError):
                device_choice_label(value)


if __name__ == "__main__":
    unittest.main()
