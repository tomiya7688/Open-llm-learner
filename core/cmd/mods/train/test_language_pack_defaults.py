# language_pack_defaults の試験。正常な例・壊れた例・空の入力の 3 点と、戻り値の型と文言を確かめる。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import language_pack_defaults as m  # noqa: E402


# {
#   "責務": {"LanguagePackDefaultsTest": "言語パックの既定値と拒否を確かめる"},
#   "処理": ["ja・en・code の既定値を確かめる", "未知の言語名を拒否する", "空の入力を拒否する", "戻り値の型と文言を確かめる"],
#   "引数": {},
#   "戻り値": {},
#   "副作用": {}
# }
class LanguagePackDefaultsTest(unittest.TestCase):
    # 正常な例: ja の既定値が日本語の文字種と NFKC を含む
    def test_ja_pack(self):
        out = m.language_pack_defaults("ja")
        self.assertEqual(out["language"], "ja")
        self.assertIn("hiragana", out["scripts"])
        self.assertEqual(out["preprocess"]["unicode_normalize"], "NFKC")
        self.assertEqual(out["vocab_policy"], "文字と語の両方を候補にする")

    # 正常な例: code は改行を残す既定値になる
    def test_code_pack_keeps_newlines(self):
        out = m.language_pack_defaults("code")
        self.assertTrue(out["preprocess"]["keep_newlines"])
        self.assertIn("space", out["scripts"])

    # 壊れた例: 未知の言語名は ValueError
    def test_unknown_language_is_refused(self):
        with self.assertRaises(ValueError):
            m.language_pack_defaults("fr")

    # 空の入力: 空の文字列は ValueError
    def test_empty_input_is_refused(self):
        with self.assertRaises(ValueError):
            m.language_pack_defaults("")

    # 戻り値は呼び出しごとに新しい辞書で、呼び出し側の変更が表に残らない
    def test_returned_value_is_a_copy(self):
        out = m.language_pack_defaults("en")
        out["scripts"].append("changed")
        out["preprocess"]["keep_newlines"] = True
        again = m.language_pack_defaults("en")
        self.assertNotIn("changed", again["scripts"])
        self.assertFalse(again["preprocess"]["keep_newlines"])

    # 戻り値の型と文言を確かめる
    def test_return_type(self):
        out = m.language_pack_defaults("en")
        self.assertIsInstance(out, dict)
        self.assertIsInstance(out["scripts"], list)
        self.assertIsInstance(out["preprocess"], dict)
        self.assertIsInstance(out["vocab_policy"], str)

    # 型の誤りは TypeError
    def test_non_string_is_refused(self):
        with self.assertRaises(TypeError):
            m.language_pack_defaults(1)


if __name__ == "__main__":
    unittest.main()
