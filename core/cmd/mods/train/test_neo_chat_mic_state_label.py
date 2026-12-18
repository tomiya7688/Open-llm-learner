import unittest

from neo_chat_mic_state_label import neo_chat_mic_state_label


class NeoChatMicStateLabelTest(unittest.TestCase):
    # 対応する 3 つの状態を表示名に変えることを確かめる
    def test_maps_each_state_to_label(self):
        self.assertEqual(neo_chat_mic_state_label("off"), "オフ")
        self.assertEqual(neo_chat_mic_state_label("listening"), "聞き取り中")
        self.assertEqual(neo_chat_mic_state_label("muted"), "ミュート")

    # 対応表に無い文字列は ValueError にすることを確かめる
    def test_rejects_unknown_state_with_value_error(self):
        for bad in ("on", "", "OFF"):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    neo_chat_mic_state_label(bad)

    # str 以外は TypeError にすることを確かめる
    def test_rejects_non_str_with_type_error(self):
        for bad in (None, 1, b"off"):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_chat_mic_state_label(bad)


if __name__ == "__main__":
    unittest.main()
