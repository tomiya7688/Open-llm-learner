import unittest

from neo_chat_turn_count_text import chat_turn_count_text


class ChatTurnCountTextTest(unittest.TestCase):
    # 正常系: 往復数を「N 往復」にする
    def test_normal(self):
        self.assertEqual(chat_turn_count_text(3), "3 往復")

    # 範囲境界: 0 は「0 往復」になる
    def test_zero_boundary(self):
        self.assertEqual(chat_turn_count_text(0), "0 往復")

    # 型エラー: int 以外と bool は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            chat_turn_count_text("3")
        with self.assertRaises(TypeError):
            chat_turn_count_text(True)
        with self.assertRaises(TypeError):
            chat_turn_count_text(1.0)

    # 範囲エラー: 負の値は ValueError
    def test_negative_value_error(self):
        with self.assertRaises(ValueError):
            chat_turn_count_text(-1)


if __name__ == "__main__":
    unittest.main()
