# neo_chat_pin_label（U9081）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ピン留め表示の正常系と型エラーを試験する"}}
import unittest

from neo_chat_pin_label import neo_chat_pin_label


class NeoChatPinLabelTest(unittest.TestCase):
    # {"責務":{"NeoChatPinLabelTest":"ピン留め表示の結果と型エラーを試験する"}}

    # 試験名: True は「ピン留め中」になる
    def test_true_is_pinned(self):
        self.assertEqual(neo_chat_pin_label(True), "ピン留め中")

    # 試験名: False は「通常」になる
    def test_false_is_normal(self):
        self.assertEqual(neo_chat_pin_label(False), "通常")

    # 試験名: int の 0 と 1 は bool ではないので拒否する
    def test_int_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_pin_label(1)
        with self.assertRaises(TypeError):
            neo_chat_pin_label(0)

    # 試験名: 文字列や None も拒否する
    def test_other_types_are_type_error(self):
        for value in ("True", None, 1.0):
            with self.assertRaises(TypeError):
                neo_chat_pin_label(value)


if __name__ == "__main__":
    unittest.main()
