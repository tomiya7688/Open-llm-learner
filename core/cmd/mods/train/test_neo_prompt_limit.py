# neo_prompt_limit の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"プロンプトの文字数判定、超過文字数の計算、不正な入力の拒否を試験する"}}
import unittest

from neo_prompt_limit import check_prompt_length


class CheckPromptLengthTest(unittest.TestCase):
    # {"責務":{"CheckPromptLengthTest":"check_prompt_length の判定結果と、拒否する入力を試験する"}}

    # 試験名: 上限より短いと ok が True で over が 0 になる
    def test_under_limit_is_ok(self):
        self.assertEqual(check_prompt_length(10, 100), {"ok": True, "over": 0})

    # 試験名: 上限と同じ長さは上限以下として ok が True になる
    def test_equal_to_limit_is_ok(self):
        self.assertEqual(check_prompt_length(100, 100), {"ok": True, "over": 0})

    # 試験名: 上限を超えると ok が False で over が超過文字数になる
    def test_over_limit_reports_excess(self):
        self.assertEqual(check_prompt_length(130, 100), {"ok": False, "over": 30})
        self.assertEqual(check_prompt_length(101, 100), {"ok": False, "over": 1})

    # 試験名: 文字数 0 は正常な入力として扱う
    def test_zero_length_is_ok(self):
        self.assertEqual(check_prompt_length(0, 1), {"ok": True, "over": 0})

    # 試験名: 文字数が負なら ValueError になる
    def test_negative_length_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_prompt_length(-1, 100)

    # 試験名: 上限が 0 なら ValueError になる
    def test_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_prompt_length(0, 0)

    # 試験名: bool と float は int とみなさず TypeError になる
    def test_bool_and_float_raise_type_error(self):
        with self.assertRaises(TypeError):
            check_prompt_length(True, 100)
        with self.assertRaises(TypeError):
            check_prompt_length(10, 100.0)


if __name__ == "__main__":
    unittest.main()
