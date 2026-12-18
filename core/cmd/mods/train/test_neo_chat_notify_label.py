import unittest

from neo_chat_notify_label import neo_chat_notify_label


class NeoChatNotifyLabelTest(unittest.TestCase):
    # 対応する 3 つの設定を表示名に変えることを確かめる
    def test_maps_each_setting_to_label(self):
        self.assertEqual(neo_chat_notify_label("all"), "すべて")
        self.assertEqual(neo_chat_notify_label("mentions"), "メンションのみ")
        self.assertEqual(neo_chat_notify_label("none"), "通知しない")

    # 対応表に無い文字列は ValueError にすることを確かめる
    def test_rejects_unknown_setting_with_value_error(self):
        for bad in ("some", "", "ALL"):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    neo_chat_notify_label(bad)

    # str 以外は TypeError にすることを確かめる
    def test_rejects_non_str_with_type_error(self):
        for bad in (None, 1, ("all",)):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_chat_notify_label(bad)


if __name__ == "__main__":
    unittest.main()
