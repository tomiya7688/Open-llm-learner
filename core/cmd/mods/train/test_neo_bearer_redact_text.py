"""neo_bearer_redact_text の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_bearer_redact_text import redact_bearer


class TestRedactBearer(unittest.TestCase):
    # 正常系: Bearer の後ろの英数字が *** になること
    def test_alnum_token_is_redacted(self):
        self.assertEqual(redact_bearer("Bearer abc123"), "Bearer ***")

    # 正常系: 記号を含むトークンも全体が *** になること
    def test_symbol_token_is_redacted(self):
        self.assertEqual(redact_bearer("Bearer eyJ.ab-c_d/e+f=="), "Bearer ***")

    # 正常系: 前後の文章は残ること
    def test_surrounding_text_kept(self):
        self.assertEqual(
            redact_bearer("auth: Bearer tok123 を送信"),
            "auth: Bearer *** を送信",
        )

    # 正常系: 同じ形が複数あればすべて置換されること
    def test_multiple_tokens_all_redacted(self):
        self.assertEqual(
            redact_bearer("Bearer a and Bearer b"),
            "Bearer *** and Bearer ***",
        )

    # 正常系: Bearer が無ければ同じ内容がそのまま返ること
    def test_no_bearer_returns_same(self):
        self.assertEqual(redact_bearer("plain text"), "plain text")

    # 正常系: 空文字列は空のまま返ること
    def test_empty_string_returns_empty(self):
        self.assertEqual(redact_bearer(""), "")

    # 正常系: 「Bearer」の後に空白が無ければ置換しないこと
    def test_bearer_without_space_not_redacted(self):
        self.assertEqual(redact_bearer("Bearer"), "Bearer")

    # 正常系: 小文字の bearer は対象外で、そのまま返ること
    def test_lowercase_bearer_not_redacted(self):
        self.assertEqual(redact_bearer("bearer abc"), "bearer abc")

    # 拒否系: bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            redact_bearer(True)

    # 拒否系: None は TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            redact_bearer(None)

    # 拒否系: int は TypeError
    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            redact_bearer(10)

    # 拒否系: bytes は TypeError
    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            redact_bearer(b"Bearer abc")

    # 拒否系: list は TypeError
    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            redact_bearer(["Bearer abc"])

    # 拒否系: dict は TypeError
    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            redact_bearer({"a": "Bearer abc"})

    # 拒否系: float は TypeError
    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            redact_bearer(1.0)

    # 拒否系: tuple は TypeError
    def test_tuple_raises_type_error(self):
        with self.assertRaises(TypeError):
            redact_bearer(("Bearer abc",))


if __name__ == "__main__":
    unittest.main()
