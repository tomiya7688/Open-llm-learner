# neo_chat_draft_save_text（U9238）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"下書きの文字数の表示文字列と、範囲外・型違いの拒否を試験する"}}
import unittest

from neo_chat_draft_save_text import neo_chat_draft_save_text


class NeoChatDraftSaveTextTest(unittest.TestCase):
    # {"責務":{"NeoChatDraftSaveTextTest":"下書きの表示文字列と拒否する入力を試験する"}}

    # 試験名: 0 のときは「下書きなし」になる
    def test_zero_is_no_draft(self):
        self.assertEqual(neo_chat_draft_save_text(0), "下書きなし")

    # 試験名: 1 以上のときは「下書き N 文字」になる
    def test_positive_count_shows_length(self):
        self.assertEqual(neo_chat_draft_save_text(1), "下書き 1 文字")
        self.assertEqual(neo_chat_draft_save_text(250), "下書き 250 文字")

    # 試験名: 0 未満は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_draft_save_text(-1)

    # 試験名: bool・小数・文字列は TypeError
    def test_wrong_type_raises_type_error(self):
        for value in (True, 3.0, "3", None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_chat_draft_save_text(value)


if __name__ == "__main__":
    unittest.main()
