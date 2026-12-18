import unittest

from neo_chat_voice_speed_text import neo_chat_voice_speed_text


class NeoChatVoiceSpeedTextTest(unittest.TestCase):
    # 範囲内の速さを「N.N 倍速」にし、小数第1位で四捨五入することを確かめる
    def test_formats_speed_with_one_decimal(self):
        self.assertEqual(neo_chat_voice_speed_text(1.0), "1.0 倍速")
        self.assertEqual(neo_chat_voice_speed_text(1.25), "1.3 倍速")
        self.assertEqual(neo_chat_voice_speed_text(0.5), "0.5 倍速")
        self.assertEqual(neo_chat_voice_speed_text(2), "2.0 倍速")

    # 範囲外と非有限の値は ValueError にすることを確かめる
    def test_rejects_out_of_range_with_value_error(self):
        for bad in (0.49, 2.01, -1.0, float("nan"), float("inf")):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    neo_chat_voice_speed_text(bad)

    # 数値以外の型は TypeError にすることを確かめる
    def test_rejects_wrong_type_with_type_error(self):
        for bad in ("1.0", None, [1.0]):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_chat_voice_speed_text(bad)

    # bool は int として扱わず TypeError にすることを確かめる
    def test_rejects_bool_as_number(self):
        with self.assertRaises(TypeError):
            neo_chat_voice_speed_text(True)


if __name__ == "__main__":
    unittest.main()
