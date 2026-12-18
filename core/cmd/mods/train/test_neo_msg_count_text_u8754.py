import unittest

from neo_msg_count_text_u8754 import neo_msg_count_text_u8754


class NeoMsgCountTextU8754Test(unittest.TestCase):
    # 正常系: 件数を「N 件のメッセージ」の形にする

    def test_formats_zero(self):
        self.assertEqual(neo_msg_count_text_u8754(0), "0 件のメッセージ")

    def test_formats_large_count(self):
        self.assertEqual(neo_msg_count_text_u8754(1234), "1234 件のメッセージ")

    # 拒否系: 負は ValueError、型違い（bool を含む）は TypeError

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_msg_count_text_u8754(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_msg_count_text_u8754(True)
        with self.assertRaises(TypeError):
            neo_msg_count_text_u8754(2.0)
        with self.assertRaises(TypeError):
            neo_msg_count_text_u8754("3")


if __name__ == "__main__":
    unittest.main()
