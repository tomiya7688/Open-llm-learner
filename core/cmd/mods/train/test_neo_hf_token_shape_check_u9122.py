# 判断: 純粋関数。副作用なし。
# neo_hf_token_shape_check_u9122（U9122）の試験。試験用の値は架空のものだけを使う。

import unittest

from neo_hf_token_shape_check_u9122 import neo_hf_token_shape_check_u9122

_VALID = "hf_" + "a1" * 10  # 後ろが英数字 20 字
_MSG = "トークンの形式が違う"


class TestNeoHfTokenShapeCheckU9122(unittest.TestCase):
    # 正常系: hf_ と英数字 20 字以上なら ok
    def test_valid_token_is_ok(self):
        self.assertEqual(neo_hf_token_shape_check_u9122(_VALID), {"ok": True, "problems": []})

    # 境界: 後ろが 19 字なら形式が違う、20 字なら ok
    def test_length_boundary(self):
        self.assertFalse(neo_hf_token_shape_check_u9122("hf_" + "a" * 19)["ok"])
        self.assertTrue(neo_hf_token_shape_check_u9122("hf_" + "a" * 20)["ok"])

    # 異常系: 接頭辞違い、記号入り、空は問題として返す
    def test_invalid_returns_problem(self):
        for bad in ("xx_" + "a" * 20, "hf_" + "a" * 19 + "-", "", "hf_"):
            with self.subTest(bad=bad[:3]):
                result = neo_hf_token_shape_check_u9122(bad)
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], [_MSG])

    # 型エラー: 文字列以外と bool は TypeError
    def test_type_errors(self):
        for bad in (None, 20, True, ["hf_" + "a" * 20]):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    neo_hf_token_shape_check_u9122(bad)


if __name__ == "__main__":
    unittest.main()
