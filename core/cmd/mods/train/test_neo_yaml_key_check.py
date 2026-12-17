# neo_yaml_key_check の試験。英字開始・英数字と「_」の許可、不正な文字・先頭・空文字、型違いを確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_yaml_key_check import neo_yaml_key_check


# {"責務":{"NeoYamlKeyCheckTest":"YAML キー名の形式判定と型の拒否を確かめる"},
#  "処理":["英字で始まり英数字と「_」だけのキーが ok になることを確かめる","数字始まり・空・記号・空白を含むキーが problems 付きで失敗することを確かめる","非 str が TypeError になることを確かめる"]}
class NeoYamlKeyCheckTest(unittest.TestCase):
    # 正常: 英字 1 文字は ok
    def test_single_letter_is_ok(self):
        self.assertEqual(neo_yaml_key_check("a"), {"ok": True, "problems": []})

    # 正常: 英字で始まる単語は ok
    def test_plain_word_is_ok(self):
        self.assertTrue(neo_yaml_key_check("learning_rate")["ok"])

    # 正常: 途中に数字を含むキーは ok
    def test_digits_after_first_letter_is_ok(self):
        self.assertTrue(neo_yaml_key_check("layer2")["ok"])

    # 正常: 大文字を含むキーは ok
    def test_uppercase_is_ok(self):
        self.assertTrue(neo_yaml_key_check("Batch_Size")["ok"])

    # 正常: アンダースコアだけの連続は英字の後なら ok
    def test_underscores_after_letter_is_ok(self):
        self.assertTrue(neo_yaml_key_check("a__b")["ok"])

    # 正常: 英字の後に「_」で終わるキーは ok
    def test_trailing_underscore_is_ok(self):
        self.assertTrue(neo_yaml_key_check("max_")["ok"])

    # 正常: 問題なしの結果は problems が空
    def test_ok_result_has_empty_problems(self):
        self.assertEqual(neo_yaml_key_check("seed")["problems"], [])

    # 正常: 長い英字のキーは ok
    def test_long_key_is_ok(self):
        self.assertTrue(neo_yaml_key_check("model_card_name_version")["ok"])

    # 異常: 数字で始まるキーは不正
    def test_leading_digit_is_invalid(self):
        self.assertEqual(neo_yaml_key_check("1st"), {"ok": False, "problems": ["キー名が不正"]})

    # 異常: 空文字は不正
    def test_empty_is_invalid(self):
        self.assertFalse(neo_yaml_key_check("")["ok"])

    # 異常: 「_」で始まるキーは不正
    def test_leading_underscore_is_invalid(self):
        self.assertFalse(neo_yaml_key_check("_x")["ok"])

    # 異常: ハイフンを含むキーは不正
    def test_hyphen_is_invalid(self):
        self.assertFalse(neo_yaml_key_check("learning-rate")["ok"])

    # 異常: 空白を含むキーは不正
    def test_space_is_invalid(self):
        self.assertFalse(neo_yaml_key_check("a b")["ok"])

    # 異常: 末尾の改行を含むキーは不正（全体一致で判定する）
    def test_trailing_newline_is_invalid(self):
        self.assertFalse(neo_yaml_key_check("abc\n")["ok"])

    # 異常: 全角英字は不正
    def test_fullwidth_letter_is_invalid(self):
        self.assertFalse(neo_yaml_key_check("ａbc")["ok"])

    # 拒否: int は TypeError
    def test_int_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_yaml_key_check(1)

    # 拒否: bytes は TypeError
    def test_bytes_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_yaml_key_check(b"abc")

    # 拒否: None は TypeError
    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_yaml_key_check(None)

    # 拒否: bool は TypeError
    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_yaml_key_check(True)


if __name__ == "__main__":
    unittest.main()
