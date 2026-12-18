# neo_chat_folder_name_text（U9291）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"フォルダ名の整形、64 文字の切り詰め、型と空の拒否を試験する"}}
import unittest

from neo_chat_folder_name_text import neo_chat_folder_name_text


class NeoChatFolderNameTextTest(unittest.TestCase):
    # {"責務":{"NeoChatFolderNameTextTest":"neo_chat_folder_name_text の整形と拒否する入力を試験する"}}

    # 試験名: 前後の空白を取った名前を返す
    def test_trims_spaces(self):
        self.assertEqual(neo_chat_folder_name_text("  研究  "), "研究")

    # 試験名: 64 文字ちょうどは切り詰めない
    def test_exactly_64_is_kept(self):
        name = "a" * 64
        self.assertEqual(neo_chat_folder_name_text(name), name)

    # 試験名: 65 文字は先頭 63 文字と「…」の 64 文字になる
    def test_over_64_is_truncated(self):
        result = neo_chat_folder_name_text("a" * 65)
        self.assertEqual(len(result), 64)
        self.assertEqual(result, "a" * 63 + "…")

    # 試験名: 空白だけと空は値エラーになる
    def test_empty_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_folder_name_text("")
        with self.assertRaises(ValueError):
            neo_chat_folder_name_text("   ")

    # 試験名: str 以外は型エラーになる（bool を含む）
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_chat_folder_name_text(None)
        with self.assertRaises(TypeError):
            neo_chat_folder_name_text(True)
        with self.assertRaises(TypeError):
            neo_chat_folder_name_text(3)


if __name__ == "__main__":
    unittest.main()
