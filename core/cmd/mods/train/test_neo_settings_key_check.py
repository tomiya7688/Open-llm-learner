# neo_settings_key_check（U9084）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"設定キーの形式検査の正常系、境界、型エラーを試験する"}}
import unittest

from neo_settings_key_check import neo_settings_key_check


class NeoSettingsKeyCheckTest(unittest.TestCase):
    # {"責務":{"NeoSettingsKeyCheckTest":"設定キーの検査結果と型エラーを試験する"}}

    # 試験名: 正しい形式のキーは ok になる
    def test_valid_keys_are_ok(self):
        self.assertEqual(neo_settings_key_check("theme"), {"ok": True, "problems": []})
        self.assertTrue(neo_settings_key_check("a_1")["ok"])

    # 試験名: 1 字と 64 字の境界を確かめる
    def test_length_boundary(self):
        self.assertTrue(neo_settings_key_check("a")["ok"])
        self.assertTrue(neo_settings_key_check("a" * 64)["ok"])
        result = neo_settings_key_check("a" * 65)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["キーの形式が違う"])

    # 試験名: 空文字、先頭が数字やアンダースコア、大文字、記号は問題になる
    def test_invalid_format(self):
        for bad in ("", "1abc", "_abc", "Abc", "a-b", "a b", "a\n", "あ"):
            result = neo_settings_key_check(bad)
            self.assertFalse(result["ok"], bad)
            self.assertEqual(result["problems"], ["キーの形式が違う"])

    # 試験名: str 以外（bool を含む）は TypeError
    def test_type_error(self):
        for value in (None, 1, True, b"abc"):
            with self.assertRaises(TypeError):
                neo_settings_key_check(value)


if __name__ == "__main__":
    unittest.main()
