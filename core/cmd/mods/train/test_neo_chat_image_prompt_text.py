# 判断: 純粋関数。副作用なし。
# 試験: neo_chat_image_prompt_text の正常系・境界・エラーを確認する
import unittest
from neo_chat_image_prompt_text import neo_chat_image_prompt_text


class TestNeoChatImagePromptText(unittest.TestCase):
    # 短い文は前後の空白を除いてそのまま「指示: 」を付ける
    def test_short_text_is_trimmed(self):
        self.assertEqual(neo_chat_image_prompt_text("  猫の絵  "), "指示: 猫の絵")

    # 60 文字ちょうどは切らず「…」も付けない
    def test_exactly_60_chars_not_truncated(self):
        text = "a" * 60
        self.assertEqual(neo_chat_image_prompt_text(text), "指示: " + text)

    # 61 文字以上は先頭 60 文字に「…」を付ける
    def test_long_text_truncated_with_ellipsis(self):
        text = "b" * 61
        self.assertEqual(neo_chat_image_prompt_text(text), "指示: " + "b" * 60 + "…")

    # 空白だけは ValueError
    def test_blank_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_prompt_text("   ")

    # str 以外は TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_prompt_text(1)


if __name__ == "__main__":
    unittest.main()
