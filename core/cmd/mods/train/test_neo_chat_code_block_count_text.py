# neo_chat_code_block_count_text（U9277）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"コードブロック数の表示文と拒否する入力を試験する"}
import unittest

from neo_chat_code_block_count_text import neo_chat_code_block_count_text


class NeoChatCodeBlockCountTextTest(unittest.TestCase):
    # {"責務":"NeoChatCodeBlockCountTextTest":"表示文の結果と拒否する入力を試験する"}

    # 試験名: 0 のときは「コードなし」
    def test_zero_is_no_code(self):
        self.assertEqual(neo_chat_code_block_count_text(0), "コードなし")

    # 試験名: 1 以上は「コード N 個」
    def test_positive_count_text(self):
        self.assertEqual(neo_chat_code_block_count_text(1), "コード 1 個")
        self.assertEqual(neo_chat_code_block_count_text(12), "コード 12 個")

    # 試験名: 負の値は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_code_block_count_text(-1)

    # 試験名: int 以外と bool は TypeError
    def test_non_int_and_bool_raise_type_error(self):
        for value in (1.0, "2", None, True):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_chat_code_block_count_text(value)


if __name__ == "__main__":
    unittest.main()
