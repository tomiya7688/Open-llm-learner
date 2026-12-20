# 判断: 純粋関数。副作用なし。
# neo_hf_token_display（hf_token_display）の試験。戻り値に元のトークン全体を含めないことを確かめる。

import unittest

from hf_token_display import neo_hf_token_display


class TestNeoHfTokenDisplay(unittest.TestCase):
    # 空: 空文字と None は「未設定」を返す
    def test_empty_returns_unset_label(self):
        self.assertEqual(neo_hf_token_display(""), "未設定")
        self.assertEqual(neo_hf_token_display(None), "未設定")

    # 短い: 4 字以下は伏字だけを返し、トークン全体を含まない
    def test_short_token_hides_whole_value(self):
        token = "abcd"
        shown = neo_hf_token_display(token)
        self.assertEqual(shown, "****")
        self.assertNotIn(token, shown)

    # 長い: 末尾 4 字だけ残り、トークン全体は含まない
    def test_long_token_keeps_last_four_only(self):
        token = "hf_abcdefghijklmnop1234"
        shown = neo_hf_token_display(token)
        self.assertEqual(shown, "hf_****1234")
        self.assertNotIn(token, shown)
        self.assertNotIn("abcdefgh", shown)

    # 型エラー: 文字列以外は neo_hf_token_mask_text 経由で TypeError
    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_hf_token_display(12345)


if __name__ == "__main__":
    unittest.main()
