# neo_chat_code_copy_label（U9279）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"コピー表示名の変換・空の時の既定・範囲外の拒否を試験する"}
import unittest

from neo_chat_code_copy_label import neo_chat_code_copy_label


class NeoChatCodeCopyLabelTest(unittest.TestCase):
    # {"責務":"NeoChatCodeCopyLabelTest":"表示名の結果と拒否する入力を試験する"}

    # 試験名: 空の言語名は「テキスト」になる
    def test_empty_becomes_text(self):
        self.assertEqual(neo_chat_code_copy_label(""), "テキスト")

    # 試験名: 使える言語名はそのまま表示名になる
    def test_valid_name_is_returned(self):
        self.assertEqual(neo_chat_code_copy_label("c++"), "c++")

    # 試験名: 範囲外の文字や 33 文字以上は ValueError
    def test_out_of_range_raises_value_error(self):
        for lang in ("js;", "a" * 33, "日本語"):
            with self.subTest(lang=lang):
                with self.assertRaises(ValueError):
                    neo_chat_code_copy_label(lang)

    # 試験名: str 以外は TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_code_copy_label(3)


if __name__ == "__main__":
    unittest.main()
