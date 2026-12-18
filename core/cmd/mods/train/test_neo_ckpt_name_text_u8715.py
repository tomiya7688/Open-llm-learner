import unittest

from neo_ckpt_name_text_u8715 import neo_ckpt_name_text_u8715


class TestNeoCkptNameTextU8715(unittest.TestCase):
    # 正常系: 6 桁ゼロ埋めで表示する
    def test_zero_padded(self):
        self.assertEqual(neo_ckpt_name_text_u8715(0), "ckpt-000000")
        self.assertEqual(neo_ckpt_name_text_u8715(123), "ckpt-000123")

    # 正常系: 6 桁ちょうどと 6 桁を超える場合は桁数のまま
    def test_six_and_more_digits(self):
        self.assertEqual(neo_ckpt_name_text_u8715(999999), "ckpt-999999")
        self.assertEqual(neo_ckpt_name_text_u8715(1000000), "ckpt-1000000")

    # 異常系: bool と非整数は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_name_text_u8715(True)
        with self.assertRaises(TypeError):
            neo_ckpt_name_text_u8715(1.0)

    # 異常系: 負の番号は ValueError
    def test_negative_error(self):
        with self.assertRaises(ValueError):
            neo_ckpt_name_text_u8715(-1)


if __name__ == "__main__":
    unittest.main()
