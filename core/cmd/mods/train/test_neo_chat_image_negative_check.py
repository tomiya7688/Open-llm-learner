# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_negative_check import neo_chat_image_negative_check


class NeoChatImageNegativeCheckTest(unittest.TestCase):
    # 正常系: 空文字は ok
    def test_empty_is_ok(self):
        self.assertEqual(neo_chat_image_negative_check(""), {"ok": True, "problems": []})

    # 境界: 1000 文字ちょうどは ok
    def test_exactly_max_length_is_ok(self):
        self.assertTrue(neo_chat_image_negative_check("あ" * 1000)["ok"])

    # 範囲外: 1001 文字は problems に入る
    def test_over_max_length_is_problem(self):
        self.assertEqual(
            neo_chat_image_negative_check("あ" * 1001),
            {"ok": False, "problems": ["否定の指示が長すぎる"]},
        )

    # 型エラー: None は TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_negative_check(None)

    # 型エラー: bytes は TypeError
    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_negative_check(b"abc")


if __name__ == "__main__":
    unittest.main()
